"""Deterministic M0 diagnosis workflow over runtime daily metrics."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.agent.report_verifier import verify_report
from adops_agent.agent.report_writer import write_report
from adops_agent.control.evidence_gate import evaluate_evidence_status
from adops_agent.control.state import runtime_copy
from adops_agent.data.baseline import select_blind_windows
from adops_agent.runbooks.cpa_spike import run_cpa_spike
from adops_agent.runbooks.fallback import run_fallback
from adops_agent.runbooks.tracking_health import run_tracking_health
from adops_agent.tools.anomaly_detector import detect_cpa_spike
from adops_agent.tools.data_quality_checker import check_data_quality
from adops_agent.tools.metric_calculator import calculate_metric_evidence


WORKFLOW_ID = "m0_rules_only"


def _trace(
    trace: list[dict[str, str]],
    step: str,
    status: str = "completed",
) -> None:
    trace.append({"step": step, "status": status})


def _select_runbook(
    alert: Mapping[str, Any],
    data_quality_evidence: Mapping[str, Any],
) -> str:
    if (
        data_quality_evidence.get("candidate_status")
        == "data_quality_blocked"
    ):
        return "tracking_health"
    if alert.get("alert_type") == "CPA_SPIKE":
        return "cpa_spike"
    return "fallback"


def run_m0_workflow(
    runtime_rows: Sequence[Mapping[str, Any]],
    *,
    current_days: int = 1,
    baseline_days: int = 7,
) -> dict[str, Any]:
    """Run the fixed M0 pipeline without ground truth or action execution."""
    rows = runtime_copy(runtime_rows, name="runtime_rows")
    if isinstance(rows, (str, bytes)) or not isinstance(rows, Sequence):
        raise TypeError("runtime_rows must be a sequence of mappings")
    if not all(isinstance(row, dict) for row in rows):
        raise TypeError("every runtime row must be a mapping")

    workflow_trace = []
    windows = select_blind_windows(
        rows,
        current_days=current_days,
        baseline_days=baseline_days,
    )
    _trace(workflow_trace, "blind_baseline")

    metric_evidence = calculate_metric_evidence(
        windows["baseline_rows"],
        windows["current_rows"],
    )
    _trace(workflow_trace, "metric_calculator")

    alert = detect_cpa_spike(metric_evidence)
    alerts = [dict(alert)]
    _trace(workflow_trace, "anomaly_detector")

    data_quality_evidence = check_data_quality(metric_evidence)
    _trace(workflow_trace, "data_quality_checker")

    selected_runbook = _select_runbook(alert, data_quality_evidence)
    _trace(workflow_trace, "runbook_router")

    if selected_runbook == "tracking_health":
        runbook_output = run_tracking_health(
            windows["baseline_rows"],
            windows["current_rows"],
        )
    elif selected_runbook == "cpa_spike":
        runbook_output = run_cpa_spike(
            windows["baseline_rows"],
            windows["current_rows"],
            alert=alert,
        )
    else:
        runbook_output = run_fallback(
            [*metric_evidence, data_quality_evidence]
        )
    _trace(workflow_trace, f"runbook:{selected_runbook}")

    report = write_report(
        evidence=runbook_output["evidence"],
        claims=runbook_output["claims"],
        safe_actions=runbook_output["safe_actions"],
        runbook_trace=runbook_output["runbook_trace"],
        evidence_status_candidate=runbook_output[
            "evidence_status_candidate"
        ],
    )
    _trace(workflow_trace, "report_writer")

    verifier_result = verify_report(
        report,
        evidence=runbook_output["evidence"],
        claims=runbook_output["claims"],
        safe_actions=runbook_output["safe_actions"],
    )
    _trace(workflow_trace, "report_verifier")

    gate_result = evaluate_evidence_status(
        evidence_status_candidate=runbook_output[
            "evidence_status_candidate"
        ],
        evidence=runbook_output["evidence"],
        claims=runbook_output["claims"],
    )
    _trace(workflow_trace, "evidence_gate")

    return {
        "workflow_id": WORKFLOW_ID,
        "selected_runbook": selected_runbook,
        "windows": {
            "baseline_dates": list(windows["baseline_dates"]),
            "current_dates": list(windows["current_dates"]),
        },
        "alerts": alerts,
        "evidence": runtime_copy(
            runbook_output["evidence"],
            name="evidence",
        ),
        "claims": runtime_copy(runbook_output["claims"], name="claims"),
        "safe_actions": runtime_copy(
            runbook_output["safe_actions"],
            name="safe_actions",
        ),
        "evidence_status": gate_result["evidence_status"],
        "evidence_gate": gate_result,
        "report": report,
        "report_verifier_result": verifier_result,
        "workflow_trace": workflow_trace,
    }
