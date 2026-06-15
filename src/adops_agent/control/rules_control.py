"""Minimal centralized M0 rules for final evidence status."""

from collections.abc import Mapping, Sequence
from typing import Any


EVIDENCE_STATUSES = frozenset(
    {
        "sufficient",
        "insufficient_data",
        "data_quality_blocked",
        "multi_factor",
        "conflicting_evidence",
        "needs_human_review",
    }
)


def _evidence_ids(
    evidence: Sequence[Mapping[str, Any]],
) -> list[str]:
    result = []
    for record in evidence:
        evidence_id = record.get("evidence_id")
        if (
            isinstance(evidence_id, str)
            and evidence_id.strip()
            and evidence_id not in result
        ):
            result.append(evidence_id)
    return result


def _has_unsupported_claim(
    claims: Sequence[Mapping[str, Any]],
) -> bool:
    return any(
        claim.get("claim_type") == "unsupported_pattern"
        or claim.get("allowed_in_report") is False
        for claim in claims
    )


def _has_low_reliability(
    evidence: Sequence[Mapping[str, Any]],
) -> bool:
    return any(
        record.get("source_tool") == "reliability_scorer"
        and record.get("reliability") == "low"
        for record in evidence
    )


def apply_m0_status_rules(
    *,
    candidate_status: str | None,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Apply the small M0 status rule set without policy governance."""
    supporting_ids = _evidence_ids(evidence)

    if candidate_status == "data_quality_blocked":
        status = "data_quality_blocked"
        reason_code = "candidate_data_quality_blocked"
    elif candidate_status == "insufficient_data":
        status = "insufficient_data"
        reason_code = "candidate_insufficient_data"
    elif _has_unsupported_claim(claims):
        status = "needs_human_review"
        reason_code = "unsupported_claim_pattern"
    elif candidate_status == "needs_human_review":
        status = "needs_human_review"
        reason_code = "candidate_needs_human_review"
    elif candidate_status == "sufficient" and not _has_low_reliability(
        evidence
    ):
        status = "sufficient"
        reason_code = "supported_candidate_with_usable_reliability"
    else:
        status = "needs_human_review"
        reason_code = "unrecognized_or_weak_candidate"

    return {
        "evidence_status": status,
        "reason_code": reason_code,
        "candidate_status": candidate_status,
        "supporting_evidence_ids": supporting_ids,
    }
