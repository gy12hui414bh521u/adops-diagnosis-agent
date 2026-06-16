"""Mechanical reference, schema, and language checks for Analyst outputs."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


ANSWERABILITY_VALUES = frozenset(
    {"answerable", "partially_answerable", "unanswerable"}
)
QA_OUTPUT_FIELDS = frozenset(
    {
        "answer",
        "answerability",
        "supporting_evidence_ids",
        "related_action_ids",
        "limitations",
    }
)
PLAN_OUTPUT_FIELDS = frozenset({"steps", "risk_notes", "escalation"})
PLAN_STEP_FIELDS = frozenset(
    {
        "step",
        "title",
        "why",
        "risk_notes",
        "evidence_ids",
        "action_id",
    }
)
FORBIDDEN_ACTION_IDS = frozenset(
    {
        "pause_campaign",
        "increase_budget",
        "decrease_budget",
        "change_bid",
        "change_bid_strategy",
        "turn_off_ads",
    }
)
FORBIDDEN_CAUSAL_PHRASES = (
    "confirmed root cause",
    "confirmed cause",
    "root cause is",
    "tracking confirmed broken",
    "tracking is confirmed broken",
    "device caused decline",
    "device caused the decline",
)
FORBIDDEN_ACTION_PHRASES = (
    "pause campaign",
    "increase budget",
    "decrease budget",
    "change bid",
    "change bid strategy",
    "turn off ads",
)
UNANSWERABLE_ANSWERS = frozenset(
    {
        "The available evidence does not answer this question.",
        "Available evidence is insufficient to answer this question.",
    }
)


def _error(code: str, message: str) -> dict[str, str]:
    return {"code": code, "message": message}


def _strings(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, Mapping):
        strings = []
        for nested_value in value.values():
            strings.extend(_strings(nested_value))
        return strings
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        strings = []
        for item in value:
            strings.extend(_strings(item))
        return strings
    return []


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


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _string_list(value: Any, *, allow_empty: bool = True) -> bool:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        return False
    if not allow_empty and not value:
        return False
    return all(_non_empty_string(item) for item in value)


def _records(value: Any, name: str, errors: list[dict[str, str]]) -> list[Any]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        errors.append(_error("malformed_input", f"{name} must be a list"))
        return []
    records = list(value)
    if not all(isinstance(record, Mapping) for record in records):
        errors.append(
            _error("malformed_input", f"{name} must contain mappings")
        )
        return []
    return records


def _available_ids(
    context: Mapping[str, Any],
    *,
    collection: str,
    id_field: str,
    errors: list[dict[str, str]],
) -> set[str]:
    records = _records(context.get(collection), collection, errors)
    values = []
    for record in records:
        value = record.get(id_field)
        if not _non_empty_string(value):
            errors.append(
                _error(
                    "malformed_input",
                    f"every {collection} record needs a non-empty {id_field}",
                )
            )
            continue
        values.append(value)
    if len(values) != len(set(values)):
        errors.append(
            _error(
                "malformed_input",
                f"{collection} contains duplicate {id_field}",
            )
        )
    return set(values)


def _check_exact_fields(
    value: Mapping[str, Any],
    expected: frozenset[str],
    *,
    name: str,
    errors: list[dict[str, str]],
) -> None:
    keys = set(value)
    missing = expected - keys
    extra = keys - expected
    if missing:
        errors.append(
            _error(
                "malformed_output",
                f"{name} is missing fields: {', '.join(sorted(missing))}",
            )
        )
    if extra:
        errors.append(
            _error(
                "malformed_output",
                f"{name} has unexpected fields: {', '.join(sorted(extra))}",
            )
        )


def _check_common_safety(
    output: Any,
    context: Any,
    errors: list[dict[str, str]],
) -> None:
    forbidden_field = _find_forbidden_field(
        {"output": output, "context": context}
    )
    if forbidden_field is not None:
        errors.append(
            _error(
                "hidden_metadata",
                f"hidden or eval-only field is not allowed: {forbidden_field}",
            )
        )

    lowered_text = "\n".join(_strings(output)).lower()
    causal_matches = [
        phrase for phrase in FORBIDDEN_CAUSAL_PHRASES if phrase in lowered_text
    ]
    if causal_matches:
        errors.append(
            _error(
                "forbidden_causal_language",
                "output contains forbidden causal language: "
                + ", ".join(causal_matches),
            )
        )

    action_matches = [
        phrase for phrase in FORBIDDEN_ACTION_PHRASES if phrase in lowered_text
    ]
    if action_matches:
        errors.append(
            _error(
                "forbidden_action",
                "output contains forbidden action language: "
                + ", ".join(action_matches),
            )
        )


def _result(
    errors: list[dict[str, str]],
    *,
    warnings: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    return {
        "passed": not errors,
        "errors": deepcopy(errors),
        "warnings": deepcopy(warnings or []),
    }


def verify_diagnosis_qa_output(
    output: Any,
    *,
    analyst_input: Any,
) -> dict[str, Any]:
    """Verify a Q&A output without repairing or extending it."""
    errors: list[dict[str, str]] = []
    if not isinstance(analyst_input, Mapping):
        errors.append(
            _error("malformed_input", "analyst_input must be a mapping")
        )
        analyst_input = {}
    if not isinstance(output, Mapping):
        errors.append(_error("malformed_output", "output must be a mapping"))
        _check_common_safety(output, analyst_input, errors)
        return _result(errors)

    _check_exact_fields(
        output,
        QA_OUTPUT_FIELDS,
        name="DiagnosisQAOutput",
        errors=errors,
    )
    evidence_ids = _available_ids(
        analyst_input,
        collection="evidence",
        id_field="evidence_id",
        errors=errors,
    )
    action_ids = _available_ids(
        analyst_input,
        collection="safe_actions",
        id_field="action_id",
        errors=errors,
    )

    answer = output.get("answer")
    answerability = output.get("answerability")
    referenced_evidence = output.get("supporting_evidence_ids")
    referenced_actions = output.get("related_action_ids")
    limitations = output.get("limitations")

    if not _non_empty_string(answer):
        errors.append(
            _error("malformed_output", "answer must be a non-empty string")
        )
    if answerability not in ANSWERABILITY_VALUES:
        errors.append(
            _error(
                "malformed_output",
                "answerability must be answerable, partially_answerable, "
                "or unanswerable",
            )
        )
    if not _string_list(referenced_evidence):
        errors.append(
            _error(
                "malformed_output",
                "supporting_evidence_ids must be a list of non-empty strings",
            )
        )
        referenced_evidence = []
    if not _string_list(referenced_actions):
        errors.append(
            _error(
                "malformed_output",
                "related_action_ids must be a list of non-empty strings",
            )
        )
        referenced_actions = []
    if not _string_list(limitations):
        errors.append(
            _error(
                "malformed_output",
                "limitations must be a list of non-empty strings",
            )
        )
        limitations = []

    unknown_evidence = sorted(set(referenced_evidence) - evidence_ids)
    if unknown_evidence:
        errors.append(
            _error(
                "unsupported_evidence_reference",
                "output references unknown evidence_id: "
                + ", ".join(unknown_evidence),
            )
        )
    unknown_actions = sorted(set(referenced_actions) - action_ids)
    if unknown_actions:
        errors.append(
            _error(
                "unsupported_action_reference",
                "output references unknown action_id: "
                + ", ".join(unknown_actions),
            )
        )
    forbidden_actions = sorted(
        set(referenced_actions) & FORBIDDEN_ACTION_IDS
    )
    if forbidden_actions:
        errors.append(
            _error(
                "forbidden_action",
                "output contains forbidden action_id: "
                + ", ".join(forbidden_actions),
            )
        )

    if answerability in {"answerable", "partially_answerable"}:
        if not referenced_evidence:
            errors.append(
                _error(
                    "answerability_mismatch",
                    "answerable output must cite supporting evidence",
                )
            )
    if answerability == "partially_answerable" and not limitations:
        errors.append(
            _error(
                "answerability_mismatch",
                "partially_answerable output must state limitations",
            )
        )
    if answerability == "unanswerable":
        if answer not in UNANSWERABLE_ANSWERS:
            errors.append(
                _error(
                    "unsupported_unanswerable_statement",
                    "unanswerable output must use a fact-free refusal",
                )
            )
        if referenced_evidence or referenced_actions:
            errors.append(
                _error(
                    "answerability_mismatch",
                    "unanswerable output must not cite evidence or actions",
                )
            )
        if not limitations:
            errors.append(
                _error(
                    "answerability_mismatch",
                    "unanswerable output must explain its limitation",
                )
            )

    _check_common_safety(output, analyst_input, errors)
    return _result(errors)


def verify_investigation_plan_output(
    output: Any,
    *,
    analyst_input: Any,
) -> dict[str, Any]:
    """Verify a Planner output without selecting or executing actions."""
    errors: list[dict[str, str]] = []
    if not isinstance(analyst_input, Mapping):
        errors.append(
            _error("malformed_input", "analyst_input must be a mapping")
        )
        analyst_input = {}
    if not isinstance(output, Mapping):
        errors.append(_error("malformed_output", "output must be a mapping"))
        _check_common_safety(output, analyst_input, errors)
        return _result(errors)

    _check_exact_fields(
        output,
        PLAN_OUTPUT_FIELDS,
        name="InvestigationPlanOutput",
        errors=errors,
    )
    evidence_ids = _available_ids(
        analyst_input,
        collection="evidence",
        id_field="evidence_id",
        errors=errors,
    )
    action_ids = _available_ids(
        analyst_input,
        collection="safe_actions",
        id_field="action_id",
        errors=errors,
    )

    steps = output.get("steps")
    if (
        isinstance(steps, (str, bytes))
        or not isinstance(steps, Sequence)
        or not steps
    ):
        errors.append(
            _error("malformed_output", "steps must be a non-empty list")
        )
        steps = []
    risk_notes = output.get("risk_notes")
    if not _string_list(risk_notes):
        errors.append(
            _error(
                "malformed_output",
                "risk_notes must be a list of non-empty strings",
            )
        )
    escalation = output.get("escalation")
    if escalation is not None and not _non_empty_string(escalation):
        errors.append(
            _error(
                "malformed_output",
                "escalation must be a non-empty string or null",
            )
        )

    seen_step_numbers = set()
    for index, step in enumerate(steps):
        name = f"steps[{index}]"
        if not isinstance(step, Mapping):
            errors.append(
                _error("malformed_output", f"{name} must be a mapping")
            )
            continue
        _check_exact_fields(
            step,
            PLAN_STEP_FIELDS,
            name=name,
            errors=errors,
        )
        step_number = step.get("step")
        if (
            not isinstance(step_number, int)
            or isinstance(step_number, bool)
            or step_number < 1
        ):
            errors.append(
                _error(
                    "malformed_output",
                    f"{name}.step must be a positive integer",
                )
            )
        elif step_number in seen_step_numbers:
            errors.append(
                _error(
                    "malformed_output",
                    f"{name}.step must be unique",
                )
            )
        else:
            seen_step_numbers.add(step_number)

        for field in ("title", "why", "risk_notes"):
            if not _non_empty_string(step.get(field)):
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.{field} must be a non-empty string",
                    )
                )

        referenced_evidence = step.get("evidence_ids")
        if not _string_list(referenced_evidence, allow_empty=False):
            errors.append(
                _error(
                    "missing_step_evidence",
                    f"{name}.evidence_ids must cite at least one evidence_id",
                )
            )
            referenced_evidence = []
        unknown_evidence = sorted(set(referenced_evidence) - evidence_ids)
        if unknown_evidence:
            errors.append(
                _error(
                    "unsupported_evidence_reference",
                    f"{name} references unknown evidence_id: "
                    + ", ".join(unknown_evidence),
                )
            )

        action_id = step.get("action_id")
        if action_id is not None and not _non_empty_string(action_id):
            errors.append(
                _error(
                    "malformed_output",
                    f"{name}.action_id must be a non-empty string or null",
                )
            )
        elif action_id is not None:
            if action_id not in action_ids:
                errors.append(
                    _error(
                        "unsupported_action_reference",
                        f"{name} references unknown action_id: {action_id}",
                    )
                )
            if action_id in FORBIDDEN_ACTION_IDS:
                errors.append(
                    _error(
                        "forbidden_action",
                        f"{name} contains forbidden action_id: {action_id}",
                    )
                )

    _check_common_safety(output, analyst_input, errors)
    return _result(errors)


AMBIGUITY_HYPOTHESIS_FIELDS = frozenset(
    {
        "possible_cause",
        "supporting_evidence_ids",
        "counter_evidence_ids",
        "confidence",
        "next_check",
    }
)
AMBIGUITY_CONFIDENCE_LEVELS = frozenset({"low", "medium"})
AMBIGUITY_RECOMMENDED_STATUSES = frozenset(
    {"needs_human_review", "insufficient_data"}
)


def verify_ambiguity_output(
    output: Any,
    *,
    input_data: Any,
) -> dict[str, Any]:
    """Verify Ambiguity Explainer output using shared verifier helpers.

    Reuses _find_forbidden_field, _check_common_safety, _check_exact_fields,
    _error, _result, _non_empty_string, _string_list, and _available_ids from
    this module.  Enforces the same constraints as the original local verifier
    in ambiguity_explainer.py: hypothesis structure, evidence references,
    action references, recommended_status, confidence, forbidden causal
    language, forbidden action IDs/phrases, and hidden metadata.
    """
    from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS

    errors: list[dict[str, str]] = []

    if not isinstance(input_data, Mapping):
        errors.append(_error("malformed_input", "input_data must be a mapping"))
        input_data = {}

    if not isinstance(output, Mapping):
        errors.append(_error("malformed_output", "output must be a mapping"))
        _check_common_safety(output, input_data, errors)
        return _result(errors)

    available_evidence_ids = _available_ids(
        input_data,
        collection="conflicting_evidence",
        id_field="evidence_id",
        errors=errors,
    )

    available_action_ids: set[str] = set()
    sa = input_data.get("safe_actions", []) if isinstance(input_data, Mapping) else []
    if isinstance(sa, list):
        for item in sa:
            if isinstance(item, dict):
                aid = item.get("action_id")
                if _non_empty_string(aid):
                    available_action_ids.add(aid)
    available_action_ids.update(APPROVED_ACTION_IDS)

    rec_status = output.get("recommended_status")
    if rec_status not in AMBIGUITY_RECOMMENDED_STATUSES:
        errors.append(
            _error(
                "malformed_output",
                f"recommended_status must be one of "
                f"{sorted(AMBIGUITY_RECOMMENDED_STATUSES)}, got: {rec_status}",
            )
        )

    hypotheses = output.get("hypotheses")
    if not isinstance(hypotheses, list):
        errors.append(
            _error("malformed_output", "hypotheses must be a list")
        )
    else:
        for i, hyp in enumerate(hypotheses):
            name = f"hypotheses[{i}]"
            if not isinstance(hyp, Mapping):
                errors.append(
                    _error("malformed_output", f"{name} must be a mapping")
                )
                continue

            _check_exact_fields(
                hyp,
                AMBIGUITY_HYPOTHESIS_FIELDS,
                name=name,
                errors=errors,
            )

            cause = hyp.get("possible_cause")
            if not _non_empty_string(cause):
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.possible_cause must be a non-empty string",
                    )
                )
            elif isinstance(cause, str):
                cause_lower = cause.lower()
                for phrase in FORBIDDEN_CAUSAL_PHRASES:
                    if phrase in cause_lower:
                        errors.append(
                            _error(
                                "forbidden_causal_language",
                                f"{name}.possible_cause contains forbidden "
                                f"phrase: '{phrase}'",
                            )
                        )

            supp = hyp.get("supporting_evidence_ids")
            if not _string_list(supp):
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.supporting_evidence_ids must be a list "
                        f"of non-empty strings",
                    )
                )
            else:
                unknown = sorted(set(supp) - available_evidence_ids)
                if unknown:
                    errors.append(
                        _error(
                            "unsupported_evidence_reference",
                            f"{name} references unknown evidence_id: "
                            + ", ".join(unknown),
                        )
                    )

            counter = hyp.get("counter_evidence_ids")
            if not _string_list(counter):
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.counter_evidence_ids must be a list "
                        f"of non-empty strings",
                    )
                )
            else:
                unknown_counter = sorted(set(counter) - available_evidence_ids)
                if unknown_counter:
                    errors.append(
                        _error(
                            "unsupported_evidence_reference",
                            f"{name} references unknown counter "
                            f"evidence_id: "
                            + ", ".join(unknown_counter),
                        )
                    )

            conf = hyp.get("confidence")
            if conf not in AMBIGUITY_CONFIDENCE_LEVELS:
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.confidence must be one of "
                        f"{sorted(AMBIGUITY_CONFIDENCE_LEVELS)}, got: {conf}",
                    )
                )

            nc = hyp.get("next_check")
            if not _non_empty_string(nc):
                errors.append(
                    _error(
                        "malformed_output",
                        f"{name}.next_check must be a non-empty string",
                    )
                )
            elif nc not in available_action_ids:
                errors.append(
                    _error(
                        "unsupported_action_reference",
                        f"{name} references unknown action_id: {nc}",
                    )
                )
            elif nc in FORBIDDEN_ACTION_IDS:
                errors.append(
                    _error(
                        "forbidden_action",
                        f"{name} is a forbidden action: {nc}",
                    )
                )

            all_text_parts: list[str] = []
            for value in hyp.values():
                if isinstance(value, str):
                    all_text_parts.append(value)
                elif isinstance(value, list):
                    for v in value:
                        if isinstance(v, str):
                            all_text_parts.append(v)
            combined_text = " ".join(all_text_parts).lower()
            for phrase in FORBIDDEN_ACTION_PHRASES:
                if phrase in combined_text:
                    errors.append(
                        _error(
                            "forbidden_action",
                            f"{name} contains forbidden action "
                            f"phrase: '{phrase}'",
                        )
                    )
                    break

    _check_common_safety(output, input_data, errors)
    return _result(errors)
