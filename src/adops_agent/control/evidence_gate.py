"""Single M0 entry point for final evidence status decisions."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.control.rules_control import apply_m0_status_rules
from adops_agent.control.state import runtime_copy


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


def evaluate_evidence_status(
    *,
    evidence_status_candidate: str | None,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Return the final M0 evidence status and its traceable reason."""
    evidence_records = _validate_records(evidence, name="evidence")
    claim_records = _validate_records(claims, name="claims")
    candidate = runtime_copy(
        evidence_status_candidate,
        name="evidence_status_candidate",
    )
    result = apply_m0_status_rules(
        candidate_status=candidate,
        evidence=evidence_records,
        claims=claim_records,
    )
    return {
        **result,
        "source": "evidence_gate",
    }
