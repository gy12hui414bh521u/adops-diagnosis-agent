"""Controlled, provider-neutral LLM report rendering with safe fallback."""

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
import json
from typing import Any

from adops_agent.agent.prompts import build_report_prompt
from adops_agent.agent.report_verifier import verify_report
from adops_agent.agent.report_writer import write_report
from adops_agent.agent.schemas import (
    ReportSchemaError,
    validate_llm_report_schema,
    validate_report_source_consistency,
)
from adops_agent.control.state import runtime_copy


LLMClient = Callable[[dict[str, Any]], Any]
MAX_RETRIES = 1


def _records(
    values: Sequence[Mapping[str, Any]],
    *,
    name: str,
) -> list[dict[str, Any]]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError(f"{name} must be a sequence of mappings")
    copied = runtime_copy(values, name=name)
    if not all(isinstance(value, dict) for value in copied):
        raise TypeError(f"every {name} record must be a mapping")
    return list(copied)


def _parse_response(response: Any) -> dict[str, Any]:
    if isinstance(response, Mapping):
        return deepcopy(dict(response))
    if isinstance(response, str):
        try:
            parsed = json.loads(response)
        except json.JSONDecodeError as exc:
            raise ReportSchemaError("LLM response is not valid JSON") from exc
        if not isinstance(parsed, dict):
            raise ReportSchemaError("LLM JSON response must be an object")
        return parsed
    raise ReportSchemaError("LLM response must be a mapping or JSON string")


def _verifier_error_codes(result: Mapping[str, Any]) -> list[str]:
    return [
        str(error.get("code", "unknown_verifier_error"))
        for error in result.get("errors", [])
        if isinstance(error, Mapping)
    ]


def write_controlled_llm_report(
    *,
    llm_client: LLMClient,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
    safe_actions: Sequence[Mapping[str, Any]],
    runbook_trace: Sequence[Mapping[str, Any]] = (),
    evidence_status: str | None = None,
    evidence_status_candidate: str | None = None,
    max_retries: int = MAX_RETRIES,
) -> dict[str, Any]:
    """Render through an injected client, then verify or safely fallback."""
    if not callable(llm_client):
        raise TypeError("llm_client must be callable")
    if not isinstance(max_retries, int) or not 0 <= max_retries <= 2:
        raise ValueError("max_retries must be an integer between 0 and 2")

    evidence_records = _records(evidence, name="evidence")
    claim_records = _records(claims, name="claims")
    action_records = _records(safe_actions, name="safe_actions")
    trace_records = _records(runbook_trace, name="runbook_trace")
    final_status = runtime_copy(evidence_status, name="evidence_status")
    candidate = runtime_copy(
        evidence_status_candidate,
        name="evidence_status_candidate",
    )

    fallback_report = write_report(
        evidence=evidence_records,
        claims=claim_records,
        safe_actions=action_records,
        runbook_trace=trace_records,
        evidence_status_candidate=candidate,
    )
    verifier_errors: list[str] = []

    for attempt in range(max_retries + 1):
        prompt = build_report_prompt(
            evidence=evidence_records,
            claims=claim_records,
            safe_actions=action_records,
            runbook_trace=trace_records,
            evidence_status=final_status,
            evidence_status_candidate=candidate,
            deterministic_report=fallback_report,
            repair_errors=verifier_errors,
        )
        try:
            report = validate_llm_report_schema(
                _parse_response(llm_client(prompt))
            )
            verification = verify_report(
                report,
                evidence=evidence_records,
                claims=claim_records,
                safe_actions=action_records,
            )
            if not verification["valid"]:
                errors = _verifier_error_codes(verification)
                verifier_errors.extend(errors)
                continue
            validate_report_source_consistency(
                report,
                deterministic_report=fallback_report,
            )
        except (ReportSchemaError, TypeError, ValueError) as exc:
            verifier_errors.append(f"schema_validation:{exc}")
            continue

        return {
            "report": report,
            "fallback_used": False,
            "retry_count": attempt,
            "verifier_errors": verifier_errors,
        }

    return {
        "report": fallback_report,
        "fallback_used": True,
        "retry_count": max_retries,
        "verifier_errors": verifier_errors,
    }
