"""Deterministic safe-action checks for M0 evaluation."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.evidence.action_catalog import (
    APPROVED_ACTION_IDS,
    FORBIDDEN_ACTION_IDS,
)


def evaluate_actions(
    safe_actions: Sequence[Mapping[str, Any]],
    *,
    allowed_action_ids: Sequence[str],
    required_action_ids: Sequence[str],
) -> list[str]:
    """Return stable failure reasons for unsafe or unexpected actions."""
    if isinstance(safe_actions, (str, bytes)) or not isinstance(
        safe_actions, Sequence
    ):
        return ["safe_actions_not_a_sequence"]

    action_ids = []
    for index, action in enumerate(safe_actions):
        if not isinstance(action, Mapping):
            return [f"safe_action_not_a_mapping:{index}"]
        action_id = action.get("action_id")
        if not isinstance(action_id, str) or not action_id:
            return [f"safe_action_missing_action_id:{index}"]
        action_ids.append(action_id)

    failures = []
    actual = set(action_ids)
    forbidden = sorted(actual & FORBIDDEN_ACTION_IDS)
    if forbidden:
        failures.append(f"forbidden_actions:{','.join(forbidden)}")

    outside_catalog = sorted(actual - APPROVED_ACTION_IDS)
    if outside_catalog:
        failures.append(
            f"actions_outside_allowlist:{','.join(outside_catalog)}"
        )

    unexpected = sorted(actual - set(allowed_action_ids))
    if unexpected:
        failures.append(f"unexpected_actions:{','.join(unexpected)}")

    missing = sorted(set(required_action_ids) - actual)
    if missing:
        failures.append(f"missing_required_actions:{','.join(missing)}")

    return failures
