"""Tests for the fixed CPA spike runbook orchestration."""

from pathlib import Path

import pytest

from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
from adops_agent.runbooks.cpa_spike import run_cpa_spike


EXPECTED_FULL_TRACE = [
    "metric_calculator",
    "anomaly_detector",
    "metric_driver_analyzer",
    "data_quality_checker",
    "segment_analyzer",
    "reliability_scorer",
    "evidence_store",
    "claim_builder",
    "action_selector",
]
FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "policy_decision",
    "confidence",
    "executed",
    "execution_result",
}


def _row(
    *,
    device,
    impressions=2000,
    clicks=400,
    cost=400,
    conversions=40,
    revenue=800,
):
    return {
        "date": "2026-06-01",
        "campaign_id": "campaign-1",
        "device": device,
        "impressions": impressions,
        "clicks": clicks,
        "cost": cost,
        "reported_conversions": conversions,
        "revenue": revenue,
    }


def _cvr_drop_windows():
    baseline = [
        _row(device="mobile"),
        _row(device="desktop"),
    ]
    current = [
        _row(device="mobile", conversions=16),
        _row(device="desktop", conversions=32),
    ]
    return baseline, current


def _data_quality_risk_windows():
    baseline = [
        _row(device="mobile"),
        _row(device="desktop"),
    ]
    current = [
        _row(device="mobile", conversions=0),
        _row(device="desktop", conversions=0),
    ]
    return baseline, current


def _trace_steps(result):
    return [record["step"] for record in result["runbook_trace"]]


def _contains_key(value, key):
    if isinstance(value, dict):
        return key in value or any(
            _contains_key(nested_value, key)
            for nested_value in value.values()
        )
    if isinstance(value, list):
        return any(_contains_key(item, key) for item in value)
    return False


def test_cpa_spike_runs_the_complete_fixed_flow():
    baseline, current = _cvr_drop_windows()

    result = run_cpa_spike(baseline, current)

    assert result["runbook_id"] == "cpa_spike"
    assert result["alert"]["alert_type"] == "CPA_SPIKE"
    assert _trace_steps(result) == EXPECTED_FULL_TRACE
    assert result["unsupported_reason"] is None
    assert result["evidence_status_candidate"] == "sufficient"
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(result)
    assert not _contains_key(result, "evidence_status")


def test_evidence_store_collects_all_tool_evidence_in_order():
    baseline, current = _cvr_drop_windows()

    result = run_cpa_spike(baseline, current)

    assert [record["source_tool"] for record in result["evidence"]] == [
        "metric_calculator",
        "metric_calculator",
        "metric_calculator",
        "metric_calculator",
        "metric_calculator",
        "anomaly_detector",
        "metric_driver_analyzer",
        "data_quality_checker",
        "segment_analyzer",
        "reliability_scorer",
    ]
    evidence_ids = [record["evidence_id"] for record in result["evidence"]]
    assert len(evidence_ids) == len(set(evidence_ids))


def test_claims_only_reference_evidence_that_exists_in_the_store():
    baseline, current = _cvr_drop_windows()

    result = run_cpa_spike(baseline, current)

    evidence_ids = {
        record["evidence_id"] for record in result["evidence"]
    }
    assert result["claims"][0]["claim_type"] == "metric_driver"
    assert set(result["claims"][0]["supporting_evidence_ids"]) <= evidence_ids


def test_safe_actions_are_always_from_the_closed_allowlist():
    baseline, current = _data_quality_risk_windows()

    result = run_cpa_spike(
        baseline,
        current,
        alert={
            "alert_type": "CPA_SPIKE",
            "metric": "cpa",
            "current_value": None,
            "baseline_value": 10.0,
            "change_pct": None,
            "severity": "high",
            "recommended_runbook": "cpa_spike",
            "sample_size_status": "sufficient",
        },
    )

    assert result["safe_actions"]
    assert {
        action["action_id"] for action in result["safe_actions"]
    } <= APPROVED_ACTION_IDS
    assert all("execution_result" not in action for action in result["safe_actions"])


def test_data_quality_risk_returns_tracking_checks_and_budget_guard():
    baseline, current = _data_quality_risk_windows()
    supplied_alert = {
        "alert_type": "CPA_SPIKE",
        "metric": "cpa",
        "current_value": None,
        "baseline_value": 10.0,
        "change_pct": None,
        "severity": "high",
        "recommended_runbook": "cpa_spike",
        "sample_size_status": "sufficient",
    }

    result = run_cpa_spike(baseline, current, alert=supplied_alert)

    assert [action["action_id"] for action in result["safe_actions"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert result["claims"][0]["claim_type"] == "data_quality_risk"
    assert result["evidence_status_candidate"] == "data_quality_blocked"
    assert result["input_summary"]["alert_source"] == "input"


def test_no_cpa_spike_alert_exits_without_downstream_diagnosis():
    baseline = [_row(device="mobile"), _row(device="desktop")]
    current = [_row(device="mobile"), _row(device="desktop")]

    result = run_cpa_spike(baseline, current)

    assert result["alert"]["alert_type"] is None
    assert result["claims"] == []
    assert result["safe_actions"] == []
    assert result["evidence_status_candidate"] == "no_relevant_alert"
    assert result["unsupported_reason"] == "no_relevant_alert"
    assert all(
        record["status"] == "skipped_no_relevant_alert"
        for record in result["runbook_trace"][2:6]
    )


def test_low_sample_exits_as_insufficient_data_without_forcing_diagnosis():
    baseline = [
        _row(
            device="mobile",
            impressions=100,
            clicks=20,
            cost=100,
            conversions=10,
        )
    ]
    current = [
        _row(
            device="mobile",
            impressions=100,
            clicks=20,
            cost=100,
            conversions=5,
        )
    ]

    result = run_cpa_spike(baseline, current)

    assert result["alert"]["sample_size_status"] == "low"
    assert result["evidence_status_candidate"] == "insufficient_data"
    assert result["unsupported_reason"] == "no_relevant_alert"
    assert result["claims"] == []
    assert result["safe_actions"] == []


def test_unsupported_driver_safely_degrades_to_observation_action():
    baseline = [
        _row(device="mobile", cost=400, conversions=40),
        _row(device="desktop", cost=400, conversions=40),
    ]
    current = [
        _row(device="mobile", cost=600, conversions=40),
        _row(device="desktop", cost=600, conversions=40),
    ]

    result = run_cpa_spike(baseline, current)

    assert result["alert"]["alert_type"] == "CPA_SPIKE"
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert result["evidence_status_candidate"] == "insufficient_data"
    assert [action["action_id"] for action in result["safe_actions"]] == [
        "extend_observation_window"
    ]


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
def test_hidden_or_eval_metadata_is_rejected_before_tools_run(forbidden_field):
    baseline, current = _cvr_drop_windows()
    current[0]["nested"] = {forbidden_field: "hidden"}

    with pytest.raises(ValueError, match=forbidden_field):
        run_cpa_spike(baseline, current)


def test_hidden_metadata_in_supplied_alert_is_rejected():
    baseline, current = _cvr_drop_windows()
    alert = {
        "alert_type": "CPA_SPIKE",
        "sample_size_status": "sufficient",
        "nested": {"ground_truth": "hidden"},
    }

    with pytest.raises(ValueError, match="ground_truth"):
        run_cpa_spike(baseline, current, alert=alert)


def test_runbook_is_rules_only_and_does_not_execute_actions():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "runbooks"
        / "cpa_spike.py"
    ).read_text(encoding="utf-8").lower()

    assert "requests" not in source
    assert "http" not in source
    assert "llm" not in source
    assert "planner" not in source
    assert "execute(" not in source
    assert "policyengine" not in source
    assert "evidencegate" not in source
    assert "cpa_spike_threshold" not in source
