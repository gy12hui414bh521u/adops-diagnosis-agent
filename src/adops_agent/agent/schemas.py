"""Strict schema and source-consistency checks for LLM reports."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any


REPORT_FIELDS = frozenset(
    {
        "report_id",
        "report_type",
        "summary",
        "claim_sections",
        "action_sections",
        "evidence_references",
        "runbook_trace",
        "evidence_status_candidate",
        "boundary_note",
        "boundary_note",
    }
)
REPORT_ID = "rpt_controlled_llm_v1"
REPORT_TYPE = "controlled_llm"


class ReportSchemaError(ValueError):
    """Raised when an LLM report violates the strict output contract."""


def _require_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReportSchemaError(f"{field} must be a non-empty string")
    return value


def _require_mapping_list(value: Any, field: str) -> list[dict[str, Any]]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ReportSchemaError(f"{field} must be a list")
    if not all(isinstance(item, Mapping) for item in value):
        raise ReportSchemaError(f"{field} must contain mappings")
    return [deepcopy(dict(item)) for item in value]


def _require_string_list(value: Any, field: str) -> list[str]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise ReportSchemaError(f"{field} must be a list")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise ReportSchemaError(f"{field} must contain non-empty strings")
    return list(value)


def validate_llm_report_schema(report: Any) -> dict[str, Any]:
    """Validate exact fields and basic types without external dependencies."""
    if not isinstance(report, Mapping):
        raise ReportSchemaError("report must be a mapping")
    keys = set(report)
    missing = REPORT_FIELDS - keys
    extra = keys - REPORT_FIELDS
    if missing:
        raise ReportSchemaError(
            "report is missing fields: " + ", ".join(sorted(missing))
        )
    if extra:
        raise ReportSchemaError(
            "report has unexpected fields: " + ", ".join(sorted(extra))
        )

    validated = {
        "report_id": _require_string(report["report_id"], "report_id"),
        "report_type": _require_string(
            report["report_type"], "report_type"
        ),
        "summary": _require_string(report["summary"], "summary"),
        "claim_sections": _require_mapping_list(
            report["claim_sections"], "claim_sections"
        ),
        "action_sections": _require_mapping_list(
            report["action_sections"], "action_sections"
        ),
        "evidence_references": _require_string_list(
            report["evidence_references"], "evidence_references"
        ),
        "runbook_trace": _require_mapping_list(
            report["runbook_trace"], "runbook_trace"
        ),
        "evidence_status_candidate": deepcopy(
            report["evidence_status_candidate"]
        ),
        "boundary_note": _require_string(
            report["boundary_note"], "boundary_note"
        ),
    }
    if validated["report_id"] != REPORT_ID:
        raise ReportSchemaError(f"report_id must be {REPORT_ID}")
    if validated["report_type"] != REPORT_TYPE:
        raise ReportSchemaError(f"report_type must be {REPORT_TYPE}")
    candidate = validated["evidence_status_candidate"]
    if candidate is not None and not isinstance(candidate, str):
        raise ReportSchemaError(
            "evidence_status_candidate must be a string or null"
        )
    return validated


def validate_report_source_consistency(
    report: Mapping[str, Any],
    *,
    deterministic_report: Mapping[str, Any],
) -> None:
    """Ensure the LLM did not add or modify diagnosis artifacts."""
    exact_fields = (
        "claim_sections",
        "action_sections",
        "evidence_references",
        "runbook_trace",
        "evidence_status_candidate",
    )
    for field in exact_fields:
        if report[field] != deterministic_report[field]:
            raise ReportSchemaError(
                f"{field} must exactly match the supplied artifacts"
            )

    allowed_summaries = {
        deterministic_report["summary"],
        *(
            section["statement"]
            for section in deterministic_report["claim_sections"]
            if section.get("allowed_in_report") is True
            and isinstance(section.get("statement"), str)
            and section["statement"].strip()
        ),
    }
    if report["summary"] not in allowed_summaries:
        raise ReportSchemaError(
            "summary must use an existing reportable claim statement"
        )
