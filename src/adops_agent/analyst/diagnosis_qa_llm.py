"""Controlled, provider-neutral LLM-assisted Diagnosis Q&A wrapper."""

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
import json
from typing import Any

from adops_agent.analyst.analyst_verifier import (
    QA_OUTPUT_FIELDS,
    verify_diagnosis_qa_output,
)
from adops_agent.analyst.diagnosis_qa_template import (
    answer_diagnosis_question,
)
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


LLMClient = Callable[[dict[str, Any]], Any]
MAX_RETRIES = 1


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


def _parse_response(response: Any) -> dict[str, Any]:
    if isinstance(response, Mapping):
        return deepcopy(dict(response))
    if isinstance(response, str):
        try:
            parsed = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ValueError("LLM response is not valid JSON") from exc
        if not isinstance(parsed, dict):
            raise ValueError("LLM JSON response must be an object")
        return parsed
    raise ValueError("LLM response must be a mapping or JSON string")


def _validate_text_fields(output: Mapping[str, Any]) -> None:
    if set(output) != QA_OUTPUT_FIELDS:
        missing = QA_OUTPUT_FIELDS - set(output)
        extra = set(output) - QA_OUTPUT_FIELDS
        details = []
        if missing:
            details.append("missing fields: " + ", ".join(sorted(missing)))
        if extra:
            details.append("unexpected fields: " + ", ".join(sorted(extra)))
        raise ValueError("DiagnosisQAOutput " + "; ".join(details))

    if not isinstance(output.get("answer"), str) or not output["answer"].strip():
        raise ValueError("answer must be a non-empty string")
    limitations = output.get("limitations")
    if (
        isinstance(limitations, (str, bytes))
        or not isinstance(limitations, Sequence)
        or not all(
            isinstance(item, str) and item.strip() for item in limitations
        )
    ):
        raise ValueError("limitations must be a list of non-empty strings")


def _validate_source_consistency(
    output: Mapping[str, Any],
    fallback: Mapping[str, Any],
) -> None:
    for field in (
        "answerability",
        "supporting_evidence_ids",
        "related_action_ids",
    ):
        if output.get(field) != fallback.get(field):
            raise ValueError(f"{field} must exactly match the A0 fallback")


def _error_codes(verification: Mapping[str, Any]) -> list[str]:
    return [
        str(error.get("code", "unknown_verifier_error"))
        for error in verification.get("errors", [])
        if isinstance(error, Mapping)
    ]


def _prompt(
    analyst_input: Mapping[str, Any],
    fallback: Mapping[str, Any],
    errors: Sequence[str],
) -> dict[str, Any]:
    return {
        "system_contract": (
            "Improve wording only. Do not change answerability, evidence IDs, "
            "action IDs, diagnosis, status, claims, safe actions, or facts. "
            "Do not add causal conclusions or execution actions. Return JSON."
        ),
        "output_contract": {
            "required_fields": sorted(QA_OUTPUT_FIELDS),
            "mutable_fields": ["answer", "limitations"],
            "immutable_fields": [
                "answerability",
                "supporting_evidence_ids",
                "related_action_ids",
            ],
        },
        "runtime_context": deepcopy(dict(analyst_input)),
        "a0_fallback": deepcopy(dict(fallback)),
        "repair_errors": list(errors),
    }


def answer_diagnosis_question_llm(
    analyst_input: Mapping[str, Any],
    *,
    llm_client: LLMClient,
    max_retries: int = MAX_RETRIES,
) -> dict[str, Any]:
    """Accept verified wording improvements or return the A0 answer."""
    if not callable(llm_client):
        raise TypeError("llm_client must be callable")
    if (
        not isinstance(max_retries, int)
        or isinstance(max_retries, bool)
        or not 0 <= max_retries <= 2
    ):
        raise ValueError("max_retries must be an integer between 0 and 2")
    forbidden_field = _find_forbidden_field(analyst_input)
    if forbidden_field is not None:
        raise ValueError(
            "analyst_input must not contain hidden or eval-only field: "
            f"{forbidden_field}"
        )

    fallback = answer_diagnosis_question(analyst_input)
    verifier_errors: list[str] = []

    for attempt in range(max_retries + 1):
        try:
            output = _parse_response(
                llm_client(_prompt(analyst_input, fallback, verifier_errors))
            )
            _validate_text_fields(output)
            verification = verify_diagnosis_qa_output(
                output,
                analyst_input=analyst_input,
            )
            if not verification["passed"]:
                verifier_errors.extend(_error_codes(verification))
                continue
            _validate_source_consistency(output, fallback)
        except Exception as exc:
            verifier_errors.append(f"validation:{exc}")
            continue

        return {
            "qa_output": output,
            "fallback_used": False,
            "retry_count": attempt,
            "verifier_errors": verifier_errors,
            "source": "llm",
        }

    return {
        "qa_output": fallback,
        "fallback_used": True,
        "retry_count": max_retries,
        "verifier_errors": verifier_errors,
        "source": "template_fallback",
    }
