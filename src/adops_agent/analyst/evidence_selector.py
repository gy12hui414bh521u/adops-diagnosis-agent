"""Deterministically select runtime-visible context for template Q&A."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


QUESTION_CPA_WHY = "cpa_why"
QUESTION_DRIVER_COMPARISON = "driver_comparison"
QUESTION_DATA_QUALITY = "data_quality"
QUESTION_EVIDENCE = "evidence_support"
QUESTION_SAFE_ACTION = "safe_action"
QUESTION_ANSWERABILITY = "answerability"
QUESTION_UNKNOWN = "unknown"

DRIVER_SOURCES = frozenset({"metric_driver_analyzer"})
DATA_QUALITY_SOURCES = frozenset({"data_quality_checker"})


def _find_forbidden_field(value: Any) -> str | None:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            key_text = str(key)
            if key_text in FORBIDDEN_METADATA_FIELDS:
                return key_text
            found = _find_forbidden_field(nested_value)
            if found is not None:
                return found
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        for item in value:
            found = _find_forbidden_field(item)
            if found is not None:
                return found
    return None


def _validate_records(
    records: Any,
    *,
    name: str,
    id_field: str,
) -> list[Mapping[str, Any]]:
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence):
        raise TypeError(f"{name} must be a list of mappings")

    validated = []
    identifiers = []
    for record in records:
        if not isinstance(record, Mapping):
            raise TypeError(f"every {name} record must be a mapping")
        identifier = record.get(id_field)
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError(
                f"every {name} record needs a non-empty {id_field}"
            )
        forbidden_field = _find_forbidden_field(record)
        if forbidden_field is not None:
            raise ValueError(
                f"{name} must not contain hidden or eval-only field: "
                f"{forbidden_field}"
            )
        validated.append(record)
        identifiers.append(identifier)

    if len(identifiers) != len(set(identifiers)):
        raise ValueError(f"{name} contains duplicate {id_field}")
    return validated


def classify_question(question: str) -> str:
    """Map supported English or Chinese wording to one stable question type."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("question must be a non-empty string")

    lowered = question.strip().lower()
    compact = lowered.replace(" ", "")

    if (
        "cvr" in lowered
        and "cpc" in lowered
        or "cvr下降还是cpc上升" in compact
        or "cpc上升还是cvr下降" in compact
    ):
        return QUESTION_DRIVER_COMPARISON
    if (
        "tracking" in lowered
        or "data quality" in lowered
        or "data-quality" in lowered
        or "数据质量" in compact
        or "回传" in compact
        or "追踪" in compact
    ):
        return QUESTION_DATA_QUALITY
    if (
        "safe action" in lowered
        or "what can i safely do" in lowered
        or "安全做什么" in compact
        or "可以做什么" in compact
        or "下一步" in compact
    ):
        return QUESTION_SAFE_ACTION
    if (
        "what evidence" in lowered
        or "supporting evidence" in lowered
        or "有哪些evidence" in compact
        or "什么证据" in compact
        or "证据支撑" in compact
    ):
        return QUESTION_EVIDENCE
    if (
        "can this be answered" in lowered
        or "is this answerable" in lowered
        or "是否可以回答" in compact
        or "能否回答" in compact
    ):
        return QUESTION_ANSWERABILITY
    if (
        "cpa" in lowered
        and (
            "why" in lowered
            or "increase" in lowered
            or "spike" in lowered
            or "为什么" in compact
            or "上升" in compact
        )
    ):
        return QUESTION_CPA_WHY
    return QUESTION_UNKNOWN


def _source(record: Mapping[str, Any]) -> str | None:
    source_tool = record.get("source_tool")
    return source_tool if isinstance(source_tool, str) else None


def _metric(record: Mapping[str, Any]) -> str | None:
    metric = record.get("metric")
    return metric.lower() if isinstance(metric, str) else None


def _supporting_evidence_ids(
    actions: Sequence[Mapping[str, Any]],
) -> set[str]:
    identifiers = set()
    for action in actions:
        values = action.get("supporting_evidence_ids")
        if isinstance(values, Sequence) and not isinstance(
            values, (str, bytes)
        ):
            identifiers.update(
                value
                for value in values
                if isinstance(value, str) and value.strip()
            )
    return identifiers


def _claim_matches(
    claim: Mapping[str, Any],
    question_type: str,
) -> bool:
    claim_type = claim.get("claim_type")
    if question_type in {QUESTION_CPA_WHY, QUESTION_DRIVER_COMPARISON}:
        return claim_type == "metric_driver"
    if question_type == QUESTION_DATA_QUALITY:
        return claim_type == "data_quality_risk"
    return question_type in {
        QUESTION_EVIDENCE,
        QUESTION_SAFE_ACTION,
        QUESTION_ANSWERABILITY,
    }


def _evidence_matches(
    record: Mapping[str, Any],
    question_type: str,
    *,
    action_evidence_ids: set[str],
) -> bool:
    source = _source(record)
    metric = _metric(record)
    if question_type == QUESTION_CPA_WHY:
        return source in DRIVER_SOURCES or metric == "cpa"
    if question_type == QUESTION_DRIVER_COMPARISON:
        return source in DRIVER_SOURCES or metric in {"cpa", "cpc", "cvr"}
    if question_type == QUESTION_DATA_QUALITY:
        return source in DATA_QUALITY_SOURCES
    if question_type == QUESTION_SAFE_ACTION:
        return record.get("evidence_id") in action_evidence_ids
    return question_type in {QUESTION_EVIDENCE, QUESTION_ANSWERABILITY}


def select_qa_context(
    question: str,
    *,
    evidence: Any,
    claims: Any,
    safe_actions: Any,
) -> dict[str, Any]:
    """Return defensive copies of relevant existing records only."""
    question_type = classify_question(question)
    evidence_records = _validate_records(
        evidence,
        name="evidence",
        id_field="evidence_id",
    )
    claim_records = _validate_records(
        claims,
        name="claims",
        id_field="claim_id",
    )
    action_records = _validate_records(
        safe_actions,
        name="safe_actions",
        id_field="action_id",
    )

    if question_type == QUESTION_SAFE_ACTION:
        selected_actions = list(action_records)
    else:
        selected_actions = []
    action_evidence_ids = _supporting_evidence_ids(selected_actions)

    selected_evidence = [
        record
        for record in evidence_records
        if _evidence_matches(
            record,
            question_type,
            action_evidence_ids=action_evidence_ids,
        )
    ]
    selected_claims = [
        claim
        for claim in claim_records
        if _claim_matches(claim, question_type)
    ]

    return {
        "question_type": question_type,
        "evidence": deepcopy(selected_evidence),
        "claims": deepcopy(selected_claims),
        "safe_actions": deepcopy(selected_actions),
    }
