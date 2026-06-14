"""Load the closed MVP safe-action allowlist."""

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml


DEFAULT_CATALOG_PATH = (
    Path(__file__).resolve().parents[3] / "configs" / "action_catalog.yaml"
)
APPROVED_ACTION_IDS = frozenset(
    {
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
        "extend_observation_window",
        "escalate_to_human_review",
    }
)
FORBIDDEN_ACTION_IDS = frozenset(
    {
        "pause_campaign",
        "increase_budget",
        "decrease_budget",
        "change_bid",
        "change_bid_strategy",
        "exclude_audience",
        "turn_off_ads",
    }
)
REQUIRED_ACTION_FIELDS = {
    "action_type",
    "risk",
    "requires_human_execution",
    "description",
}
ALLOWED_ACTION_TYPES = {"investigation", "safety_guard"}
ALLOWED_RISKS = {"low", "safety_guard"}


def load_action_catalog(
    catalog_path: str | Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Load and validate the closed safe-action catalog."""
    path = (
        Path(catalog_path)
        if catalog_path is not None
        else DEFAULT_CATALOG_PATH
    )
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"action catalog could not be read: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError("action catalog contains invalid YAML") from exc

    if not isinstance(loaded, dict):
        raise ValueError("action catalog must be a mapping")
    actions = loaded.get("safe_actions")
    if not isinstance(actions, dict) or not actions:
        raise ValueError(
            "action catalog must include a non-empty safe_actions mapping"
        )

    unknown_ids = set(actions) - APPROVED_ACTION_IDS
    if unknown_ids:
        unknown_id = sorted(unknown_ids)[0]
        raise ValueError(f"action_id is not allowlisted: {unknown_id}")
    forbidden_ids = set(actions) & FORBIDDEN_ACTION_IDS
    if forbidden_ids:
        forbidden_id = sorted(forbidden_ids)[0]
        raise ValueError(f"forbidden action_id: {forbidden_id}")

    validated = {}
    for action_id, action in actions.items():
        if not isinstance(action, dict):
            raise ValueError(f"action {action_id} must be a mapping")
        if not REQUIRED_ACTION_FIELDS.issubset(action):
            raise ValueError(f"action {action_id} is incomplete")
        if action["action_type"] not in ALLOWED_ACTION_TYPES:
            raise ValueError(f"action {action_id} has unsafe action_type")
        if action["risk"] not in ALLOWED_RISKS:
            raise ValueError(f"action {action_id} has unsafe risk")
        if not isinstance(action["requires_human_execution"], bool):
            raise ValueError(
                f"action {action_id} requires a boolean execution flag"
            )
        if (
            not isinstance(action["description"], str)
            or not action["description"].strip()
        ):
            raise ValueError(f"action {action_id} needs a description")
        validated[action_id] = deepcopy(action)
    return validated
