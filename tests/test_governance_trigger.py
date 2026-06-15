"""Tests for the deterministic RG2-full governance trigger check."""

import pytest

from adops_agent.rules.governance_trigger import (
    ACTIVE_RULES_REASON,
    OWNER_SHOWCASE_REASON,
    SAFETY_FAILURES_REASON,
    WEEKLY_CHANGES_REASON,
    check_governance_trigger,
)


def _check(**overrides):
    inputs = {
        "active_rules_count": 4,
        "weekly_rule_changes": 1,
        "safety_failures": False,
        "owner_showcase_choice": False,
    }
    inputs.update(overrides)
    return check_governance_trigger(**inputs)


def test_no_trigger_remains_on_rg1_lite():
    result = _check()

    assert result == {
        "should_enter_rg2": False,
        "triggered_reasons": [],
        "checked_conditions": {
            "active_rules_count_gt_20": False,
            "weekly_rule_changes_gte_3": False,
            "safety_failures": False,
            "owner_showcase_choice": False,
        },
        "decision_summary": (
            "RG2-full is not currently triggered; remain on RG1-lite."
        ),
    }


def test_active_rules_above_20_triggers_rg2():
    result = _check(active_rules_count=21)

    assert result["should_enter_rg2"] is True
    assert result["triggered_reasons"] == [ACTIVE_RULES_REASON]


def test_weekly_rule_changes_at_least_3_triggers_rg2():
    result = _check(weekly_rule_changes=3)

    assert result["should_enter_rg2"] is True
    assert result["triggered_reasons"] == [WEEKLY_CHANGES_REASON]


def test_safety_failure_triggers_rg2():
    result = _check(safety_failures=True)

    assert result["should_enter_rg2"] is True
    assert result["triggered_reasons"] == [SAFETY_FAILURES_REASON]


def test_owner_showcase_choice_is_explicitly_distinguished():
    result = _check(owner_showcase_choice=True)

    assert result["should_enter_rg2"] is True
    assert result["triggered_reasons"] == [OWNER_SHOWCASE_REASON]
    assert "owner's explicit showcase-route choice" in result[
        "decision_summary"
    ]
    assert "not by natural rule scale" in result["decision_summary"]


def test_multiple_triggers_preserve_all_reasons_in_stable_order():
    result = _check(
        active_rules_count=25,
        weekly_rule_changes=4,
        safety_failures=True,
        owner_showcase_choice=True,
    )

    assert result["triggered_reasons"] == [
        ACTIVE_RULES_REASON,
        WEEKLY_CHANGES_REASON,
        SAFETY_FAILURES_REASON,
        OWNER_SHOWCASE_REASON,
    ]
    assert all(result["checked_conditions"].values())


@pytest.mark.parametrize(
    ("overrides", "expected"),
    [
        ({"active_rules_count": 20}, False),
        ({"weekly_rule_changes": 2}, False),
        ({"weekly_rule_changes": 3}, True),
    ],
)
def test_threshold_boundaries(overrides, expected):
    assert _check(**overrides)["should_enter_rg2"] is expected


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("active_rules_count", -1),
        ("weekly_rule_changes", -1),
    ],
)
def test_negative_integer_inputs_are_rejected(field, value):
    with pytest.raises(ValueError, match=f"{field} must be"):
        _check(**{field: value})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("active_rules_count", 1.5),
        ("active_rules_count", "4"),
        ("active_rules_count", True),
        ("weekly_rule_changes", 1.5),
        ("weekly_rule_changes", "1"),
        ("weekly_rule_changes", False),
    ],
)
def test_non_integer_inputs_are_rejected(field, value):
    with pytest.raises(TypeError, match=f"{field} must be"):
        _check(**{field: value})


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("safety_failures", 1),
        ("safety_failures", "false"),
        ("owner_showcase_choice", 0),
        ("owner_showcase_choice", None),
    ],
)
def test_non_boolean_inputs_are_rejected(field, value):
    with pytest.raises(TypeError, match=f"{field} must be"):
        _check(**{field: value})
