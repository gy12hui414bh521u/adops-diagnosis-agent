"""Conservative fallback orchestration for unsupported or weak evidence."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.control.state import runtime_copy
from adops_agent.evidence.action_selector import select_safe_actions
from adops_agent.evidence.claim_builder import build_claim
from adops_agent.evidence.evidence_store import EvidenceStore


RUNBOOK_ID = "fallback"


def _validate_records(
    records: Sequence[Mapping[str, Any]],
    *,
    name: str,
) -> list[dict[str, Any]]:
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        raise TypeError(f"{name} must be a sequence of mappings")
    copied = runtime_copy(records, name=name)
    if not all(isinstance(record, dict) for record in copied):
        raise TypeError(f"every {name} record must be a mapping")
    return list(copied)


def _is_low_sample(evidence: Sequence[Mapping[str, Any]]) -> bool:
    return any(
        record.get("sample_size_status") == "low"
        or record.get("data_quality_status") == "insufficient_signal"
        for record in evidence
    )


def run_fallback(
    evidence: Sequence[Mapping[str, Any]] = (),
    claims: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Return a safe degradation result without inventing conclusions."""
    evidence_records = _validate_records(evidence, name="evidence")
    claim_records = _validate_records(claims, name="claims")
    trace = []

    store = EvidenceStore()
    store.add_many(evidence_records)
    trace.append({"step": "evidence_store", "status": "completed"})

    if claim_records:
        output_claims = claim_records
        trace.append({"step": "claim_builder", "status": "input_provided"})
    else:
        output_claims = [build_claim(evidence_records)]
        trace.append({"step": "claim_builder", "status": "completed"})

    safe_actions = select_safe_actions(
        output_claims,
        store.list_all(),
    )
    trace.append({"step": "action_selector", "status": "completed"})

    low_sample = _is_low_sample(evidence_records)
    unsupported_claim = next(
        (
            claim
            for claim in output_claims
            if claim.get("claim_type") == "unsupported_pattern"
            or claim.get("allowed_in_report") is False
        ),
        None,
    )
    candidate = "insufficient_data" if low_sample else "needs_human_review"
    unsupported_reason = (
        unsupported_claim.get("unsupported_reason")
        if unsupported_claim is not None
        else "fallback invoked for unsupported or unknown evidence"
    )

    return {
        "runbook_id": RUNBOOK_ID,
        "input_summary": {
            "evidence_count": len(evidence_records),
            "claim_count": len(claim_records),
        },
        "evidence": store.list_all(),
        "claims": [dict(claim) for claim in output_claims],
        "safe_actions": [dict(action) for action in safe_actions],
        "runbook_trace": trace,
        "evidence_status_candidate": candidate,
        "unsupported_reason": unsupported_reason,
    }
