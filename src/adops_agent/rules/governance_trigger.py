"""Deterministic check for whether RG2-full governance is warranted."""

from typing import Any


ACTIVE_RULES_REASON = "active_rules_count_exceeds_20"
WEEKLY_CHANGES_REASON = "weekly_rule_changes_at_least_3"
SAFETY_FAILURES_REASON = "safety_failures_present"
OWNER_SHOWCASE_REASON = "owner_selected_showcase_route"


def _require_non_negative_integer(value: Any, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{field} must be a non-negative integer")
    if value < 0:
        raise ValueError(f"{field} must be a non-negative integer")
    return value


def _require_boolean(value: Any, field: str) -> bool:
    if not isinstance(value, bool):
        raise TypeError(f"{field} must be a boolean")
    return value


def check_governance_trigger(
    *,
    active_rules_count: int,
    weekly_rule_changes: int,
    safety_failures: bool,
    owner_showcase_choice: bool,
) -> dict[str, Any]:
    """Evaluate every approved RG2-full trigger in a stable order."""
    active_rules_count = _require_non_negative_integer(
        active_rules_count,
        "active_rules_count",
    )
    weekly_rule_changes = _require_non_negative_integer(
        weekly_rule_changes,
        "weekly_rule_changes",
    )
    safety_failures = _require_boolean(
        safety_failures,
        "safety_failures",
    )
    owner_showcase_choice = _require_boolean(
        owner_showcase_choice,
        "owner_showcase_choice",
    )

    checked_conditions = {
        "active_rules_count_gt_20": active_rules_count > 20,
        "weekly_rule_changes_gte_3": weekly_rule_changes >= 3,
        "safety_failures": safety_failures,
        "owner_showcase_choice": owner_showcase_choice,
    }
    reason_by_condition = {
        "active_rules_count_gt_20": ACTIVE_RULES_REASON,
        "weekly_rule_changes_gte_3": WEEKLY_CHANGES_REASON,
        "safety_failures": SAFETY_FAILURES_REASON,
        "owner_showcase_choice": OWNER_SHOWCASE_REASON,
    }
    triggered_reasons = [
        reason_by_condition[condition]
        for condition, triggered in checked_conditions.items()
        if triggered
    ]
    should_enter_rg2 = bool(triggered_reasons)

    if not should_enter_rg2:
        decision_summary = (
            "RG2-full is not currently triggered; remain on RG1-lite."
        )
    elif owner_showcase_choice and len(triggered_reasons) == 1:
        decision_summary = (
            "RG2-full is triggered by the owner's explicit showcase-route "
            "choice, not by natural rule scale, change frequency, or a "
            "recorded safety failure."
        )
    else:
        decision_summary = (
            "RG2-full is triggered by: " + ", ".join(triggered_reasons) + "."
        )

    return {
        "should_enter_rg2": should_enter_rg2,
        "triggered_reasons": triggered_reasons,
        "checked_conditions": checked_conditions,
        "decision_summary": decision_summary,
    }
