"""Deterministic metric-level explanation for CPA changes."""

from collections.abc import Mapping, Sequence
from typing import Any


CPC_STABLE_TOLERANCE = 0.10
CPC_INCREASE_THRESHOLD = 0.20
CVR_DROP_THRESHOLD = -0.20

REQUIRED_METRICS = ("cpa", "cpc", "cvr")


def _find_metric_evidence(
    metric_evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Mapping[str, Any]]:
    found = {}
    for record in metric_evidence:
        metric = record.get("metric")
        if metric in REQUIRED_METRICS and metric not in found:
            found[metric] = record
    return found


def _change_pct(record: Mapping[str, Any] | None) -> float | None:
    if record is None:
        return None

    current_value = record.get("current_value")
    baseline_value = record.get("baseline_value")
    if (
        not isinstance(current_value, (int, float))
        or isinstance(current_value, bool)
        or not isinstance(baseline_value, (int, float))
        or isinstance(baseline_value, bool)
        or baseline_value == 0
    ):
        return None

    return (current_value - baseline_value) / baseline_value


def _supporting_evidence_ids(
    evidence_by_metric: Mapping[str, Mapping[str, Any]],
) -> list[str]:
    evidence_ids = []
    for metric in REQUIRED_METRICS:
        record = evidence_by_metric.get(metric)
        if record is not None:
            evidence_id = record.get("evidence_id")
            if isinstance(evidence_id, str):
                evidence_ids.append(evidence_id)
    return evidence_ids


def _is_cpa_spike_context(alert_context: Mapping[str, Any] | None) -> bool:
    if alert_context is None:
        return True
    return alert_context.get("alert_type") == "CPA_SPIKE"


def analyze_metric_driver(
    metric_evidence: Sequence[Mapping[str, Any]],
    alert_context: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Explain a CPA increase using CPC and CVR metric movements."""
    evidence_by_metric = _find_metric_evidence(metric_evidence)
    cpa_change_pct = _change_pct(evidence_by_metric.get("cpa"))
    cpc_change_pct = _change_pct(evidence_by_metric.get("cpc"))
    cvr_change_pct = _change_pct(evidence_by_metric.get("cvr"))

    metric_driver = "INCONCLUSIVE"
    driver_reason = (
        "Required CPA, CPC, and CVR changes are unavailable or do not "
        "match a supported metric-level pattern."
    )

    changes_are_available = all(
        value is not None
        for value in (cpa_change_pct, cpc_change_pct, cvr_change_pct)
    )
    if (
        changes_are_available
        and cpa_change_pct > 0
        and _is_cpa_spike_context(alert_context)
    ):
        cpc_increased = cpc_change_pct >= CPC_INCREASE_THRESHOLD
        cvr_dropped = cvr_change_pct <= CVR_DROP_THRESHOLD
        cpc_stable = abs(cpc_change_pct) <= CPC_STABLE_TOLERANCE

        if cpc_increased and cvr_dropped:
            metric_driver = "MIXED_DRIVER"
            driver_reason = (
                "CPA increased while CPC increased and CVR decreased; "
                "both metric movements can contribute to higher CPA."
            )
        elif cpc_increased:
            metric_driver = "CPC_INCREASE"
            driver_reason = (
                "CPA increased alongside a material CPC increase without "
                "a simultaneous material CVR drop."
            )
        elif cvr_dropped and cpc_stable:
            metric_driver = "CVR_DROP"
            driver_reason = (
                "CPA increased while CVR decreased materially and CPC "
                "remained within the stable range."
            )

    return {
        "evidence_id": f"ev_metric_driver_{metric_driver.lower()}",
        "source_tool": "metric_driver_analyzer",
        "metric_driver": metric_driver,
        "driver_reason": driver_reason,
        "cpa_change_pct": cpa_change_pct,
        "cpc_change_pct": cpc_change_pct,
        "cvr_change_pct": cvr_change_pct,
        "supporting_evidence_ids": _supporting_evidence_ids(
            evidence_by_metric
        ),
    }
