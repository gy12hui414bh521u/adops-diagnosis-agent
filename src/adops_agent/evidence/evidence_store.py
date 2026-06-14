"""In-memory storage for runtime-visible evidence records."""

from copy import deepcopy
from typing import Any


FORBIDDEN_METADATA_FIELDS = frozenset(
    {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "scenario_family",
        "injection_window",
        "injected_factors",
        "primary_hidden_driver",
        "secondary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    }
)


def _find_forbidden_field(value: Any) -> str | None:
    if isinstance(value, dict):
        for key, nested_value in value.items():
            if key in FORBIDDEN_METADATA_FIELDS:
                return key
            found = _find_forbidden_field(nested_value)
            if found is not None:
                return found
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            found = _find_forbidden_field(item)
            if found is not None:
                return found
    return None


def _validate_evidence(evidence: object) -> dict[str, Any]:
    if not isinstance(evidence, dict):
        raise TypeError("evidence must be a dict")

    evidence_id = evidence.get("evidence_id")
    if not isinstance(evidence_id, str) or not evidence_id.strip():
        raise ValueError("evidence_id must be a non-empty string")

    source_tool = evidence.get("source_tool")
    if not isinstance(source_tool, str) or not source_tool.strip():
        raise ValueError("source_tool must be a non-empty string")

    forbidden_field = _find_forbidden_field(evidence)
    if forbidden_field is not None:
        raise ValueError(
            "evidence must not contain hidden or eval-only field: "
            f"{forbidden_field}"
        )

    return evidence


class EvidenceStore:
    """Store evidence by ID while preserving insertion order."""

    def __init__(self) -> None:
        self._evidence_by_id: dict[str, dict[str, Any]] = {}

    def add(self, evidence: dict[str, Any]) -> None:
        """Validate and add one defensive copy of an evidence record."""
        validated = _validate_evidence(evidence)
        evidence_id = validated["evidence_id"]
        if evidence_id in self._evidence_by_id:
            raise ValueError(f"duplicate evidence_id: {evidence_id}")
        self._evidence_by_id[evidence_id] = deepcopy(validated)

    def add_many(self, evidence_records: list[dict[str, Any]]) -> None:
        """Atomically validate and add multiple evidence records."""
        if not isinstance(evidence_records, list):
            raise TypeError("evidence_records must be a list")

        validated_records = [
            _validate_evidence(evidence) for evidence in evidence_records
        ]
        new_ids = [record["evidence_id"] for record in validated_records]
        duplicate_ids = {
            evidence_id
            for evidence_id in new_ids
            if new_ids.count(evidence_id) > 1
            or evidence_id in self._evidence_by_id
        }
        if duplicate_ids:
            duplicate_id = sorted(duplicate_ids)[0]
            raise ValueError(f"duplicate evidence_id: {duplicate_id}")

        for record in validated_records:
            self._evidence_by_id[record["evidence_id"]] = deepcopy(record)

    def get(self, evidence_id: str) -> dict[str, Any]:
        """Return a defensive copy of evidence with the requested ID."""
        if evidence_id not in self._evidence_by_id:
            raise KeyError(f"evidence_id not found: {evidence_id}")
        return deepcopy(self._evidence_by_id[evidence_id])

    def list_all(self) -> list[dict[str, Any]]:
        """Return defensive copies in insertion order."""
        return [
            deepcopy(evidence)
            for evidence in self._evidence_by_id.values()
        ]

    def __len__(self) -> int:
        return len(self._evidence_by_id)
