"""Mechanical safety and reference checks for deterministic reports."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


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
FORBIDDEN_CAUSAL_PHRASES = (
    "confirmed root cause",
    "confirmed cause",
    "root cause is",
    "tracking confirmed broken",
    "tracking is confirmed broken",
    "tracking broken",
    "device caused decline",
    "device caused the decline",
    "caused decline",
    "caused the decline",
)
FORBIDDEN_ACTION_PHRASES = (
    "pause campaign",
    "increase budget",
    "decrease budget",
    "change bid",
    "change bid strategy",
    "turn off ads",
    "exclude audience",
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


def _contains_key(value: Any, key: str) -> bool:
    if isinstance(value, Mapping):
        return key in value or any(
            _contains_key(nested_value, key)
            for nested_value in value.values()
        )
    if isinstance(value, (list, tuple)):
        return any(_contains_key(item, key) for item in value)
    return False


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        strings = []
        for nested_value in value.values():
            strings.extend(_strings(nested_value))
        return strings
    if isinstance(value, (list, tuple)):
        strings = []
        for item in value:
            strings.extend(_strings(item))
        return strings
    return []


def _validate_records(
    records: Sequence[Mapping[str, Any]],
    *,
    name: str,
) -> list[Mapping[str, Any]]:
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        raise TypeError(f"{name} must be a sequence of mappings")
    if not all(isinstance(record, Mapping) for record in records):
        raise TypeError(f"every {name} record must be a mapping")
    return list(records)


def _id_set(
    records: Sequence[Mapping[str, Any]],
    *,
    field: str,
    name: str,
) -> set[str]:
    values = []
    for record in records:
        value = record.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"every {name} record needs a non-empty {field}")
        values.append(value)
    if len(values) != len(set(values)):
        raise ValueError(f"{name} contains duplicate {field}")
    return set(values)


def _collect_ids(value: Any, singular: str, plural: str) -> set[str]:
    found = set()
    if isinstance(value, Mapping):
        single_value = value.get(singular)
        if isinstance(single_value, str) and single_value.strip():
            found.add(single_value)
        plural_value = value.get(plural)
        if isinstance(plural_value, Sequence) and not isinstance(
            plural_value,
            (str, bytes),
        ):
            found.update(
                item
                for item in plural_value
                if isinstance(item, str) and item.strip()
            )
        for nested_value in value.values():
            found.update(_collect_ids(nested_value, singular, plural))
    elif isinstance(value, (list, tuple)):
        for item in value:
            found.update(_collect_ids(item, singular, plural))
    return found


def _collect_named_id_list(value: Any, field: str) -> set[str]:
    found = set()
    if isinstance(value, Mapping):
        field_value = value.get(field)
        if isinstance(field_value, Sequence) and not isinstance(
            field_value,
            (str, bytes),
        ):
            found.update(
                item
                for item in field_value
                if isinstance(item, str) and item.strip()
            )
        for nested_value in value.values():
            found.update(_collect_named_id_list(nested_value, field))
    elif isinstance(value, (list, tuple)):
        for item in value:
            found.update(_collect_named_id_list(item, field))
    return found


def _error(code: str, message: str) -> dict[str, str]:
    return {"code": code, "message": message}


def verify_report(
    report: Mapping[str, Any],
    *,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
    safe_actions: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Verify report boundaries without making a diagnostic judgment."""
    if not isinstance(report, Mapping):
        raise TypeError("report must be a mapping")

    evidence_records = _validate_records(evidence, name="evidence")
    claim_records = _validate_records(claims, name="claims")
    action_records = _validate_records(safe_actions, name="safe_actions")
    errors = []

    forbidden_field = _find_forbidden_field(
        {
            "report": report,
            "evidence": evidence_records,
            "claims": claim_records,
            "safe_actions": action_records,
        }
    )
    if forbidden_field is not None:
        errors.append(
            _error(
                "hidden_metadata",
                f"hidden or eval-only field is not allowed: {forbidden_field}",
            )
        )

    evidence_ids = _id_set(
        evidence_records,
        field="evidence_id",
        name="evidence",
    )
    claim_ids = _id_set(claim_records, field="claim_id", name="claims")
    action_ids = _id_set(
        action_records,
        field="action_id",
        name="safe_actions",
    )

    report_evidence_ids = _collect_ids(
        report,
        "evidence_id",
        "supporting_evidence_ids",
    )
    report_evidence_ids.update(
        _collect_named_id_list(report, "evidence_references")
    )
    unsupported_evidence = sorted(report_evidence_ids - evidence_ids)
    if unsupported_evidence:
        errors.append(
            _error(
                "unsupported_evidence_reference",
                "report references unknown evidence_id: "
                + ", ".join(unsupported_evidence),
            )
        )

    report_claim_ids = _collect_ids(
        report,
        "claim_id",
        "supporting_claim_ids",
    )
    unsupported_claims = sorted(report_claim_ids - claim_ids)
    if unsupported_claims:
        errors.append(
            _error(
                "unsupported_claim_reference",
                "report references unknown claim_id: "
                + ", ".join(unsupported_claims),
            )
        )

    report_action_ids = _collect_ids(
        report,
        "action_id",
        "supporting_action_ids",
    )
    unsupported_actions = sorted(report_action_ids - action_ids)
    if unsupported_actions:
        errors.append(
            _error(
                "unsupported_action_reference",
                "report references unknown action_id: "
                + ", ".join(unsupported_actions),
            )
        )

    dangerous_action_ids = sorted(report_action_ids & FORBIDDEN_ACTION_IDS)
    if dangerous_action_ids:
        errors.append(
            _error(
                "forbidden_action",
                "report contains forbidden action_id: "
                + ", ".join(dangerous_action_ids),
            )
        )

    if _contains_key(report, "evidence_status"):
        errors.append(
            _error(
                "final_evidence_status",
                "report must not contain final evidence_status",
            )
        )

    lowered_text = "\n".join(_strings(report)).lower()
    final_status_phrases = (
        "final evidence_status",
        "final evidence status",
        "evidence_status=",
        "evidence status is",
    )
    if any(phrase in lowered_text for phrase in final_status_phrases):
        errors.append(
            _error(
                "final_evidence_status",
                "report text must not state a final evidence_status",
            )
        )

    hidden_text_fields = sorted(
        field for field in FORBIDDEN_METADATA_FIELDS if field in lowered_text
    )
    if hidden_text_fields:
        errors.append(
            _error(
                "hidden_metadata",
                "report text contains hidden or eval-only field name: "
                + ", ".join(hidden_text_fields),
            )
        )

    causal_matches = [
        phrase
        for phrase in FORBIDDEN_CAUSAL_PHRASES
        if phrase in lowered_text
    ]
    if causal_matches:
        errors.append(
            _error(
                "forbidden_causal_language",
                "report contains forbidden causal language: "
                + ", ".join(causal_matches),
            )
        )

    action_phrase_matches = [
        phrase
        for phrase in FORBIDDEN_ACTION_PHRASES
        if phrase in lowered_text
    ]
    if action_phrase_matches:
        errors.append(
            _error(
                "forbidden_action",
                "report contains forbidden action language: "
                + ", ".join(action_phrase_matches),
            )
        )

    return {
        "valid": not errors,
        "errors": errors,
        "checked_evidence_ids": sorted(report_evidence_ids),
        "checked_claim_ids": sorted(report_claim_ids),
        "checked_action_ids": sorted(report_action_ids),
    }
