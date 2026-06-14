"""Tests for the deterministic Tracking Health Runbook."""

from pathlib import Path

import pytest

from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
from adops_agent.runbooks.tracking_health import run_tracking_health


EXPECTED_TRACE = [
    "metric_calculator",
    "data_quality_checker",
    "evidence_store",
    "claim_builder",
    "action_selector",
]


def _row(
    *,
    impressions=2000,
    clicks=400,
    cost=400,
    conversions=40,
    revenue=800,
):
    return {
        "date": "2026-06-01",
        "campaign_id": "campaign-1",
        "device": "mobile",
        "impressions": impressions,
        "clicks": clicks,
        "cost": cost,
        "reported_conversions": conversions,
        "revenue": revenue,
    }


def _contains_key(value, key):
    if isinstance(value, dict):
        return key in value or any(
            _contains_key(nested, key) for nested in value.values()
        )
    if isinstance(value, list):
        return any(_contains_key(item, key) for item in value)
    return False


def test_hard_failure_returns_data_quality_blocked_candidate():
    result = run_tracking_health(
        [_row(conversions=40)],
        [_row(conversions=0)],
    )

    assert result["runbook_id"] == "tracking_health"
    assert result["evidence_status_candidate"] == "data_quality_blocked"
    assert result["claims"][0]["claim_type"] == "data_quality_risk"
    assert [record["step"] for record in result["runbook_trace"]] == (
        EXPECTED_TRACE
    )


def test_tracking_health_returns_tracking_checks_and_budget_guard():
    result = run_tracking_health(
        [_row(conversions=40)],
        [_row(conversions=0)],
    )

    assert [action["action_id"] for action in result["safe_actions"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert {
        action["action_id"] for action in result["safe_actions"]
    } <= APPROVED_ACTION_IDS


def test_tracking_health_is_conservative_and_not_final_policy():
    result = run_tracking_health(
        [_row(conversions=40)],
        [_row(conversions=0)],
    )

    assert not _contains_key(result, "evidence_status")
    text = str(result).lower()
    assert "tracking broken" not in text
    assert "confirmed" not in text
    assert "root cause" not in text
    assert "executed" not in text
    assert "execution_result" not in text


def test_non_suspicious_signal_degrades_without_tracking_claim():
    result = run_tracking_health(
        [_row(conversions=40)],
        [_row(conversions=40)],
    )

    assert result["evidence_status_candidate"] == "insufficient_data"
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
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
def test_hidden_or_eval_metadata_is_rejected(forbidden_field):
    current = _row(conversions=0)
    current["nested"] = {forbidden_field: "hidden"}

    with pytest.raises(ValueError, match=forbidden_field):
        run_tracking_health([_row()], [current])


def test_tracking_runbook_has_no_execution_or_governance_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "runbooks"
        / "tracking_health.py"
    ).read_text(encoding="utf-8").lower()

    assert "requests" not in source
    assert "http" not in source
    assert "execute(" not in source
    assert "llm" not in source
    assert "planner" not in source
    assert "policyengine" not in source
    assert "evidencegate" not in source
    assert "partial_cvr_drop_threshold" not in source
