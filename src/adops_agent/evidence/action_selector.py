"""Select recommendation-only actions from runtime-visible signals."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from adops_agent.evidence.action_catalog import load_action_catalog
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


DATA_QUALITY_ACTION_IDS = (
    "check_tracking_setup",
    "check_conversion_mapping",
    "do_not_execute_budget_change",
)
INSUFFICIENT_ACTION_IDS = ("extend_observation_window",)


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


def _validate_records(
    records: Sequence[Mapping[str, Any]],
    *,
    name: str,
) -> list[Mapping[str, Any]]:
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        raise TypeError(f"{name} must be a sequence of mappings")

    validated = []
    for record in records:
        if not isinstance(record, Mapping):
            raise TypeError(f"every {name} record must be a mapping")
        forbidden_field = _find_forbidden_field(record)
        if forbidden_field is not None:
            raise ValueError(
                f"{name} must not contain hidden or eval-only field: "
                f"{forbidden_field}"
            )
        validated.append(record)
    return validated


def _unique_ids(values: Sequence[Any]) -> list[str]:
    unique = []
    for value in values:
        if isinstance(value, str) and value.strip() and value not in unique:
            unique.append(value)
    return unique


def _claim_ids(claims: Sequence[Mapping[str, Any]]) -> list[str]:
    return _unique_ids([claim.get("claim_id") for claim in claims])


def _evidence_ids(
    claims: Sequence[Mapping[str, Any]],
    evidence: Sequence[Mapping[str, Any]],
) -> list[str]:
    values = []
    for claim in claims:
        supporting_ids = claim.get("supporting_evidence_ids")
        if isinstance(supporting_ids, Sequence) and not isinstance(
            supporting_ids, (str, bytes)
        ):
            values.extend(supporting_ids)
    for record in evidence:
        values.append(record.get("evidence_id"))
    return _unique_ids(values)


def _is_data_quality_risk(
    claims: Sequence[Mapping[str, Any]],
    evidence: Sequence[Mapping[str, Any]],
) -> bool:
    if any(claim.get("claim_type") == "data_quality_risk" for claim in claims):
        return True
    return any(
        record.get("candidate_status") == "data_quality_blocked"
        or record.get("data_quality_status") == "suspicious"
        for record in evidence
    )


def _is_insufficient(
    claims: Sequence[Mapping[str, Any]],
    evidence: Sequence[Mapping[str, Any]],
) -> bool:
    if any(
        claim.get("claim_type") == "unsupported_pattern"
        or claim.get("allowed_in_report") is False
        for claim in claims
    ):
        return True
    return any(
        record.get("data_quality_status") == "insufficient_signal"
        or record.get("sample_size_status") == "low"
        for record in evidence
    )


def _build_actions(
    action_ids: Sequence[str],
    catalog: Mapping[str, Mapping[str, Any]],
    supporting_claim_ids: Sequence[str],
    supporting_evidence_ids: Sequence[str],
) -> list[dict[str, Any]]:
    actions = []
    for action_id in action_ids:
        action = catalog.get(action_id)
        if action is None:
            raise ValueError(f"required safe action is missing: {action_id}")
        actions.append(
            {
                "action_id": action_id,
                "action_type": action["action_type"],
                "risk": action["risk"],
                "requires_human_execution": action[
                    "requires_human_execution"
                ],
                "description": action["description"],
                "supporting_claim_ids": list(supporting_claim_ids),
                "supporting_evidence_ids": list(supporting_evidence_ids),
            }
        )
    return actions


def select_safe_actions(
    claims: Sequence[Mapping[str, Any]],
    evidence: Sequence[Mapping[str, Any]] = (),
    *,
    catalog_path: str | Path | None = None,
) -> list[dict[str, Any]]:
    """Return safe recommendations without executing or making policy decisions."""
    validated_claims = _validate_records(claims, name="claims")
    validated_evidence = _validate_records(evidence, name="evidence")
    catalog = load_action_catalog(catalog_path)

    if _is_data_quality_risk(validated_claims, validated_evidence):
        action_ids = DATA_QUALITY_ACTION_IDS
        supporting_records = [
            *[
                claim
                for claim in validated_claims
                if claim.get("claim_type") == "data_quality_risk"
            ],
            *[
                record
                for record in validated_evidence
                if record.get("candidate_status") == "data_quality_blocked"
                or record.get("data_quality_status") == "suspicious"
            ],
        ]
    elif _is_insufficient(validated_claims, validated_evidence):
        action_ids = INSUFFICIENT_ACTION_IDS
        supporting_records = [*validated_claims, *validated_evidence]
    else:
        return []

    return _build_actions(
        action_ids,
        catalog,
        _claim_ids(
            [
                record
                for record in supporting_records
                if "claim_id" in record
            ]
        ),
        _evidence_ids(
            [
                record
                for record in supporting_records
                if "claim_id" in record
            ],
            [
                record
                for record in supporting_records
                if "evidence_id" in record
            ],
        ),
    )
