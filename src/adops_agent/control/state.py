"""Minimal state container for deterministic M0 runbooks."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any

from adops_agent.evidence.evidence_store import (
    FORBIDDEN_METADATA_FIELDS,
    EvidenceStore,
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


def runtime_copy(value: Any, *, name: str) -> Any:
    """Return a defensive copy after rejecting hidden/eval metadata."""
    forbidden_field = _find_forbidden_field(value)
    if forbidden_field is not None:
        raise ValueError(
            f"{name} must not contain hidden or eval-only field: "
            f"{forbidden_field}"
        )
    return deepcopy(value)


def validate_runtime_rows(
    rows: Sequence[Mapping[str, Any]],
    *,
    name: str,
) -> list[dict[str, Any]]:
    """Validate a runtime row sequence without imposing a new schema."""
    if isinstance(rows, (str, bytes)) or not isinstance(rows, Sequence):
        raise TypeError(f"{name} must be a sequence of mappings")

    copied_rows = runtime_copy(rows, name=name)
    if not copied_rows:
        raise ValueError(f"{name} must not be empty")
    if not all(isinstance(row, dict) for row in copied_rows):
        raise TypeError(f"every {name} row must be a mapping")
    return copied_rows


@dataclass
class RunbookState:
    """Hold one runbook's runtime-visible inputs and derived artifacts."""

    baseline_rows: list[dict[str, Any]]
    current_rows: list[dict[str, Any]]
    supplied_alert: dict[str, Any] | None = None
    evidence_store: EvidenceStore = field(default_factory=EvidenceStore)
    claims: list[dict[str, Any]] = field(default_factory=list)
    safe_actions: list[dict[str, Any]] = field(default_factory=list)
    runbook_trace: list[dict[str, str]] = field(default_factory=list)

    def trace(self, step: str, status: str = "completed") -> None:
        self.runbook_trace.append({"step": step, "status": status})
