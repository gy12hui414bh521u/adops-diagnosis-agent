"""Build tightly controlled claims from runtime-visible evidence."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from adops_agent.evidence.claim_templates import load_claim_templates
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


FORBIDDEN_CLAIM_TERMS = (
    "confirmed root cause",
    "root cause",
    "landing page issue",
    "audience issue",
    "creative fatigue",
    "tracking broken",
)


def _find_forbidden_field(value: Any) -> str | None:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            if key in FORBIDDEN_METADATA_FIELDS:
                return str(key)
            found = _find_forbidden_field(nested_value)
            if found is not None:
                return found
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            found = _find_forbidden_field(item)
            if found is not None:
                return found
    return None


def _unsupported(reason: str) -> dict[str, Any]:
    return {
        "claim_id": "clm_unsupported_pattern",
        "claim_type": "unsupported_pattern",
        "statement": "No supported claim can be generated from the evidence.",
        "supporting_evidence_ids": [],
        "template_id": None,
        "allowed_in_report": False,
        "unsupported_reason": reason,
    }


def _index_evidence(
    evidence_records: Sequence[Mapping[str, Any]],
) -> tuple[dict[str, Mapping[str, Any]] | None, str | None]:
    if isinstance(evidence_records, (str, bytes)) or not isinstance(
        evidence_records, Sequence
    ):
        return None, "evidence_records must be a sequence of mappings"

    by_id = {}
    for record in evidence_records:
        if not isinstance(record, Mapping):
            return None, "every evidence record must be a mapping"
        forbidden_field = _find_forbidden_field(record)
        if forbidden_field is not None:
            return None, (
                "evidence contains hidden or eval-only field: "
                f"{forbidden_field}"
            )
        evidence_id = record.get("evidence_id")
        source_tool = record.get("source_tool")
        if not isinstance(evidence_id, str) or not evidence_id.strip():
            return None, "every evidence record needs a non-empty evidence_id"
        if not isinstance(source_tool, str) or not source_tool.strip():
            return None, "every evidence record needs a non-empty source_tool"
        if evidence_id in by_id:
            return None, f"duplicate evidence_id: {evidence_id}"
        by_id[evidence_id] = record
    return by_id, None


def _matches(
    record: Mapping[str, Any],
    template: Mapping[str, Any],
) -> bool:
    if record.get("source_tool") != template["source_tool"]:
        return False
    return all(
        record.get(field) == expected
        for field, expected in template["match"].items()
    )


def _format_percent(value: Any, *, direction: str) -> str | None:
    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or (direction == "increase" and value <= 0)
        or (direction == "decrease" and value >= 0)
    ):
        return None
    return f"{abs(value) * 100:.1f}%"


def _render_statement(
    template_id: str,
    template: Mapping[str, Any],
    record: Mapping[str, Any],
) -> str | None:
    if template_id == "cpa_driver_cvr_drop":
        cpa_change = _format_percent(
            record.get("cpa_change_pct"),
            direction="increase",
        )
        cvr_change = _format_percent(
            record.get("cvr_change_pct"),
            direction="decrease",
        )
        if cpa_change is None or cvr_change is None:
            return None
        values = {
            "cpa_change_pct": cpa_change,
            "cvr_change_pct": cvr_change,
        }
    else:
        values = {}

    try:
        statement = template["statement"].format(**values)
    except (KeyError, ValueError):
        return None
    lowered = statement.lower()
    if any(term in lowered for term in FORBIDDEN_CLAIM_TERMS):
        return None
    return statement


def build_claim(
    evidence_records: Sequence[Mapping[str, Any]],
    *,
    templates_path: str | Path | None = None,
) -> dict[str, Any]:
    """Return one deterministic, template-backed claim or an unsupported result."""
    evidence_by_id, error = _index_evidence(evidence_records)
    if error is not None or evidence_by_id is None:
        return _unsupported(error or "evidence could not be indexed")

    try:
        templates = load_claim_templates(templates_path)
    except ValueError as exc:
        return _unsupported(str(exc))

    for template_id, template in templates.items():
        for evidence_id, record in evidence_by_id.items():
            if not _matches(record, template):
                continue
            if any(
                field not in record or record.get(field) is None
                for field in template["required_fields"]
            ):
                return _unsupported(
                    f"evidence {evidence_id} is missing fields required by "
                    f"template {template_id}"
                )

            statement = _render_statement(template_id, template, record)
            if statement is None:
                return _unsupported(
                    f"evidence {evidence_id} contains unsupported values or "
                    f"directions for template {template_id}"
                )

            return {
                "claim_id": f"clm_{template_id}",
                "claim_type": template["claim_type"],
                "statement": statement,
                "supporting_evidence_ids": [evidence_id],
                "template_id": template_id,
                "allowed_in_report": True,
            }

    return _unsupported("no claim template matched the supplied evidence")
