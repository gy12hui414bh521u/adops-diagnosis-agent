"""Deterministic CPA alert detection from metric evidence."""

from collections.abc import Mapping, Sequence
from typing import Any


CPA_SPIKE_THRESHOLD = 0.25
CPA_HIGH_SEVERITY_THRESHOLD = 0.50
CPA_MIN_REPORTED_CONVERSIONS = 20


def _find_cpa_evidence(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> Mapping[str, Any] | None:
    for record in metric_evidence:
        if record["metric"] == "cpa":
            return record
    return None


def _base_result(
    *,
    current_value: float | None,
    baseline_value: float | None,
    change_pct: float | None,
    sample_size_status: str,
) -> dict[str, Any]:
    return {
        "alert_type": None,
        "metric": "cpa",
        "current_value": current_value,
        "baseline_value": baseline_value,
        "change_pct": change_pct,
        "severity": None,
        "recommended_runbook": None,
        "sample_size_status": sample_size_status,
    }


def detect_cpa_spike(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Detect a CPA spike without statistical-significance claims."""
    cpa_evidence = _find_cpa_evidence(metric_evidence)
    if cpa_evidence is None:
        return _base_result(
            current_value=None,
            baseline_value=None,
            change_pct=None,
            sample_size_status="unavailable",
        )

    current_value = cpa_evidence["current_value"]
    baseline_value = cpa_evidence["baseline_value"]
    sample_size = cpa_evidence["sample_size"]
    baseline_conversions = sample_size["baseline"]["reported_conversions"]
    current_conversions = sample_size["current"]["reported_conversions"]

    if (
        baseline_conversions < CPA_MIN_REPORTED_CONVERSIONS
        or current_conversions < CPA_MIN_REPORTED_CONVERSIONS
    ):
        return _base_result(
            current_value=current_value,
            baseline_value=baseline_value,
            change_pct=None,
            sample_size_status="low",
        )

    if (
        current_value is None
        or baseline_value is None
        or baseline_value == 0
    ):
        return _base_result(
            current_value=current_value,
            baseline_value=baseline_value,
            change_pct=None,
            sample_size_status="sufficient",
        )

    change_pct = (current_value - baseline_value) / baseline_value
    result = _base_result(
        current_value=current_value,
        baseline_value=baseline_value,
        change_pct=change_pct,
        sample_size_status="sufficient",
    )
    if change_pct < CPA_SPIKE_THRESHOLD:
        return result

    result["alert_type"] = "CPA_SPIKE"
    result["severity"] = (
        "high"
        if change_pct >= CPA_HIGH_SEVERITY_THRESHOLD
        else "medium"
    )
    result["recommended_runbook"] = "cpa_spike"
    return result
