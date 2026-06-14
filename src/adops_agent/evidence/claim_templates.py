"""Load the small, deterministic claim-template catalog."""

from pathlib import Path
from typing import Any

import yaml


DEFAULT_TEMPLATES_PATH = (
    Path(__file__).resolve().parents[3] / "configs" / "claim_templates.yaml"
)
REQUIRED_TEMPLATE_FIELDS = {
    "claim_type",
    "source_tool",
    "match",
    "required_fields",
    "statement",
}


def load_claim_templates(
    templates_path: str | Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Load and minimally validate claim templates from YAML."""
    path = (
        Path(templates_path)
        if templates_path is not None
        else DEFAULT_TEMPLATES_PATH
    )
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"claim templates could not be read: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError("claim templates contain invalid YAML") from exc

    if not isinstance(loaded, dict):
        raise ValueError("claim templates must be a mapping")
    templates = loaded.get("templates")
    if not isinstance(templates, dict) or not templates:
        raise ValueError("claim templates must include a non-empty templates mapping")

    validated = {}
    for template_id, template in templates.items():
        if not isinstance(template_id, str) or not template_id.strip():
            raise ValueError("claim template IDs must be non-empty strings")
        if not isinstance(template, dict):
            raise ValueError(f"claim template {template_id} must be a mapping")
        if not REQUIRED_TEMPLATE_FIELDS.issubset(template):
            raise ValueError(f"claim template {template_id} is incomplete")
        if (
            not isinstance(template["claim_type"], str)
            or not isinstance(template["source_tool"], str)
            or not isinstance(template["match"], dict)
            or not isinstance(template["required_fields"], list)
            or not all(
                isinstance(field, str)
                for field in template["required_fields"]
            )
            or not isinstance(template["statement"], str)
        ):
            raise ValueError(f"claim template {template_id} has invalid fields")
        validated[template_id] = template
    return validated
