"""End-to-end tests for the deterministic M0 workflow."""

from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path

import pytest

from adops_agent.data.scenario_generator import (
    generate_cpa_spike_clean_scenario,
)
from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
from adops_agent.workflow import run_m0_workflow


EXPECTED_TRACE = [
    "blind_baseline",
    "metric_calculator",
    "anomaly_detector",
    "data_quality_checker",
    "runbook_router",
]


def _row(
    day,
    *,
    impressions=2000,
    clicks=400,
    cost=400,
    conversions=40,
    revenue=800,
):
    return {
        "date": day.isoformat(),
        "campaign_id": "campaign-1",
        "device": "mobile",
        "impressions": impressions,
        "clicks": clicks,
        "cost": cost,
        "reported_conversions": conversions,
        "revenue": revenue,
    }


def _tracking_rows():
    start = date(2026, 7, 1)
    rows = [
        _row(start + timedelta(days=offset))
        for offset in range(8)
    ]
    rows[-1]["reported_conversions"] = 0
    rows[-1]["revenue"] = 0
    return rows


def _low_sample_rows():
    start = date(2026, 8, 1)
    return [
        _row(
            start + timedelta(days=offset),
            impressions=20,
            clicks=4,
            cost=4,
            conversions=1,
            revenue=20,
        )
        for offset in range(2)
    ]


def _normal_rows():
    start = date(2026, 9, 1)
    return [
        _row(start + timedelta(days=offset))
        for offset in range(8)
    ]


def _assert_references_are_valid(result):
    evidence_ids = {
        record["evidence_id"] for record in result["evidence"]
    }
    claim_ids = {claim["claim_id"] for claim in result["claims"]}
    action_ids = {
        action["action_id"] for action in result["safe_actions"]
    }

    for claim in result["claims"]:
        assert set(claim.get("supporting_evidence_ids", [])) <= evidence_ids
    for action in result["safe_actions"]:
        assert set(action.get("supporting_evidence_ids", [])) <= evidence_ids
        assert set(action.get("supporting_claim_ids", [])) <= claim_ids
    assert action_ids <= APPROVED_ACTION_IDS


def _contains_key(value, key):
    if isinstance(value, dict):
        return key in value or any(
            _contains_key(nested, key) for nested in value.values()
        )
    if isinstance(value, list):
        return any(_contains_key(item, key) for item in value)
    return False


def test_clean_cpa_spike_runs_end_to_end():
    scenario = generate_cpa_spike_clean_scenario(
        baseline_days=7,
        current_days=7,
        start_date=date(2026, 6, 1),
        seed=9,
        conversion_factor=0.6,
    )

    result = run_m0_workflow(
        scenario["runtime_rows"],
        baseline_days=7,
        current_days=7,
    )

    assert result["workflow_id"] == "m0_rules_only"
    assert result["selected_runbook"] == "cpa_spike"
    assert result["alerts"][0]["alert_type"] == "CPA_SPIKE"
    assert result["evidence_status"] == "sufficient"
    assert result["evidence_gate"]["source"] == "evidence_gate"
    assert result["report_verifier_result"]["valid"] is True
    assert result["claims"][0]["allowed_in_report"] is True
    _assert_references_are_valid(result)


def test_tracking_risk_takes_priority_and_blocks_data_quality():
    result = run_m0_workflow(_tracking_rows())

    assert result["selected_runbook"] == "tracking_health"
    assert result["evidence_status"] == "data_quality_blocked"
    assert result["evidence_gate"]["reason_code"] == (
        "candidate_data_quality_blocked"
    )
    assert [action["action_id"] for action in result["safe_actions"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert result["report_verifier_result"]["valid"] is True
    _assert_references_are_valid(result)


def test_low_sample_uses_fallback_and_insufficient_data():
    result = run_m0_workflow(
        _low_sample_rows(),
        baseline_days=1,
        current_days=1,
    )

    assert result["selected_runbook"] == "fallback"
    assert result["alerts"][0]["sample_size_status"] == "low"
    assert result["evidence_status"] == "insufficient_data"
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert [action["action_id"] for action in result["safe_actions"]] == [
        "extend_observation_window"
    ]
    assert result["report_verifier_result"]["valid"] is True


def test_no_relevant_alert_uses_fallback_and_human_review():
    result = run_m0_workflow(_normal_rows())

    assert result["selected_runbook"] == "fallback"
    assert result["alerts"][0]["alert_type"] is None
    assert result["alerts"][0]["sample_size_status"] == "sufficient"
    assert result["evidence_status"] == "needs_human_review"
    assert result["evidence_gate"]["reason_code"] == (
        "unsupported_claim_pattern"
    )
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert result["report_verifier_result"]["valid"] is True


@pytest.mark.parametrize(
    "forbidden_field",
    [
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "scenario_family",
        "injection_window",
        "injected_factors",
        "primary_hidden_driver",
        "secondary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    ],
)
def test_runtime_rejects_hidden_or_eval_metadata(forbidden_field):
    rows = _tracking_rows()
    rows[0]["nested"] = {forbidden_field: "hidden"}

    with pytest.raises(ValueError, match=forbidden_field):
        run_m0_workflow(rows)


def test_workflow_does_not_mutate_runtime_rows():
    rows = _tracking_rows()
    original = deepcopy(rows)

    run_m0_workflow(rows)

    assert rows == original


def test_workflow_trace_contains_fixed_key_steps():
    result = run_m0_workflow(_tracking_rows())
    steps = [record["step"] for record in result["workflow_trace"]]

    assert steps[:5] == EXPECTED_TRACE
    assert steps[-4:] == [
        "runbook:tracking_health",
        "report_writer",
        "report_verifier",
        "evidence_gate",
    ]


def test_only_evidence_gate_and_workflow_expose_final_status():
    result = run_m0_workflow(_tracking_rows())

    assert "evidence_status" in result
    assert "evidence_status" in result["evidence_gate"]
    assert not _contains_key(result["report"], "evidence_status")
    assert all(
        "evidence_status" not in record for record in result["evidence"]
    )
    assert all(
        "evidence_status" not in claim for claim in result["claims"]
    )
    assert all(
        "evidence_status" not in action
        for action in result["safe_actions"]
    )

    project_root = Path(__file__).resolve().parents[1]
    runbook_sources = [
        (
            project_root
            / "src"
            / "adops_agent"
            / "runbooks"
            / filename
        ).read_text(encoding="utf-8")
        for filename in ("cpa_spike.py", "tracking_health.py", "fallback.py")
    ]
    report_source = (
        project_root
        / "src"
        / "adops_agent"
        / "agent"
        / "report_writer.py"
    ).read_text(encoding="utf-8")
    assert all('"evidence_status":' not in source for source in runbook_sources)
    assert '"evidence_status":' not in report_source


def test_gate_result_is_traceable_to_candidate_reason_and_evidence():
    result = run_m0_workflow(_tracking_rows())
    gate = result["evidence_gate"]
    evidence_ids = {
        record["evidence_id"] for record in result["evidence"]
    }

    assert gate["candidate_status"] == "data_quality_blocked"
    assert gate["reason_code"]
    assert set(gate["supporting_evidence_ids"]) == evidence_ids


def test_no_policy_engine_rule_governance_or_action_execution_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    sources = "\n".join(
        (
            project_root / relative_path
        ).read_text(encoding="utf-8").lower()
        for relative_path in (
            "src/adops_agent/control/rules_control.py",
            "src/adops_agent/control/evidence_gate.py",
            "src/adops_agent/workflow.py",
        )
    )

    assert "policyengine" not in sources
    assert "policy_engine" not in sources
    assert "rule registry" not in sources
    assert "rule_loader" not in sources
    assert "openai" not in sources
    assert "prompt" not in sources
    assert "requests" not in sources
    assert "adops_agent.rules" not in sources
    assert (project_root / "configs" / "rules").is_dir()
    assert (project_root / "src" / "adops_agent" / "rules" / "policy_engine.py").is_file()
