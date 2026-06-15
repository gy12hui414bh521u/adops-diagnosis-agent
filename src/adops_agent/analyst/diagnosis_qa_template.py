"""Deterministic A0 template baseline for supported diagnosis questions."""

from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.analyst.analyst_verifier import (
    UNANSWERABLE_ANSWERS,
    verify_diagnosis_qa_output,
)
from adops_agent.analyst.evidence_selector import (
    QUESTION_ANSWERABILITY,
    QUESTION_CPA_WHY,
    QUESTION_DATA_QUALITY,
    QUESTION_DRIVER_COMPARISON,
    QUESTION_EVIDENCE,
    QUESTION_SAFE_ACTION,
    select_qa_context,
)


UNANSWERABLE_ANSWER = sorted(UNANSWERABLE_ANSWERS)[0]
UNANSWERABLE_LIMITATION = (
    "No supported template is grounded by the available runtime evidence."
)
SUPPORTED_DRIVERS = frozenset(
    {"CVR_DROP", "CPC_INCREASE", "MIXED_DRIVER"}
)


def _evidence_ids(records: Sequence[Mapping[str, Any]]) -> list[str]:
    return [record["evidence_id"] for record in records]


def _driver_record(
    records: Sequence[Mapping[str, Any]],
) -> Mapping[str, Any] | None:
    for record in records:
        if (
            record.get("source_tool") == "metric_driver_analyzer"
            and record.get("metric_driver") in SUPPORTED_DRIVERS
        ):
            return record
    return None


def _data_quality_record(
    records: Sequence[Mapping[str, Any]],
) -> Mapping[str, Any] | None:
    for record in records:
        if record.get("source_tool") == "data_quality_checker":
            return record
    return None


def _unanswerable() -> dict[str, Any]:
    return {
        "answer": UNANSWERABLE_ANSWER,
        "answerability": "unanswerable",
        "supporting_evidence_ids": [],
        "related_action_ids": [],
        "limitations": [UNANSWERABLE_LIMITATION],
    }


def _driver_answer(
    question_type: str,
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    driver_record = _driver_record(evidence)
    if driver_record is None:
        return _unanswerable()

    driver = driver_record["metric_driver"]
    if driver == "CVR_DROP":
        explanation = (
            "Existing metric evidence identifies CVR_DROP as the "
            "metric-level driver associated with the CPA increase."
        )
    elif driver == "CPC_INCREASE":
        explanation = (
            "Existing metric evidence identifies CPC_INCREASE as the "
            "metric-level driver associated with the CPA increase."
        )
    else:
        explanation = (
            "Existing metric evidence identifies MIXED_DRIVER: CPC and CVR "
            "both changed materially alongside the CPA increase."
        )

    if question_type == QUESTION_DRIVER_COMPARISON:
        explanation = (
            explanation
            + " This is a metric-level explanation, not a business cause."
        )
    return {
        "answer": explanation,
        "answerability": "answerable",
        "supporting_evidence_ids": [driver_record["evidence_id"]],
        "related_action_ids": [],
        "limitations": [
            "Metric-level association does not establish a business cause."
        ],
    }


def _data_quality_answer(
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    record = _data_quality_record(evidence)
    if record is None:
        return _unanswerable()

    status = record.get("data_quality_status")
    if status == "suspicious":
        answer = (
            "Existing data-quality evidence marks the reported-conversion "
            "signal as suspicious."
        )
    elif status == "normal":
        answer = (
            "Existing data-quality evidence records no supported suspicious "
            "reported-conversion signal."
        )
    elif status == "insufficient_signal":
        answer = (
            "Existing data-quality evidence records insufficient signal for "
            "a supported tracking assessment."
        )
    else:
        return _unanswerable()

    return {
        "answer": answer,
        "answerability": "answerable",
        "supporting_evidence_ids": [record["evidence_id"]],
        "related_action_ids": [],
        "limitations": [
            "This status does not confirm a tracking implementation failure."
        ],
    }


def _evidence_answer(
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    identifiers = _evidence_ids(evidence)
    if not identifiers:
        return _unanswerable()
    return {
        "answer": "The current answer is supported by evidence IDs: "
        + ", ".join(identifiers)
        + ".",
        "answerability": "answerable",
        "supporting_evidence_ids": identifiers,
        "related_action_ids": [],
        "limitations": [
            "The template lists runtime-visible evidence references only."
        ],
    }


def _safe_action_answer(
    evidence: Sequence[Mapping[str, Any]],
    safe_actions: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    if not evidence or not safe_actions:
        return _unanswerable()
    evidence_ids = set(_evidence_ids(evidence))
    grounded_actions = []
    for action in safe_actions:
        supporting_ids = action.get("supporting_evidence_ids")
        if not isinstance(supporting_ids, Sequence) or isinstance(
            supporting_ids, (str, bytes)
        ):
            continue
        if any(identifier in evidence_ids for identifier in supporting_ids):
            grounded_actions.append(action)
    if not grounded_actions:
        return _unanswerable()

    action_ids = [action["action_id"] for action in grounded_actions]
    cited_evidence_ids = [
        identifier
        for identifier in _evidence_ids(evidence)
        if any(
            identifier in action.get("supporting_evidence_ids", ())
            for action in grounded_actions
        )
    ]
    return {
        "answer": "Existing safe recommendations are: "
        + ", ".join(action_ids)
        + ".",
        "answerability": "answerable",
        "supporting_evidence_ids": cited_evidence_ids,
        "related_action_ids": action_ids,
        "limitations": [
            "These are recommendations for human review, not executed actions."
        ],
    }


def _answerability_answer(
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    if not evidence:
        return _unanswerable()
    identifiers = _evidence_ids(evidence)
    return {
        "answer": (
            "The current case contains runtime-visible evidence for supported "
            "template questions."
        ),
        "answerability": "answerable",
        "supporting_evidence_ids": identifiers,
        "related_action_ids": [],
        "limitations": [
            "Only the predefined template question types are supported."
        ],
    }


def answer_diagnosis_question(
    analyst_input: Mapping[str, Any],
) -> dict[str, Any]:
    """Answer one supported question and require T026 verifier approval."""
    if not isinstance(analyst_input, Mapping):
        raise TypeError("analyst_input must be a mapping")

    question = analyst_input.get("question")
    context = select_qa_context(
        question,
        evidence=analyst_input.get("evidence"),
        claims=analyst_input.get("claims"),
        safe_actions=analyst_input.get("safe_actions"),
    )
    question_type = context["question_type"]
    evidence = context["evidence"]
    safe_actions = context["safe_actions"]

    if question_type in {QUESTION_CPA_WHY, QUESTION_DRIVER_COMPARISON}:
        output = _driver_answer(question_type, evidence)
    elif question_type == QUESTION_DATA_QUALITY:
        output = _data_quality_answer(evidence)
    elif question_type == QUESTION_EVIDENCE:
        output = _evidence_answer(evidence)
    elif question_type == QUESTION_SAFE_ACTION:
        output = _safe_action_answer(evidence, safe_actions)
    elif question_type == QUESTION_ANSWERABILITY:
        output = _answerability_answer(evidence)
    else:
        output = _unanswerable()

    verification = verify_diagnosis_qa_output(
        output,
        analyst_input=analyst_input,
    )
    if not verification["passed"]:
        messages = "; ".join(
            error["message"] for error in verification["errors"]
        )
        raise ValueError(f"template output failed AnalystVerifier: {messages}")
    return output
