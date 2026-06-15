"""Standalone deterministic Policy Engine Lite for RG1 rules."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.control.rules_control import EVIDENCE_STATUSES
from adops_agent.evidence.action_catalog import (
    APPROVED_ACTION_IDS,
    FORBIDDEN_ACTION_IDS,
)
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS
from adops_agent.rules.rule_loader import (
    load_action_relevance_rules,
    load_evidence_status_rules,
)


ALLOWED_SUMMARY_FIELDS = frozenset(
    {
        "runbook_id",
        "candidate_status",
        "data_quality_status",
        "sample_size_status",
        "safe_action_ids",
    }
)


def _find_forbidden_field(value: Any) -> str | None:
    if isinstance(value, Mapping):
        for key, nested in value.items():
            if key in FORBIDDEN_METADATA_FIELDS:
                return str(key)
            found = _find_forbidden_field(nested)
            if found is not None:
                return found
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        for item in value:
            found = _find_forbidden_field(item)
            if found is not None:
                return found
    return None


def _validate_summary(summary: Any) -> dict[str, Any]:
    if not isinstance(summary, Mapping):
        raise TypeError("policy summary must be a mapping")
    forbidden = _find_forbidden_field(summary)
    if forbidden is not None:
        raise ValueError(
            "policy summary must not contain hidden or eval-only field: "
            f"{forbidden}"
        )
    unknown = set(summary) - ALLOWED_SUMMARY_FIELDS
    if unknown:
        raise ValueError(
            "policy summary has unsupported fields: "
            + ", ".join(sorted(unknown))
        )

    copied = deepcopy(dict(summary))
    action_ids = copied.get("safe_action_ids", [])
    if isinstance(action_ids, (str, bytes)) or not isinstance(
        action_ids, Sequence
    ):
        raise TypeError("safe_action_ids must be a sequence of strings")
    if not all(isinstance(action, str) and action for action in action_ids):
        raise ValueError("safe_action_ids must contain non-empty strings")
    copied["safe_action_ids"] = list(action_ids)
    return copied


def _condition_matches(
    condition: Mapping[str, str],
    context: Mapping[str, Any],
) -> bool:
    return context.get(condition["field"]) == condition["equals"]


def _rule_matches(rule: Mapping[str, Any], context: Mapping[str, Any]) -> bool:
    when = rule["when"]
    if "any" in when:
        return any(
            _condition_matches(condition, context)
            for condition in when["any"]
        )
    return _condition_matches(when, context)


def _trace_record(rule: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "rule_id": rule["rule_id"],
        "priority": rule["priority"],
        "effect": rule["output"]["effect"],
    }


def evaluate_policy(
    summary: Mapping[str, Any],
    *,
    evidence_rules: Sequence[Mapping[str, Any]] | None = None,
    action_rules: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Apply RG1-lite rules without becoming the workflow status owner."""
    context = _validate_summary(summary)
    loaded_evidence_rules = (
        list(evidence_rules)
        if evidence_rules is not None
        else load_evidence_status_rules()
    )
    loaded_action_rules = (
        list(action_rules)
        if action_rules is not None
        else load_action_relevance_rules()
    )
    loaded_evidence_rules.sort(
        key=lambda rule: (-rule["priority"], rule["rule_id"])
    )
    loaded_action_rules.sort(
        key=lambda rule: (-rule["priority"], rule["rule_id"])
    )

    matched_evidence = [
        rule
        for rule in loaded_evidence_rules
        if _rule_matches(rule, context)
    ]
    if matched_evidence:
        winning_status_rule = matched_evidence[0]
        policy_status = winning_status_rule["output"]["policy_status"]
    else:
        candidate = context.get("candidate_status")
        policy_status = (
            candidate
            if candidate in EVIDENCE_STATUSES
            else "needs_human_review"
        )

    action_context = {**context, "policy_status": policy_status}
    matched_action = [
        rule
        for rule in loaded_action_rules
        if _rule_matches(rule, action_context)
    ]

    supplied_actions = context["safe_action_ids"]
    safe_supplied = [
        action
        for action in supplied_actions
        if action in APPROVED_ACTION_IDS
    ]
    unsafe_supplied = [
        action
        for action in supplied_actions
        if action not in APPROVED_ACTION_IDS
    ]

    if matched_action:
        relevant_ids = set(
            matched_action[0]["output"]["allowed_action_ids"]
        )
        allowed_actions = [
            action for action in safe_supplied if action in relevant_ids
        ]
        irrelevant_safe = [
            action for action in safe_supplied if action not in relevant_ids
        ]
    else:
        allowed_actions = list(safe_supplied)
        irrelevant_safe = []

    explicitly_blocked = {
        action
        for rule in matched_evidence
        for action in rule["output"]["blocked_actions"]
    }
    blocked_actions = []
    for action in [
        *supplied_actions,
        *sorted(explicitly_blocked),
    ]:
        if (
            action in unsafe_supplied
            or action in irrelevant_safe
            or action in explicitly_blocked
            or action in FORBIDDEN_ACTION_IDS
        ) and action not in blocked_actions:
            blocked_actions.append(action)

    matched_rules = [*matched_evidence, *matched_action]
    return {
        "policy_status": policy_status,
        "policy_decision": (
            "rules_matched" if matched_rules else "no_matching_rule"
        ),
        "allowed_actions": allowed_actions,
        "blocked_actions": blocked_actions,
        "matched_rule_ids": [
            rule["rule_id"] for rule in matched_rules
        ],
        "policy_trace": [
            _trace_record(rule) for rule in matched_rules
        ],
    }
