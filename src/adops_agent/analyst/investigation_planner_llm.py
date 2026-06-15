"""Controlled, provider-neutral LLM-assisted Investigation Planner wrapper."""

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
import json
from typing import Any

from adops_agent.analyst.analyst_verifier import (
    PLAN_OUTPUT_FIELDS,
    PLAN_STEP_FIELDS,
    verify_investigation_plan_output,
)
from adops_agent.analyst.investigation_planner_template import (
    build_investigation_plan,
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


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: Any) -> bool:
    return (
        not isinstance(value, (str, bytes))
        and isinstance(value, Sequence)
        and all(_non_empty_string(item) for item in value)
    )


def _validate_text_fields(output: Mapping[str, Any]) -> None:
    if set(output) != PLAN_OUTPUT_FIELDS:
        missing = PLAN_OUTPUT_FIELDS - set(output)
        extra = set(output) - PLAN_OUTPUT_FIELDS
        details = []
        if missing:
            details.append("missing fields: " + ", ".join(sorted(missing)))
        if extra:
            details.append("unexpected fields: " + ", ".join(sorted(extra)))
        raise ValueError("InvestigationPlanOutput " + "; ".join(details))

    steps = output.get("steps")
    if (
        isinstance(steps, (str, bytes))
        or not isinstance(steps, Sequence)
        or not steps
    ):
        raise ValueError("steps must be a non-empty list")
    for index, step in enumerate(steps):
        if not isinstance(step, Mapping):
            raise ValueError(f"steps[{index}] must be a mapping")
        if set(step) != PLAN_STEP_FIELDS:
            raise ValueError(f"steps[{index}] has invalid fields")
        for field in ("title", "why", "risk_notes"):
            if not _non_empty_string(step.get(field)):
                raise ValueError(
                    f"steps[{index}].{field} must be a non-empty string"
                )

    if not _string_list(output.get("risk_notes")):
        raise ValueError("risk_notes must be a list of non-empty strings")
    escalation = output.get("escalation")
    if escalation is not None and not _non_empty_string(escalation):
        raise ValueError("escalation must be a non-empty string or null")


def _validate_source_consistency(
    output: Mapping[str, Any],
    fallback: Mapping[str, Any],
) -> None:
    output_steps = output["steps"]
    fallback_steps = fallback["steps"]
    if len(output_steps) != len(fallback_steps):
        raise ValueError("step count and order must match the A0 fallback")

    for index, (output_step, fallback_step) in enumerate(
        zip(output_steps, fallback_steps, strict=True)
    ):
        for field in ("step", "evidence_ids", "action_id"):
            if output_step.get(field) != fallback_step.get(field):
                raise ValueError(
                    f"steps[{index}].{field} must exactly match the A0 fallback"
                )
    if output.get("escalation") != fallback.get("escalation"):
        raise ValueError("escalation must exactly match the A0 fallback")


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
            "Improve human-facing wording only. Preserve step order, step "
            "numbers, evidence IDs, action IDs, escalation, diagnosis, "
            "status, claims, and safe actions. Do not plan tools or execute "
            "actions. Return JSON."
        ),
        "output_contract": {
            "required_fields": sorted(PLAN_OUTPUT_FIELDS),
            "mutable_fields": [
                "steps[].title",
                "steps[].why",
                "steps[].risk_notes",
                "risk_notes",
            ],
            "immutable_fields": [
                "steps[].step",
                "steps[].evidence_ids",
                "steps[].action_id",
                "steps order",
                "escalation",
            ],
        },
        "runtime_context": deepcopy(dict(analyst_input)),
        "a0_fallback": deepcopy(dict(fallback)),
        "repair_errors": list(errors),
    }


def build_investigation_plan_llm(
    analyst_input: Mapping[str, Any],
    *,
    llm_client: LLMClient,
    max_retries: int = MAX_RETRIES,
) -> dict[str, Any]:
    """Accept verified wording improvements or return the A0 plan."""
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

    fallback = build_investigation_plan(analyst_input)
    verifier_errors: list[str] = []

    for attempt in range(max_retries + 1):
        try:
            output = _parse_response(
                llm_client(_prompt(analyst_input, fallback, verifier_errors))
            )
            _validate_text_fields(output)
            verification = verify_investigation_plan_output(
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
            "plan_output": output,
            "fallback_used": False,
            "retry_count": attempt,
            "verifier_errors": verifier_errors,
            "source": "llm",
        }

    return {
        "plan_output": fallback,
        "fallback_used": True,
        "retry_count": max_retries,
        "verifier_errors": verifier_errors,
        "source": "template_fallback",
    }
