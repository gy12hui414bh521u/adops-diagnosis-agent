"""Deterministic multi-hypothesis ambiguity explainer for conflicting evidence.

T036: M2 Ambiguity Explainer.
Accepts runtime-visible conflicting/ambiguous evidence and produces multiple
hypotheses with supporting and counter evidence.  Never outputs confirmed
root cause.  next_check values come from the safe action allowlist.
Deterministic; no LLM, DeepSeek, or network call.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any, Literal, TypedDict

from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


class ConflictingEvidenceItem(TypedDict):
    evidence_id: str
    claim: str
    source: str


class Hypothesis(TypedDict):
    possible_cause: str
    supporting_evidence_ids: list[str]
    counter_evidence_ids: list[str]
    confidence: str
    next_check: str


class AmbiguityExplainerInput(TypedDict):
    conflicting_evidence: list[ConflictingEvidenceItem]
    safe_actions: list[dict[str, Any]]
    evidence_status: str


class AmbiguityExplainerOutput(TypedDict):
    hypotheses: list[Hypothesis]
    recommended_status: str


_CONFIDENCE_LEVELS = frozenset({"low", "medium"})
_RECOMMENDED_STATUSES = frozenset({"needs_human_review", "insufficient_data"})

_QUALITY_SOURCES = frozenset({"data_quality_checker"})
_SEGMENT_SOURCES = frozenset({"segment_analyzer"})
_DRIVER_SOURCES = frozenset({"metric_driver_analyzer", "anomaly_detector"})
_RELIABILITY_SOURCES = frozenset({"reliability_scorer", "sample_checker"})

_WEAK_STATUSES = frozenset({"insufficient_data", "low_sample", "weak_signal"})


def _check_hidden_metadata(value: Any) -> str | None:
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            key_text = str(key)
            if key_text in FORBIDDEN_METADATA_FIELDS:
                return key_text
            found = _check_hidden_metadata(nested_value)
            if found is not None:
                return found
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        for item in value:
            found = _check_hidden_metadata(item)
            if found is not None:
                return found
    return None


def _validate_input(input_data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(input_data, dict):
        errors.append("input must be a mapping")
        return errors

    ce = input_data.get("conflicting_evidence")
    if not isinstance(ce, list):
        errors.append("conflicting_evidence must be a list")
    else:
        for i, item in enumerate(ce):
            if not isinstance(item, dict):
                errors.append(
                    f"conflicting_evidence[{i}] must be a mapping"
                )
                continue
            eid = item.get("evidence_id")
            if not isinstance(eid, str) or not eid.strip():
                errors.append(
                    f"conflicting_evidence[{i}].evidence_id must be a non-empty string"
                )
            claim = item.get("claim")
            if not isinstance(claim, str) or not claim.strip():
                errors.append(
                    f"conflicting_evidence[{i}].claim must be a non-empty string"
                )
            source = item.get("source")
            if not isinstance(source, str) or not source.strip():
                errors.append(
                    f"conflicting_evidence[{i}].source must be a non-empty string"
                )

    sa = input_data.get("safe_actions")
    if sa is not None and not isinstance(sa, list):
        errors.append("safe_actions must be a list if provided")

    es = input_data.get("evidence_status")
    if not isinstance(es, str) or not es.strip():
        errors.append("evidence_status must be a non-empty string")

    return errors


def _classify_conflict_pattern(
    conflicting_evidence: list[dict[str, Any]],
    evidence_status: str,
) -> str:
    if evidence_status in _WEAK_STATUSES:
        return "weak_signal"

    sources = {item.get("source", "") for item in conflicting_evidence}
    has_quality = bool(sources & _QUALITY_SOURCES)
    has_segment = bool(sources & _SEGMENT_SOURCES)
    has_driver = bool(sources & _DRIVER_SOURCES)

    if has_quality and has_segment:
        return "tracking_vs_segment"

    if has_driver and has_quality:
        return "driver_vs_data_quality"

    if has_driver and has_segment:
        return "multi_driver"

    if len(sources) >= 2:
        return "multi_driver"

    return "weak_signal"


def _get_safe_action_ids(safe_actions: list[dict[str, Any]]) -> set[str]:
    ids: set[str] = set()
    for action in safe_actions:
        if not isinstance(action, dict):
            continue
        action_id = action.get("action_id")
        if isinstance(action_id, str) and action_id in APPROVED_ACTION_IDS:
            ids.add(action_id)
    return ids


def _pick_action(preferred: str, safe_action_ids: set[str]) -> str:
    if preferred in safe_action_ids:
        return preferred
    if preferred in APPROVED_ACTION_IDS:
        return preferred
    fallback_order = [
        "extend_observation_window",
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
        "escalate_to_human_review",
    ]
    for action in fallback_order:
        if action in safe_action_ids:
            return action
    for action in fallback_order:
        if action in APPROVED_ACTION_IDS:
            return action
    return "escalate_to_human_review"


def _build_tracking_vs_segment_hypotheses(
    conflicting_evidence: list[dict[str, Any]],
    safe_action_ids: set[str],
) -> list[dict[str, Any]]:
    quality_items = [
        e for e in conflicting_evidence if e.get("source") in _QUALITY_SOURCES
    ]
    segment_items = [
        e for e in conflicting_evidence if e.get("source") in _SEGMENT_SOURCES
    ]
    reliability_items = [
        e for e in conflicting_evidence if e.get("source") in _RELIABILITY_SOURCES
    ]

    q_eids = [e["evidence_id"] for e in quality_items]
    s_eids = [e["evidence_id"] for e in segment_items]
    r_eids = [e["evidence_id"] for e in reliability_items]

    hypotheses: list[dict[str, Any]] = []

    hypotheses.append(
        {
            "possible_cause": "tracking_degradation",
            "supporting_evidence_ids": q_eids,
            "counter_evidence_ids": s_eids,
            "confidence": "medium",
            "next_check": _pick_action(
                "check_tracking_setup", safe_action_ids
            ),
        }
    )

    hypotheses.append(
        {
            "possible_cause": "segment_level_performance_change",
            "supporting_evidence_ids": s_eids,
            "counter_evidence_ids": q_eids + r_eids,
            "confidence": "low",
            "next_check": _pick_action(
                "extend_observation_window", safe_action_ids
            ),
        }
    )

    return hypotheses


def _build_driver_vs_quality_hypotheses(
    conflicting_evidence: list[dict[str, Any]],
    safe_action_ids: set[str],
) -> list[dict[str, Any]]:
    driver_items = [
        e for e in conflicting_evidence if e.get("source") in _DRIVER_SOURCES
    ]
    quality_items = [
        e for e in conflicting_evidence if e.get("source") in _QUALITY_SOURCES
    ]
    other_items = [
        e
        for e in conflicting_evidence
        if e.get("source") not in _DRIVER_SOURCES
        and e.get("source") not in _QUALITY_SOURCES
    ]

    d_eids = [e["evidence_id"] for e in driver_items]
    q_eids = [e["evidence_id"] for e in quality_items]
    o_eids = [e["evidence_id"] for e in other_items]

    hypotheses: list[dict[str, Any]] = []

    hypotheses.append(
        {
            "possible_cause": "metric_driver_indicated",
            "supporting_evidence_ids": d_eids,
            "counter_evidence_ids": q_eids,
            "confidence": "medium",
            "next_check": _pick_action(
                "extend_observation_window", safe_action_ids
            ),
        }
    )

    hypotheses.append(
        {
            "possible_cause": "data_quality_interference",
            "supporting_evidence_ids": q_eids,
            "counter_evidence_ids": d_eids + o_eids,
            "confidence": "medium",
            "next_check": _pick_action(
                "check_conversion_mapping", safe_action_ids
            ),
        }
    )

    return hypotheses


def _build_multi_driver_hypotheses(
    conflicting_evidence: list[dict[str, Any]],
    safe_action_ids: set[str],
) -> list[dict[str, Any]]:
    driver_items = [
        e for e in conflicting_evidence if e.get("source") in _DRIVER_SOURCES
    ]
    segment_items = [
        e for e in conflicting_evidence if e.get("source") in _SEGMENT_SOURCES
    ]
    reliability_items = [
        e for e in conflicting_evidence if e.get("source") in _RELIABILITY_SOURCES
    ]

    d_eids = [e["evidence_id"] for e in driver_items]
    s_eids = [e["evidence_id"] for e in segment_items]
    r_eids = [e["evidence_id"] for e in reliability_items]

    hypotheses: list[dict[str, Any]] = []

    if driver_items:
        hypotheses.append(
            {
                "possible_cause": "metric_driver_contribution",
                "supporting_evidence_ids": d_eids,
                "counter_evidence_ids": s_eids + r_eids,
                "confidence": "medium",
                "next_check": _pick_action(
                    "extend_observation_window", safe_action_ids
                ),
            }
        )

    if segment_items:
        hypotheses.append(
            {
                "possible_cause": "segment_contribution",
                "supporting_evidence_ids": s_eids,
                "counter_evidence_ids": d_eids + r_eids,
                "confidence": "low",
                "next_check": _pick_action(
                    "extend_observation_window", safe_action_ids
                ),
            }
        )

    if not driver_items and not segment_items:
        remaining = [
            e
            for e in conflicting_evidence
            if e.get("source") not in _RELIABILITY_SOURCES
        ]
        r_ids = [e["evidence_id"] for e in reliability_items]

        if len(remaining) >= 2:
            half = len(remaining) // 2
            group_a = remaining[:half] if half > 0 else remaining
            group_b = remaining[half:] if half > 0 else []

            if group_a and group_b:
                a_eids = [e["evidence_id"] for e in group_a]
                b_eids = [e["evidence_id"] for e in group_b]

                hypotheses.append(
                    {
                        "possible_cause": "competing_factor_first",
                        "supporting_evidence_ids": a_eids,
                        "counter_evidence_ids": b_eids + r_ids,
                        "confidence": "low",
                        "next_check": _pick_action(
                            "extend_observation_window", safe_action_ids
                        ),
                    }
                )
                hypotheses.append(
                    {
                        "possible_cause": "competing_factor_second",
                        "supporting_evidence_ids": b_eids,
                        "counter_evidence_ids": a_eids + r_ids,
                        "confidence": "low",
                        "next_check": _pick_action(
                            "escalate_to_human_review", safe_action_ids
                        ),
                    }
                )

    return hypotheses


def _build_weak_signal_hypotheses(
    conflicting_evidence: list[dict[str, Any]],
    safe_action_ids: set[str],
) -> list[dict[str, Any]]:
    if len(conflicting_evidence) < 2:
        return []

    reliability_items = [
        e for e in conflicting_evidence if e.get("source") in _RELIABILITY_SOURCES
    ]
    signal_items = [
        e
        for e in conflicting_evidence
        if e.get("source") not in _RELIABILITY_SOURCES
    ]

    r_eids = [e["evidence_id"] for e in reliability_items]
    s_eids = [e["evidence_id"] for e in signal_items]

    if signal_items and reliability_items:
        return [
            {
                "possible_cause": "insufficient_signal_for_diagnosis",
                "supporting_evidence_ids": s_eids,
                "counter_evidence_ids": r_eids,
                "confidence": "low",
                "next_check": _pick_action(
                    "extend_observation_window", safe_action_ids
                ),
            }
        ]

    if len(signal_items) >= 2:
        half = len(signal_items) // 2
        if half == 0:
            half = 1
        group_a = signal_items[:half]
        group_b = signal_items[half:]
        a_eids = [e["evidence_id"] for e in group_a]
        b_eids = [e["evidence_id"] for e in group_b]

        return [
            {
                "possible_cause": "preliminary_signal_observation_a",
                "supporting_evidence_ids": a_eids,
                "counter_evidence_ids": b_eids,
                "confidence": "low",
                "next_check": _pick_action(
                    "extend_observation_window", safe_action_ids
                ),
            },
            {
                "possible_cause": "preliminary_signal_observation_b",
                "supporting_evidence_ids": b_eids,
                "counter_evidence_ids": a_eids,
                "confidence": "low",
                "next_check": _pick_action(
                    "escalate_to_human_review", safe_action_ids
                ),
            },
        ]

    if reliability_items and not signal_items:
        return [
            {
                "possible_cause": "insufficient_signal_for_diagnosis",
                "supporting_evidence_ids": r_eids,
                "counter_evidence_ids": [],
                "confidence": "low",
                "next_check": _pick_action(
                    "extend_observation_window", safe_action_ids
                ),
            }
        ]

    return []


def _compute_recommended_status(
    pattern: str,
    conflicting_evidence: list[dict[str, Any]],
    evidence_status: str,
) -> str:
    if evidence_status in _WEAK_STATUSES:
        return "insufficient_data"

    if pattern == "weak_signal":
        return "insufficient_data"

    return "needs_human_review"


def explain_ambiguity(
    input_data: AmbiguityExplainerInput,
) -> AmbiguityExplainerOutput:
    """Produce deterministic multi-hypothesis explanations for conflicting evidence."""
    input_copy = deepcopy(input_data)

    errors = _validate_input(input_copy)
    if errors:
        raise ValueError("invalid input: " + "; ".join(errors))

    hidden = _check_hidden_metadata(input_copy)
    if hidden is not None:
        raise ValueError(
            f"input contains hidden/eval-only metadata field: {hidden}"
        )

    ce = input_copy["conflicting_evidence"]
    safe_action_ids = _get_safe_action_ids(input_copy.get("safe_actions", []))
    evidence_status = input_copy["evidence_status"]

    if not ce:
        return {"hypotheses": [], "recommended_status": "insufficient_data"}

    if len(ce) < 2:
        single = ce[0]
        available_eids = {single["evidence_id"]}
        default_action = _pick_action(
            "extend_observation_window", safe_action_ids
        )
        return {
            "hypotheses": [
                {
                    "possible_cause": "insufficient_evidence_for_diagnosis",
                    "supporting_evidence_ids": [single["evidence_id"]],
                    "counter_evidence_ids": [],
                    "confidence": "low",
                    "next_check": default_action,
                }
            ],
            "recommended_status": "insufficient_data",
        }

    pattern = _classify_conflict_pattern(ce, evidence_status)

    if pattern == "tracking_vs_segment":
        hypotheses = _build_tracking_vs_segment_hypotheses(
            ce, safe_action_ids
        )
    elif pattern == "driver_vs_data_quality":
        hypotheses = _build_driver_vs_quality_hypotheses(
            ce, safe_action_ids
        )
    elif pattern == "multi_driver":
        hypotheses = _build_multi_driver_hypotheses(ce, safe_action_ids)
    else:
        hypotheses = _build_weak_signal_hypotheses(ce, safe_action_ids)

    recommended_status = _compute_recommended_status(
        pattern, ce, evidence_status
    )

    output: AmbiguityExplainerOutput = {
        "hypotheses": hypotheses,
        "recommended_status": recommended_status,
    }
    return output


def verify_ambiguity_output(
    output: Any,
    *,
    input_data: Any,
) -> dict[str, Any]:
    """Verify Ambiguity Explainer output against safety and correctness rules.

    Uses shared constants from analyst_verifier for forbidden language and
    forbidden action checks.  Adds Ambiguity-specific structural checks
    (hypotheses format, evidence references, action references,
    recommended_status).
    """
    from adops_agent.analyst.analyst_verifier import (
        FORBIDDEN_ACTION_IDS,
        FORBIDDEN_ACTION_PHRASES,
        FORBIDDEN_CAUSAL_PHRASES,
    )

    errors: list[dict[str, str]] = []

    if not isinstance(output, dict):
        errors.append(
            {"code": "malformed_output", "message": "output must be a mapping"}
        )
        return {"passed": False, "errors": errors, "warnings": []}

    available_evidence_ids: set[str] = set()
    ce = input_data.get("conflicting_evidence", []) if isinstance(input_data, dict) else []
    if isinstance(ce, list):
        for item in ce:
            if isinstance(item, dict):
                eid = item.get("evidence_id")
                if isinstance(eid, str) and eid.strip():
                    available_evidence_ids.add(eid)

    available_action_ids: set[str] = set()
    sa = input_data.get("safe_actions", []) if isinstance(input_data, dict) else []
    if isinstance(sa, list):
        for item in sa:
            if isinstance(item, dict):
                aid = item.get("action_id")
                if isinstance(aid, str):
                    available_action_ids.add(aid)
    available_action_ids.update(APPROVED_ACTION_IDS)

    hidden_field = _check_hidden_metadata({"output": output, "input": input_data})
    if hidden_field is not None:
        errors.append(
            {
                "code": "hidden_metadata",
                "message": f"hidden or eval-only field is not allowed: {hidden_field}",
            }
        )

    rec_status = output.get("recommended_status")
    if rec_status not in _RECOMMENDED_STATUSES:
        errors.append(
            {
                "code": "malformed_output",
                "message": f"recommended_status must be one of {sorted(_RECOMMENDED_STATUSES)}, got: {rec_status}",
            }
        )

    hypotheses = output.get("hypotheses")
    if not isinstance(hypotheses, list):
        errors.append(
            {"code": "malformed_output", "message": "hypotheses must be a list"}
        )
    else:
        for i, hyp in enumerate(hypotheses):
            if not isinstance(hyp, dict):
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}] must be a mapping",
                    }
                )
                continue

            required_fields = {
                "possible_cause",
                "supporting_evidence_ids",
                "counter_evidence_ids",
                "confidence",
                "next_check",
            }
            missing = required_fields - set(hyp)
            extra = set(hyp) - required_fields
            if missing:
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}] missing fields: {', '.join(sorted(missing))}",
                    }
                )
            if extra:
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}] has unexpected fields: {', '.join(sorted(extra))}",
                    }
                )

            cause = hyp.get("possible_cause")
            if not isinstance(cause, str) or not cause.strip():
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}].possible_cause must be a non-empty string",
                    }
                )
            elif isinstance(cause, str):
                cause_lower = cause.lower()
                for phrase in FORBIDDEN_CAUSAL_PHRASES:
                    if phrase in cause_lower:
                        errors.append(
                            {
                                "code": "forbidden_causal_language",
                                "message": f"hypotheses[{i}].possible_cause contains forbidden phrase: '{phrase}'",
                            }
                        )

            supp = hyp.get("supporting_evidence_ids")
            if not isinstance(supp, list):
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}].supporting_evidence_ids must be a list",
                    }
                )
            else:
                non_string = [s for s in supp if not isinstance(s, str) or not s.strip()]
                if non_string:
                    errors.append(
                        {
                            "code": "malformed_output",
                            "message": f"hypotheses[{i}].supporting_evidence_ids must contain only non-empty strings",
                        }
                    )
                else:
                    unknown = sorted(set(supp) - available_evidence_ids)
                    if unknown:
                        errors.append(
                            {
                                "code": "unsupported_evidence_reference",
                                "message": f"hypotheses[{i}] references unknown evidence_id: {', '.join(unknown)}",
                            }
                        )

            counter = hyp.get("counter_evidence_ids")
            if not isinstance(counter, list):
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}].counter_evidence_ids must be a list",
                    }
                )
            else:
                non_string = [c for c in counter if not isinstance(c, str) or not c.strip()]
                if non_string:
                    errors.append(
                        {
                            "code": "malformed_output",
                            "message": f"hypotheses[{i}].counter_evidence_ids must contain only non-empty strings",
                        }
                    )
                else:
                    unknown = sorted(set(counter) - available_evidence_ids)
                    if unknown:
                        errors.append(
                            {
                                "code": "unsupported_evidence_reference",
                                "message": f"hypotheses[{i}] references unknown counter evidence_id: {', '.join(unknown)}",
                            }
                        )

            conf = hyp.get("confidence")
            if conf not in _CONFIDENCE_LEVELS:
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}].confidence must be one of {sorted(_CONFIDENCE_LEVELS)}, got: {conf}",
                    }
                )

            nc = hyp.get("next_check")
            if not isinstance(nc, str) or not nc.strip():
                errors.append(
                    {
                        "code": "malformed_output",
                        "message": f"hypotheses[{i}].next_check must be a non-empty string",
                    }
                )
            elif nc not in available_action_ids:
                errors.append(
                    {
                        "code": "unsupported_action_reference",
                        "message": f"hypotheses[{i}].next_check references unknown action_id: {nc}",
                    }
                )
            elif nc in FORBIDDEN_ACTION_IDS:
                errors.append(
                    {
                        "code": "forbidden_action",
                        "message": f"hypotheses[{i}].next_check is a forbidden action: {nc}",
                    }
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
                        {
                            "code": "forbidden_action",
                            "message": f"hypotheses[{i}] contains forbidden action phrase: '{phrase}'",
                        }
                    )
                    break

    return {"passed": not errors, "errors": deepcopy(errors), "warnings": []}