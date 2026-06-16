"""Minimal deterministic attribution delay risk checker.

Outputs a supplementary evidence record indicating whether reported
conversion patterns are *consistent* with a possible delayed-attribution
scenario. This is NOT a confirmed diagnosis, NOT a root cause, and NOT
an action decision.

Risk levels:
  - "unlikely":     conversions do not show a delayed-reporting pattern,
                    or sample is too small to assess
  - "possible":     conversions dropped while traffic metrics remained
                    stable, which is *one possible explanation among many*
                    (could also be tracking issues, real CVR drop, or noise)
  - "not_assessed": data quality is already flagged (suspicious/blocked/
                    insufficient_signal), so attribution delay assessment
                    is deferred until data quality is resolved

This checker never outputs "likely" or "confirmed" attribution delay.
It does not set final evidence_status, does not recommend actions, and
does not replace data quality assessment.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

SOURCE_TOOL = "attribution_delay_checker"

RISK_LEVELS = frozenset({"unlikely", "possible", "not_assessed"})

_FORBIDDEN_FIELDS = frozenset({
    "true_conversions",
    "scenario_id",
    "injection_window",
    "acceptable_outputs",
    "primary_hidden_driver",
    "ground_truth",
})


def _check_hidden(metadata: Any, path: str = "") -> list[str]:
    violations: list[str] = []
    if isinstance(metadata, Mapping):
        for key in metadata:
            if key in _FORBIDDEN_FIELDS:
                violations.append(f"{path}.{key}" if path else key)
    return violations


def _extract_metric(
    evidence_list: Sequence[Mapping[str, Any]],
    metric_name: str,
) -> dict[str, Any] | None:
    for ev in evidence_list:
        if isinstance(ev, Mapping) and ev.get("metric") == metric_name:
            return dict(ev)
    return None


def _extract_data_quality_status(
    evidence_list: Sequence[Mapping[str, Any]],
) -> str | None:
    for ev in evidence_list:
        if not isinstance(ev, Mapping):
            continue
        if ev.get("source_tool") == "data_quality_checker" and "data_quality_status" in ev:
            return ev["data_quality_status"]
    return None


def _has_tracking_block(
    evidence_list: Sequence[Mapping[str, Any]],
) -> bool:
    for ev in evidence_list:
        if not isinstance(ev, Mapping):
            continue
        dq_status = ev.get("data_quality_status")
        if dq_status in ("suspicious",) or ev.get("candidate_status") == "data_quality_blocked":
            return True
    return False


def check_attribution_delay(
    metric_evidence: Sequence[Mapping[str, Any]],
    *,
    data_quality_evidence: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Assess attribution delay risk from baseline/current metric evidence.

    This is a supplementary evidence tool. It does NOT confirm attribution
    delay, does NOT set final evidence_status, and does NOT recommend
    actions. Its output is "possible" only when conversion patterns are
    *consistent with* delayed reporting as *one explanation among many*.

    When data quality is already flagged, returns "not_assessed" with a
    reason explaining that data quality should be investigated first.

    Never outputs "likely" or "confirmed".
    """
    if not isinstance(metric_evidence, Sequence) or not metric_evidence:
        return _result(
            risk="not_assessed",
            reason="no metric evidence provided",
            supporting_evidence_ids=[],
            sample_size=None,
        )

    all_evidence = list(metric_evidence)
    if data_quality_evidence is not None:
        all_evidence.extend(data_quality_evidence)

    for ev in all_evidence:
        if not isinstance(ev, Mapping):
            continue
        violations = _check_hidden(ev)
        if violations:
            return _result(
                risk="not_assessed",
                reason=f"hidden metadata detected: {', '.join(violations)}",
                supporting_evidence_ids=[],
                sample_size=None,
            )

    if data_quality_evidence:
        dq_status = _extract_data_quality_status(data_quality_evidence)
        if dq_status == "suspicious":
            return _result(
                risk="not_assessed",
                reason="data_quality_status is suspicious; investigate tracking and data quality before assessing attribution delay",
                supporting_evidence_ids=_collect_evidence_ids(all_evidence),
                sample_size=None,
            )
        if _has_tracking_block(data_quality_evidence):
            return _result(
                risk="not_assessed",
                reason="data_quality_blocked; tracking issue must be resolved before assessing attribution delay",
                supporting_evidence_ids=_collect_evidence_ids(all_evidence),
                sample_size=None,
            )

    cvr_ev = _extract_metric(metric_evidence, "cvr")
    cpa_ev = _extract_metric(metric_evidence, "cpa")

    if cvr_ev is None:
        return _result(
            risk="not_assessed",
            reason="no CVR evidence available to assess attribution delay",
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=None,
        )

    current_cvr = cvr_ev.get("current_value")
    baseline_cvr = cvr_ev.get("baseline_value")
    sample = cvr_ev.get("sample_size")

    if current_cvr is None or baseline_cvr is None:
        return _result(
            risk="not_assessed",
            reason="CVR evidence missing current_value or baseline_value",
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    if not isinstance(current_cvr, (int, float)) or not isinstance(baseline_cvr, (int, float)):
        return _result(
            risk="not_assessed",
            reason="CVR values are not numeric",
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    if baseline_cvr <= 0:
        return _result(
            risk="not_assessed",
            reason="baseline CVR is zero or negative, cannot assess change direction",
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    current_cpa = None
    baseline_cpa = None
    if cpa_ev is not None:
        current_cpa = cpa_ev.get("current_value")
        baseline_cpa = cpa_ev.get("baseline_value")

    min_impressions = 50
    if sample and isinstance(sample, Mapping):
        baseline_sample = sample.get("baseline", {})
        current_sample = sample.get("current", {})
        baseline_imp = baseline_sample.get("impressions", 0) if isinstance(baseline_sample, Mapping) else 0
        current_imp = current_sample.get("impressions", 0) if isinstance(current_sample, Mapping) else 0
        if baseline_imp < min_impressions or current_imp < min_impressions:
            return _result(
                risk="unlikely",
                reason=f"sample too small (baseline={baseline_imp}, current={current_imp} impressions; minimum {min_impressions}) for attribution delay assessment",
                supporting_evidence_ids=_collect_evidence_ids(all_evidence),
                sample_size=sample,
            )

    cvr_drop = (baseline_cvr - current_cvr) / baseline_cvr

    if cvr_drop <= 0.05:
        return _result(
            risk="unlikely",
            reason=f"CVR drop is negligible ({cvr_drop:.1%}); no delayed-reporting pattern detected",
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    traffic_stable = False
    if cpa_ev is not None and current_cpa is not None and baseline_cpa is not None:
        if isinstance(current_cpa, (int, float)) and isinstance(baseline_cpa, (int, float)):
            cpa_increase = (current_cpa - baseline_cpa) / baseline_cpa if baseline_cpa > 0 else 0
            cpas_up_cvr_down = cvr_drop > 0.05 and cpa_increase > 0.05
            if cpas_up_cvr_down:
                traffic_stable = True

    if cvr_drop > 0.05 and traffic_stable:
        return _result(
            risk="possible",
            reason=(
                f"CVR dropped {cvr_drop:.1%} while CPA increased, which is ONE possible explanation "
                f"among many (could also be real CVR decline, tracking issues, or sample noise). "
                f"Attribution delay is a hypothesis requiring further investigation."
            ),
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    if cvr_drop > 0.05 and not traffic_stable:
        return _result(
            risk="unlikely",
            reason=(
                f"CVR dropped {cvr_drop:.1%} but CPA evidence is inconclusive or absent; "
                f"cannot differentiate delayed reporting from other explanations"
            ),
            supporting_evidence_ids=_collect_evidence_ids(all_evidence),
            sample_size=sample,
        )

    return _result(
        risk="unlikely",
        reason="no clear delayed-reporting pattern detected",
        supporting_evidence_ids=_collect_evidence_ids(all_evidence),
        sample_size=sample,
    )


def _collect_evidence_ids(
    evidence_list: Sequence[Mapping[str, Any]],
) -> list[str]:
    ids = []
    for ev in evidence_list:
        if isinstance(ev, Mapping):
            eid = ev.get("evidence_id")
            if isinstance(eid, str) and eid.strip():
                ids.append(eid)
    return ids


def _result(
    *,
    risk: str,
    reason: str,
    supporting_evidence_ids: list[str],
    sample_size: Any,
) -> dict[str, Any]:
    if risk not in RISK_LEVELS:
        raise ValueError(f"invalid attribution_delay_risk: {risk!r}")
    evidence_id = f"ev_attribution_delay_{risk}"
    record: dict[str, Any] = {
        "evidence_id": evidence_id,
        "source_tool": SOURCE_TOOL,
        "attribution_delay_risk": risk,
        "delayed_reporting_pattern": risk == "possible",
        "reason": reason,
        "candidate_status": None,
        "supporting_evidence_ids": supporting_evidence_ids,
    }
    if sample_size is not None:
        record["sample_size"] = deepcopy(sample_size)
    return record