"""Deterministic checks for reported-conversion data quality."""

from collections.abc import Mapping, Sequence
from typing import Any


MIN_BASELINE_REPORTED_CONVERSIONS = 20
MIN_BASELINE_CLICKS = 100
PARTIAL_CVR_DROP_THRESHOLD = -0.50

SAMPLE_FIELDS = (
    "impressions",
    "clicks",
    "reported_conversions",
    "cost",
)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _find_metric(
    metric_evidence: Sequence[Mapping[str, Any]],
    metric: str,
) -> Mapping[str, Any] | None:
    for record in metric_evidence:
        if record.get("metric") == metric:
            return record
    return None


def _extract_sample_size(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> dict[str, dict[str, float]] | None:
    for record in metric_evidence:
        sample_size = record.get("sample_size")
        if not isinstance(sample_size, Mapping):
            continue

        normalized = {}
        for window in ("baseline", "current"):
            values = sample_size.get(window)
            if not isinstance(values, Mapping):
                return None

            normalized_values = {}
            for field in SAMPLE_FIELDS:
                value = values.get(field)
                if not _is_number(value) or value < 0:
                    return None
                normalized_values[field] = float(value)
            normalized[window] = normalized_values
        return normalized
    return None


def _change_pct(
    current_value: Any,
    baseline_value: Any,
) -> float | None:
    if (
        not _is_number(current_value)
        or not _is_number(baseline_value)
        or baseline_value == 0
    ):
        return None
    return (current_value - baseline_value) / baseline_value


def _supporting_evidence_ids(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> list[str]:
    evidence_ids = []
    for record in metric_evidence:
        if record.get("metric") not in {"cvr", "cpa"}:
            continue
        evidence_id = record.get("evidence_id")
        if isinstance(evidence_id, str) and evidence_id not in evidence_ids:
            evidence_ids.append(evidence_id)
    return evidence_ids


def _result(
    *,
    data_quality_status: str,
    reason: str,
    candidate_status: str | None,
    supporting_evidence_ids: list[str],
    sample_size: dict[str, dict[str, float]] | None,
) -> dict[str, Any]:
    return {
        "evidence_id": f"ev_data_quality_{data_quality_status}",
        "source_tool": "data_quality_checker",
        "data_quality_status": data_quality_status,
        "reason": reason,
        "candidate_status": candidate_status,
        "supporting_evidence_ids": supporting_evidence_ids,
        "sample_size": sample_size,
    }


def check_data_quality(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Check runtime-visible evidence for reported-conversion risk."""
    supporting_ids = _supporting_evidence_ids(metric_evidence)
    sample_size = _extract_sample_size(metric_evidence)
    if sample_size is None:
        return _result(
            data_quality_status="insufficient_signal",
            reason="Required runtime sample-size fields are unavailable.",
            candidate_status=None,
            supporting_evidence_ids=supporting_ids,
            sample_size=None,
        )

    baseline = sample_size["baseline"]
    current = sample_size["current"]
    current_active = (
        current["impressions"] > 0
        or current["clicks"] > 0
        or current["cost"] > 0
    )

    if current["reported_conversions"] == 0:
        if current_active:
            return _result(
                data_quality_status="suspicious",
                reason=(
                    "Current reported conversions are zero while traffic "
                    "or spend remains active."
                ),
                candidate_status="data_quality_blocked",
                supporting_evidence_ids=supporting_ids,
                sample_size=sample_size,
            )
        return _result(
            data_quality_status="insufficient_signal",
            reason=(
                "Current reported conversions are zero, but there is no "
                "active traffic or spend to evaluate."
            ),
            candidate_status=None,
            supporting_evidence_ids=supporting_ids,
            sample_size=sample_size,
        )

    if (
        baseline["reported_conversions"]
        < MIN_BASELINE_REPORTED_CONVERSIONS
        or baseline["clicks"] < MIN_BASELINE_CLICKS
    ):
        return _result(
            data_quality_status="insufficient_signal",
            reason=(
                "Baseline reported conversions or clicks are below the "
                "minimum needed for a partial-decline check."
            ),
            candidate_status=None,
            supporting_evidence_ids=supporting_ids,
            sample_size=sample_size,
        )

    cvr_evidence = _find_metric(metric_evidence, "cvr")
    if cvr_evidence is None:
        return _result(
            data_quality_status="insufficient_signal",
            reason="CVR evidence is unavailable for a partial-decline check.",
            candidate_status=None,
            supporting_evidence_ids=supporting_ids,
            sample_size=sample_size,
        )

    cvr_change_pct = _change_pct(
        cvr_evidence.get("current_value"),
        cvr_evidence.get("baseline_value"),
    )
    if cvr_change_pct is None:
        return _result(
            data_quality_status="insufficient_signal",
            reason="CVR change cannot be calculated from the available values.",
            candidate_status=None,
            supporting_evidence_ids=supporting_ids,
            sample_size=sample_size,
        )

    if current_active and cvr_change_pct <= PARTIAL_CVR_DROP_THRESHOLD:
        return _result(
            data_quality_status="suspicious",
            reason=(
                "Reported CVR declined materially from a sufficiently "
                "sampled baseline while traffic or spend remains active."
            ),
            candidate_status="data_quality_blocked",
            supporting_evidence_ids=supporting_ids,
            sample_size=sample_size,
        )

    return _result(
        data_quality_status="normal",
        reason=(
            "No supported hard failure or conservative partial-decline "
            "signal was detected."
        ),
        candidate_status=None,
        supporting_evidence_ids=supporting_ids,
        sample_size=sample_size,
    )
