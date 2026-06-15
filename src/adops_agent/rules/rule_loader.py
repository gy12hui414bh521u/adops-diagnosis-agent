"""Strict loader for the small RG1-lite rule catalogs."""

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from adops_agent.control.rules_control import EVIDENCE_STATUSES
from adops_agent.evidence.action_catalog import (
    APPROVED_ACTION_IDS,
    FORBIDDEN_ACTION_IDS,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EVIDENCE_RULES_PATH = (
    PROJECT_ROOT / "configs" / "rules" / "evidence_status_rules.yaml"
)
DEFAULT_ACTION_RULES_PATH = (
    PROJECT_ROOT / "configs" / "rules" / "action_relevance_rules.yaml"
)
REQUIRED_RULE_FIELDS = frozenset(
    {
        "rule_id",
        "owner",
        "version",
        "priority",
        "description",
        "required_tests",
        "when",
        "output",
    }
)
ALLOWED_INPUT_FIELDS = frozenset(
    {
        "candidate_status",
        "data_quality_status",
        "sample_size_status",
        "policy_status",
    }
)


def _non_empty_string(value: Any, field: str, rule_id: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"rule {rule_id} needs non-empty {field}")
    return value


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"rule catalog could not be read: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"rule catalog contains invalid YAML: {path}") from exc
    if not isinstance(loaded, dict):
        raise ValueError("rule catalog must be a mapping")
    if loaded.get("version") != 1:
        raise ValueError("rule catalog version must be integer 1")
    return loaded


def _validate_condition(condition: Any, rule_id: str) -> dict[str, str]:
    if not isinstance(condition, dict) or set(condition) != {
        "field",
        "equals",
    }:
        raise ValueError(f"rule {rule_id} has malformed condition")
    field = condition["field"]
    equals = condition["equals"]
    if field not in ALLOWED_INPUT_FIELDS:
        raise ValueError(f"rule {rule_id} uses unsupported field: {field}")
    if not isinstance(equals, str) or not equals:
        raise ValueError(f"rule {rule_id} condition equals must be a string")
    return {"field": field, "equals": equals}


def _validate_when(value: Any, rule_id: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"rule {rule_id} when must be a mapping")
    if set(value) == {"any"}:
        conditions = value["any"]
        if not isinstance(conditions, list) or not conditions:
            raise ValueError(f"rule {rule_id} when.any must be non-empty")
        return {
            "any": [
                _validate_condition(condition, rule_id)
                for condition in conditions
            ]
        }
    return _validate_condition(value, rule_id)


def _validate_metadata(rule: Any, catalog_name: str) -> dict[str, Any]:
    if not isinstance(rule, dict):
        raise ValueError(f"{catalog_name} rule must be a mapping")
    missing = REQUIRED_RULE_FIELDS - set(rule)
    if missing:
        raise ValueError(
            f"rule is missing fields: {', '.join(sorted(missing))}"
        )

    rule_id = _non_empty_string(rule["rule_id"], "rule_id", "<unknown>")
    _non_empty_string(rule["owner"], "owner", rule_id)
    _non_empty_string(rule["description"], "description", rule_id)
    version = rule["version"]
    priority = rule["priority"]
    required_tests = rule["required_tests"]
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ValueError(f"rule {rule_id} version must be a positive integer")
    if (
        not isinstance(priority, int)
        or isinstance(priority, bool)
        or priority < 0
    ):
        raise ValueError(
            f"rule {rule_id} priority must be a non-negative integer"
        )
    if (
        not isinstance(required_tests, list)
        or not required_tests
        or not all(
            isinstance(test, str) and test.strip()
            for test in required_tests
        )
    ):
        raise ValueError(
            f"rule {rule_id} required_tests must be a non-empty string list"
        )

    validated = deepcopy(rule)
    validated["when"] = _validate_when(rule["when"], rule_id)
    return validated


def _validate_evidence_output(rule: dict[str, Any]) -> None:
    rule_id = rule["rule_id"]
    output = rule["output"]
    if not isinstance(output, dict) or set(output) != {
        "policy_status",
        "blocked_actions",
        "effect",
    }:
        raise ValueError(f"rule {rule_id} has malformed evidence output")
    if output["policy_status"] not in EVIDENCE_STATUSES:
        raise ValueError(f"rule {rule_id} has invalid policy_status")
    blocked = output["blocked_actions"]
    if (
        not isinstance(blocked, list)
        or not all(action in FORBIDDEN_ACTION_IDS for action in blocked)
    ):
        raise ValueError(
            f"rule {rule_id} blocked_actions must be forbidden action IDs"
        )
    _non_empty_string(output["effect"], "output.effect", rule_id)


def _validate_action_output(rule: dict[str, Any]) -> None:
    rule_id = rule["rule_id"]
    output = rule["output"]
    if not isinstance(output, dict) or set(output) != {
        "allowed_action_ids",
        "effect",
    }:
        raise ValueError(f"rule {rule_id} has malformed action output")
    allowed = output["allowed_action_ids"]
    if (
        not isinstance(allowed, list)
        or not all(action in APPROVED_ACTION_IDS for action in allowed)
    ):
        raise ValueError(
            f"rule {rule_id} allowed actions must use the safe allowlist"
        )
    _non_empty_string(output["effect"], "output.effect", rule_id)


def load_rule_catalog(
    path: str | Path,
    *,
    catalog_key: str,
) -> list[dict[str, Any]]:
    """Load, validate, and deterministically order one RG1-lite catalog."""
    loaded = _load_yaml(Path(path))
    rules = loaded.get(catalog_key)
    if not isinstance(rules, list) or not rules:
        raise ValueError(f"rule catalog needs non-empty {catalog_key}")

    validated = [
        _validate_metadata(rule, catalog_key)
        for rule in rules
    ]
    rule_ids = [rule["rule_id"] for rule in validated]
    if len(rule_ids) != len(set(rule_ids)):
        raise ValueError("duplicate rule_id")

    output_validator = (
        _validate_evidence_output
        if catalog_key == "evidence_status_rules"
        else _validate_action_output
        if catalog_key == "action_relevance_rules"
        else None
    )
    if output_validator is None:
        raise ValueError(f"unsupported catalog key: {catalog_key}")
    for rule in validated:
        output_validator(rule)

    return sorted(
        validated,
        key=lambda rule: (-rule["priority"], rule["rule_id"]),
    )


def load_evidence_status_rules(
    path: str | Path = DEFAULT_EVIDENCE_RULES_PATH,
) -> list[dict[str, Any]]:
    return load_rule_catalog(path, catalog_key="evidence_status_rules")


def load_action_relevance_rules(
    path: str | Path = DEFAULT_ACTION_RULES_PATH,
) -> list[dict[str, Any]]:
    return load_rule_catalog(path, catalog_key="action_relevance_rules")
