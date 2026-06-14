"""Fixed, rules-only orchestration for a CPA spike diagnosis."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.control.state import (
    RunbookState,
    runtime_copy,
    validate_runtime_rows,
)
from adops_agent.evidence.action_selector import select_safe_actions
from adops_agent.evidence.claim_builder import build_claim
from adops_agent.tools.anomaly_detector import detect_cpa_spike
from adops_agent.tools.data_quality_checker import check_data_quality
from adops_agent.tools.metric_calculator import calculate_metric_evidence
from adops_agent.tools.metric_driver_analyzer import analyze_metric_driver
from adops_agent.tools.reliability_scorer import score_reliability
from adops_agent.tools.segment_analyzer import analyze_device_segments


RUNBOOK_ID = "cpa_spike"


def _alert_evidence(alert: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "evidence_id": "ev_alert_cpa_spike",
        "source_tool": "anomaly_detector",
        **dict(alert),
    }


def _input_summary(state: RunbookState) -> dict[str, Any]:
    return {
        "baseline_row_count": len(state.baseline_rows),
        "current_row_count": len(state.current_rows),
        "alert_source": (
            "input" if state.supplied_alert is not None else "generated"
        ),
    }


def _result(
    state: RunbookState,
    *,
    alert: Mapping[str, Any],
    evidence_status_candidate: str,
    unsupported_reason: str | None,
) -> dict[str, Any]:
    return {
        "runbook_id": RUNBOOK_ID,
        "input_summary": _input_summary(state),
        "alert": dict(alert),
        "evidence": state.evidence_store.list_all(),
        "claims": [dict(claim) for claim in state.claims],
        "safe_actions": [dict(action) for action in state.safe_actions],
        "runbook_trace": [
            dict(trace_record) for trace_record in state.runbook_trace
        ],
        "evidence_status_candidate": evidence_status_candidate,
        "unsupported_reason": unsupported_reason,
    }


def _build_claims(
    driver_evidence: Mapping[str, Any],
    data_quality_evidence: Mapping[str, Any],
) -> list[dict[str, Any]]:
    claim_inputs = (
        [data_quality_evidence, driver_evidence]
        if data_quality_evidence.get("data_quality_status") == "suspicious"
        else [driver_evidence, data_quality_evidence]
    )
    for evidence in claim_inputs:
        claim = build_claim([evidence])
        if claim.get("allowed_in_report") is True:
            return [claim]
    return [build_claim([driver_evidence, data_quality_evidence])]


def _candidate_status(
    data_quality_evidence: Mapping[str, Any],
    reliability_evidence: Mapping[str, Any],
    claims: Sequence[Mapping[str, Any]],
) -> str:
    if data_quality_evidence.get("candidate_status") == "data_quality_blocked":
        return "data_quality_blocked"
    if any(claim.get("claim_type") == "unsupported_pattern" for claim in claims):
        return "insufficient_data"
    if reliability_evidence.get("reliability") == "low":
        return "needs_human_review"
    return "sufficient"


def run_cpa_spike(
    baseline_rows: Sequence[Mapping[str, Any]],
    current_rows: Sequence[Mapping[str, Any]],
    *,
    alert: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Run the fixed CPA spike diagnostic sequence without policy decisions."""
    if alert is not None and not isinstance(alert, Mapping):
        raise TypeError("alert must be a mapping")

    state = RunbookState(
        baseline_rows=validate_runtime_rows(
            baseline_rows,
            name="baseline_rows",
        ),
        current_rows=validate_runtime_rows(
            current_rows,
            name="current_rows",
        ),
        supplied_alert=(
            runtime_copy(alert, name="alert") if alert is not None else None
        ),
    )

    metric_evidence = calculate_metric_evidence(
        state.baseline_rows,
        state.current_rows,
    )
    state.trace("metric_calculator")

    if state.supplied_alert is None:
        alert_result = detect_cpa_spike(metric_evidence)
        state.trace("anomaly_detector")
    else:
        alert_result = state.supplied_alert
        state.trace("anomaly_detector", "input_provided")

    alert_record = _alert_evidence(alert_result)

    if alert_result.get("alert_type") != "CPA_SPIKE":
        sample_status = alert_result.get("sample_size_status")
        candidate = (
            "insufficient_data"
            if sample_status in {"low", "unavailable"}
            else "no_relevant_alert"
        )
        state.trace("metric_driver_analyzer", "skipped_no_relevant_alert")
        state.trace("data_quality_checker", "skipped_no_relevant_alert")
        state.trace("segment_analyzer", "skipped_no_relevant_alert")
        state.trace("reliability_scorer", "skipped_no_relevant_alert")
        state.evidence_store.add_many([*metric_evidence, alert_record])
        state.trace("evidence_store", "available_evidence_stored")
        state.trace("claim_builder", "skipped_no_relevant_alert")
        state.trace("action_selector", "skipped_no_relevant_alert")
        return _result(
            state,
            alert=alert_result,
            evidence_status_candidate=candidate,
            unsupported_reason="no_relevant_alert",
        )

    driver_evidence = analyze_metric_driver(metric_evidence, alert_result)
    state.trace("metric_driver_analyzer")

    data_quality_evidence = check_data_quality(metric_evidence)
    state.trace("data_quality_checker")

    segment_evidence = analyze_device_segments(
        state.baseline_rows,
        state.current_rows,
    )
    state.trace("segment_analyzer")

    reliability_evidence = score_reliability(
        metric_evidence,
        data_quality_evidence,
        segment_evidence,
    )
    state.trace("reliability_scorer")

    state.evidence_store.add_many(
        [
            *metric_evidence,
            alert_record,
            driver_evidence,
            data_quality_evidence,
            segment_evidence,
            reliability_evidence,
        ]
    )
    state.trace("evidence_store")

    state.claims = _build_claims(driver_evidence, data_quality_evidence)
    state.trace("claim_builder")

    state.safe_actions = select_safe_actions(
        state.claims,
        state.evidence_store.list_all(),
    )
    state.trace("action_selector")

    return _result(
        state,
        alert=alert_result,
        evidence_status_candidate=_candidate_status(
            data_quality_evidence,
            reliability_evidence,
            state.claims,
        ),
        unsupported_reason=(
            state.claims[0].get("unsupported_reason")
            if state.claims
            and state.claims[0].get("claim_type") == "unsupported_pattern"
            else None
        ),
    )
