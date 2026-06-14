"""Deterministic template rendering for runtime diagnosis artifacts."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.agent.report_verifier import verify_report
from adops_agent.control.state import runtime_copy


REPORT_ID = "rpt_deterministic_template_v1"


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


def _unique_ids(values: Sequence[Any]) -> list[str]:
    result = []
    for value in values:
        if isinstance(value, str) and value.strip() and value not in result:
            result.append(value)
    return result


def _claim_sections(claims: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            key: deepcopy(claim.get(key))
            for key in (
                "claim_id",
                "claim_type",
                "statement",
                "supporting_evidence_ids",
                "template_id",
                "allowed_in_report",
                "unsupported_reason",
            )
            if key in claim
        }
        for claim in claims
    ]


def _action_sections(
    safe_actions: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    return [
        {
            key: deepcopy(action.get(key))
            for key in (
                "action_id",
                "action_type",
                "risk",
                "requires_human_execution",
                "description",
                "supporting_claim_ids",
                "supporting_evidence_ids",
            )
            if key in action
        }
        for action in safe_actions
    ]


def _summary(claims: Sequence[Mapping[str, Any]]) -> str:
    supported_statements = [
        claim.get("statement")
        for claim in claims
        if claim.get("allowed_in_report") is True
        and isinstance(claim.get("statement"), str)
        and claim.get("statement").strip()
    ]
    if supported_statements:
        return " ".join(supported_statements)
    return (
        "No supported diagnostic claim is available from the supplied "
        "runtime artifacts."
    )


def write_report(
    *,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
    safe_actions: Sequence[Mapping[str, Any]],
    runbook_trace: Sequence[Mapping[str, Any]] = (),
    evidence_status_candidate: str | None = None,
) -> dict[str, Any]:
    """Render existing artifacts without creating conclusions or actions."""
    evidence_records = _validate_records(evidence, name="evidence")
    claim_records = _validate_records(claims, name="claims")
    action_records = _validate_records(safe_actions, name="safe_actions")
    trace_records = _validate_records(runbook_trace, name="runbook_trace")

    evidence_ids = _unique_ids(
        [record.get("evidence_id") for record in evidence_records]
    )
    report = {
        "report_id": REPORT_ID,
        "report_type": "deterministic_template",
        "summary": _summary(claim_records),
        "claim_sections": _claim_sections(claim_records),
        "action_sections": _action_sections(action_records),
        "evidence_references": evidence_ids,
        "runbook_trace": trace_records,
        "evidence_status_candidate": runtime_copy(
            evidence_status_candidate,
            name="evidence_status_candidate",
        ),
        "boundary_note": (
            "Candidate status remains non-final and requires downstream review."
        ),
    }

    verification = verify_report(
        report,
        evidence=evidence_records,
        claims=claim_records,
        safe_actions=action_records,
    )
    if not verification["valid"]:
        error_codes = ", ".join(
            error["code"] for error in verification["errors"]
        )
        raise ValueError(f"report template verification failed: {error_codes}")
    return report
