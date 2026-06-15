"""Tests for strict RG1-lite rule catalog loading."""

from copy import deepcopy

import pytest
import yaml

from adops_agent.rules.rule_loader import (
    load_action_relevance_rules,
    load_evidence_status_rules,
)


def _evidence_rule(rule_id="sample_rule_v1", priority=10):
    return {
        "rule_id": rule_id,
        "owner": "diagnosis_core",
        "version": 1,
        "priority": priority,
        "description": "Test evidence rule.",
        "required_tests": ["test_policy"],
        "when": {"field": "sample_size_status", "equals": "low"},
        "output": {
            "policy_status": "insufficient_data",
            "blocked_actions": ["increase_budget"],
            "effect": "test_effect",
        },
    }


def _action_rule(rule_id="action_rule_v1", priority=10):
    return {
        "rule_id": rule_id,
        "owner": "diagnosis_core",
        "version": 1,
        "priority": priority,
        "description": "Test action rule.",
        "required_tests": ["test_action"],
        "when": {"field": "policy_status", "equals": "insufficient_data"},
        "output": {
            "allowed_action_ids": ["extend_observation_window"],
            "effect": "filter_actions",
        },
    }


def _write_catalog(path, key, rules):
    path.write_text(
        yaml.safe_dump({"version": 1, key: rules}, sort_keys=False),
        encoding="utf-8",
    )


def test_legal_rule_catalogs_load_with_complete_metadata():
    evidence_rules = load_evidence_status_rules()
    action_rules = load_action_relevance_rules()

    assert [rule["rule_id"] for rule in evidence_rules] == [
        "dq_tracking_blocks_budget_v1",
        "sample_low_requires_more_data_v1",
    ]
    assert [rule["rule_id"] for rule in action_rules] == [
        "tracking_safe_actions_only_v1",
        "insufficient_data_observation_only_v1",
    ]
    for rule in [*evidence_rules, *action_rules]:
        assert {
            "rule_id",
            "owner",
            "version",
            "priority",
            "description",
            "required_tests",
        } <= set(rule)


def test_duplicate_rule_id_is_rejected(tmp_path):
    path = tmp_path / "rules.yaml"
    rule = _evidence_rule()
    _write_catalog(
        path,
        "evidence_status_rules",
        [rule, deepcopy(rule)],
    )

    with pytest.raises(ValueError, match="duplicate rule_id"):
        load_evidence_status_rules(path)


def test_missing_required_field_is_rejected(tmp_path):
    path = tmp_path / "rules.yaml"
    rule = _evidence_rule()
    del rule["required_tests"]
    _write_catalog(path, "evidence_status_rules", [rule])

    with pytest.raises(ValueError, match="missing fields: required_tests"):
        load_evidence_status_rules(path)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("priority", "high", "priority must be"),
        ("priority", True, "priority must be"),
        ("version", "1", "version must be"),
        ("version", 0, "version must be"),
        ("required_tests", [], "required_tests must be"),
        ("required_tests", "test_policy", "required_tests must be"),
    ],
)
def test_malformed_metadata_is_rejected(
    tmp_path,
    field,
    value,
    message,
):
    path = tmp_path / "rules.yaml"
    rule = _evidence_rule()
    rule[field] = value
    _write_catalog(path, "evidence_status_rules", [rule])

    with pytest.raises(ValueError, match=message):
        load_evidence_status_rules(path)


def test_rules_are_sorted_by_priority_then_rule_id(tmp_path):
    path = tmp_path / "rules.yaml"
    rules = [
        _evidence_rule("z_low", priority=10),
        _evidence_rule("b_high", priority=100),
        _evidence_rule("a_high", priority=100),
    ]
    _write_catalog(path, "evidence_status_rules", rules)

    loaded = load_evidence_status_rules(path)

    assert [rule["rule_id"] for rule in loaded] == [
        "a_high",
        "b_high",
        "z_low",
    ]


def test_action_rules_reject_non_allowlisted_or_forbidden_actions(tmp_path):
    path = tmp_path / "rules.yaml"
    for action_id in ("pause_campaign", "invented_action"):
        rule = _action_rule()
        rule["output"]["allowed_action_ids"] = [action_id]
        _write_catalog(path, "action_relevance_rules", [rule])

        with pytest.raises(ValueError, match="safe allowlist"):
            load_action_relevance_rules(path)
