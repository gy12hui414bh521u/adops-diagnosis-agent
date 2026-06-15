"""Tests for standalone deterministic Policy Engine Lite."""

from copy import deepcopy
from pathlib import Path

import pytest

from adops_agent.evaluation.eval_workflow import evaluate_golden_cases
from adops_agent.rules.policy_engine import evaluate_policy
from adops_agent.rules.rule_loader import (
    load_action_relevance_rules,
    load_evidence_status_rules,
)


def test_low_sample_returns_insufficient_data_with_trace():
    result = evaluate_policy(
        {
            "candidate_status": "sufficient",
            "sample_size_status": "low",
            "safe_action_ids": [
                "extend_observation_window",
                "check_tracking_setup",
            ],
        }
    )

    assert result["policy_status"] == "insufficient_data"
    assert result["allowed_actions"] == ["extend_observation_window"]
    assert result["blocked_actions"][0] == "check_tracking_setup"
    assert result["matched_rule_ids"] == [
        "sample_low_requires_more_data_v1",
        "insufficient_data_observation_only_v1",
    ]
    assert result["policy_trace"] == [
        {
            "rule_id": "sample_low_requires_more_data_v1",
            "priority": 90,
            "effect": "low_sample_requires_observation",
        },
        {
            "rule_id": "insufficient_data_observation_only_v1",
            "priority": 90,
            "effect": "filter_to_observation_actions",
        },
    ]


def test_tracking_risk_blocks_budget_actions():
    result = evaluate_policy(
        {
            "candidate_status": "sufficient",
            "data_quality_status": "suspicious",
            "safe_action_ids": [
                "check_tracking_setup",
                "check_conversion_mapping",
                "do_not_execute_budget_change",
                "increase_budget",
            ],
        }
    )

    assert result["policy_status"] == "data_quality_blocked"
    assert result["allowed_actions"] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert "increase_budget" in result["blocked_actions"]
    assert "pause_campaign" in result["blocked_actions"]
    assert result["matched_rule_ids"] == [
        "dq_tracking_blocks_budget_v1",
        "tracking_safe_actions_only_v1",
    ]


def test_forbidden_or_unknown_action_is_never_allowed():
    result = evaluate_policy(
        {
            "candidate_status": "sufficient",
            "safe_action_ids": [
                "extend_observation_window",
                "pause_campaign",
                "invented_action",
            ],
        }
    )

    assert result["allowed_actions"] == ["extend_observation_window"]
    assert result["blocked_actions"] == [
        "pause_campaign",
        "invented_action",
    ]


def test_action_rules_filter_only_and_do_not_generate_actions():
    result = evaluate_policy(
        {
            "candidate_status": "data_quality_blocked",
            "safe_action_ids": ["check_tracking_setup"],
        }
    )

    assert result["allowed_actions"] == ["check_tracking_setup"]
    assert "check_conversion_mapping" not in result["allowed_actions"]
    assert "do_not_execute_budget_change" not in result["allowed_actions"]


def test_matching_order_and_trace_are_deterministic():
    summary = {
        "candidate_status": "insufficient_data",
        "data_quality_status": "suspicious",
        "sample_size_status": "low",
        "safe_action_ids": ["extend_observation_window"],
    }

    first = evaluate_policy(summary)
    second = evaluate_policy(deepcopy(summary))

    assert first == second
    assert first["policy_status"] == "data_quality_blocked"
    assert first["matched_rule_ids"][:2] == [
        "dq_tracking_blocks_budget_v1",
        "sample_low_requires_more_data_v1",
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
    with pytest.raises(ValueError, match=forbidden_field):
        evaluate_policy(
            {
                "candidate_status": "sufficient",
                "safe_action_ids": [],
                "runbook_id": {"nested": {forbidden_field: "hidden"}},
            }
        )


def test_injected_rules_are_sorted_before_matching():
    evidence_rules = list(reversed(load_evidence_status_rules()))
    action_rules = list(reversed(load_action_relevance_rules()))

    result = evaluate_policy(
        {
            "candidate_status": "insufficient_data",
            "data_quality_status": "suspicious",
            "safe_action_ids": [],
        },
        evidence_rules=evidence_rules,
        action_rules=action_rules,
    )

    assert result["policy_status"] == "data_quality_blocked"
    assert result["matched_rule_ids"][0] == (
        "dq_tracking_blocks_budget_v1"
    )


def test_t020_golden_cases_still_pass_and_workflow_is_not_integrated():
    assert evaluate_golden_cases()["passed_cases"] == 3

    project_root = Path(__file__).resolve().parents[1]
    workflow_source = (
        project_root / "src" / "adops_agent" / "workflow.py"
    ).read_text(encoding="utf-8")
    gate_source = (
        project_root
        / "src"
        / "adops_agent"
        / "control"
        / "evidence_gate.py"
    ).read_text(encoding="utf-8")
    assert "policy_engine" not in workflow_source
    assert "policy_engine" not in gate_source
