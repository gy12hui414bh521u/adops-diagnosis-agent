"""Fixed, rules-only orchestration for reported-conversion health checks."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.control.state import RunbookState, validate_runtime_rows
from adops_agent.evidence.action_selector import select_safe_actions
from adops_agent.evidence.claim_builder import build_claim
from adops_agent.tools.data_quality_checker import check_data_quality
from adops_agent.tools.metric_calculator import calculate_metric_evidence


RUNBOOK_ID = "tracking_health"


def _result(
    state: RunbookState,
    *,
    evidence_status_candidate: str,
    unsupported_reason: str | None,
) -> dict[str, Any]:
    return {
        "runbook_id": RUNBOOK_ID,
        "input_summary": {
            "baseline_row_count": len(state.baseline_rows),
            "current_row_count": len(state.current_rows),
        },
        "evidence": state.evidence_store.list_all(),
        "claims": [dict(claim) for claim in state.claims],
        "safe_actions": [dict(action) for action in state.safe_actions],
        "runbook_trace": [
            dict(trace_record) for trace_record in state.runbook_trace
        ],
        "evidence_status_candidate": evidence_status_candidate,
        "unsupported_reason": unsupported_reason,
    }


def run_tracking_health(
    baseline_rows: Sequence[Mapping[str, Any]],
    current_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Check reported-conversion health without confirming a root cause."""
    state = RunbookState(
        baseline_rows=validate_runtime_rows(
            baseline_rows,
            name="baseline_rows",
        ),
        current_rows=validate_runtime_rows(
            current_rows,
            name="current_rows",
        ),
    )

    metric_evidence = calculate_metric_evidence(
        state.baseline_rows,
        state.current_rows,
    )
    state.trace("metric_calculator")

    data_quality_evidence = check_data_quality(metric_evidence)
    state.trace("data_quality_checker")

    state.evidence_store.add_many(
        [*metric_evidence, data_quality_evidence]
    )
    state.trace("evidence_store")

    claim = build_claim([data_quality_evidence])
    state.claims = [claim]
    state.trace("claim_builder")

    state.safe_actions = select_safe_actions(
        state.claims,
        state.evidence_store.list_all(),
    )
    state.trace("action_selector")

    is_blocked = (
        data_quality_evidence.get("candidate_status")
        == "data_quality_blocked"
    )
    return _result(
        state,
        evidence_status_candidate=(
            "data_quality_blocked" if is_blocked else "insufficient_data"
        ),
        unsupported_reason=(
            None if is_blocked else claim.get("unsupported_reason")
        ),
    )
