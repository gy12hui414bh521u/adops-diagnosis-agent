"""Deterministic A0 template for human-facing investigation plans."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.analyst.analyst_verifier import (
    FORBIDDEN_ACTION_IDS,
    verify_investigation_plan_output,
)
from adops_agent.evidence.evidence_store import FORBIDDEN_METADATA_FIELDS


TRACKING_ACTION_ORDER = (
    "check_tracking_setup",
    "check_conversion_mapping",
    "do_not_execute_budget_change",
)
FALLBACK_ACTION_ORDER = (
    "extend_observation_window",
    "escalate_to_human_review",
)
ACTION_TEMPLATES = {
    "check_tracking_setup": {
        "title": "Check tracking setup",
        "why": (
            "Existing data-quality evidence indicates that the reported-"
            "conversion signal requires a tracking setup review."
        ),
        "risk_notes": (
            "This check investigates configuration and does not confirm a "
            "tracking failure."
        ),
    },
    "check_conversion_mapping": {
        "title": "Check conversion mapping",
        "why": (
            "Review whether reported conversion events and mappings match "
            "the intended measurement definition."
        ),
        "risk_notes": (
            "Do not infer a business cause from a mapping review alone."
        ),
    },
    "do_not_execute_budget_change": {
        "title": "Protect the current budget setting",
        "why": (
            "The current reported-conversion signal should not be used alone "
            "for a budget decision."
        ),
        "risk_notes": (
            "This is a safety guard and does not execute any account change."
        ),
    },
    "extend_observation_window": {
        "title": "Extend the observation window",
        "why": (
            "Collect more runtime observations before drawing a stronger "
            "conclusion from limited evidence."
        ),
        "risk_notes": (
            "Additional observations can improve coverage but do not ensure "
            "that the case becomes conclusive."
        ),
    },
    "escalate_to_human_review": {
        "title": "Escalate for human review",
        "why": (
            "The current pattern is unsupported or requires conservative "
            "review before any operational decision."
        ),
        "risk_notes": (
            "Human review remains advisory and no action is executed here."
        ),
    },
}
CPA_REVIEW_TEMPLATE = {
    "title": "Review CPA spike evidence",
    "why": (
        "Review the existing CPA alert and metric-level driver evidence "
        "before interpreting the reported change."
    ),
    "risk_notes": (
        "Metric-level evidence does not establish a confirmed business cause."
    ),
}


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


def _records(
    value: Any,
    *,
    name: str,
    id_field: str,
) -> list[dict[str, Any]]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"{name} must be a list of mappings")

    records = []
    identifiers = []
    for record in value:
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
        identifiers.append(identifier)
        records.append(deepcopy(dict(record)))

    if len(identifiers) != len(set(identifiers)):
        raise ValueError(f"{name} contains duplicate {id_field}")
    return records


def _text(value: Any) -> str:
    return value.strip().lower() if isinstance(value, str) else ""


def _is_tracking_case(
    diagnosis_type: str,
    evidence_status: str,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
) -> bool:
    diagnosis = _text(diagnosis_type)
    status = _text(evidence_status)
    return (
        "tracking" in diagnosis
        or "data_quality" in diagnosis
        or status == "data_quality_blocked"
        or any(
            record.get("data_quality_status") == "suspicious"
            or record.get("candidate_status") == "data_quality_blocked"
            for record in evidence
        )
        or any(claim.get("claim_type") == "data_quality_risk" for claim in claims)
    )


def _is_fallback_case(
    diagnosis_type: str,
    evidence_status: str,
    evidence: Sequence[Mapping[str, Any]],
    claims: Sequence[Mapping[str, Any]],
) -> bool:
    diagnosis = _text(diagnosis_type)
    status = _text(evidence_status)
    return (
        diagnosis in {"fallback", "unknown", "unsupported"}
        or status
        in {
            "insufficient_data",
            "needs_human_review",
            "unsupported",
            "no_relevant_alert",
        }
        or any(
            record.get("sample_size_status") == "low"
            or record.get("data_quality_status") == "insufficient_signal"
            for record in evidence
        )
        or any(
            claim.get("claim_type") == "unsupported_pattern"
            or claim.get("allowed_in_report") is False
            for claim in claims
        )
    )


def _action_index(
    actions: Sequence[Mapping[str, Any]],
) -> dict[str, Mapping[str, Any]]:
    indexed = {}
    for action in actions:
        action_id = action["action_id"]
        if action_id in FORBIDDEN_ACTION_IDS:
            raise ValueError(f"safe_actions contains forbidden action: {action_id}")
        indexed[action_id] = action
    return indexed


def _all_evidence_ids(
    evidence: Sequence[Mapping[str, Any]],
) -> list[str]:
    return [record["evidence_id"] for record in evidence]


def _relevant_evidence_ids(
    evidence: Sequence[Mapping[str, Any]],
    *,
    mode: str,
) -> list[str]:
    if mode == "tracking":
        selected = [
            record["evidence_id"]
            for record in evidence
            if record.get("source_tool") == "data_quality_checker"
            or record.get("data_quality_status") in {
                "suspicious",
                "insufficient_signal",
            }
        ]
    elif mode == "fallback":
        selected = [
            record["evidence_id"]
            for record in evidence
            if record.get("sample_size_status") == "low"
            or record.get("data_quality_status") == "insufficient_signal"
            or record.get("source_tool") in {
                "anomaly_detector",
                "reliability_scorer",
            }
        ]
    else:
        selected = [
            record["evidence_id"]
            for record in evidence
            if record.get("alert_type") == "CPA_SPIKE"
            or record.get("metric") == "cpa"
            or record.get("source_tool") == "metric_driver_analyzer"
        ]
    return selected or _all_evidence_ids(evidence)


def _grounding_ids(
    action: Mapping[str, Any],
    available_evidence_ids: Sequence[str],
    fallback_ids: Sequence[str],
) -> list[str]:
    available = set(available_evidence_ids)
    supporting_ids = action.get("supporting_evidence_ids")
    if isinstance(supporting_ids, Sequence) and not isinstance(
        supporting_ids, (str, bytes)
    ):
        grounded = [
            identifier
            for identifier in supporting_ids
            if isinstance(identifier, str) and identifier in available
        ]
        if grounded:
            return grounded
    return list(fallback_ids)


def _action_steps(
    action_order: Sequence[str],
    *,
    action_by_id: Mapping[str, Mapping[str, Any]],
    evidence_ids: Sequence[str],
    fallback_evidence_ids: Sequence[str],
    require_all: bool,
) -> list[dict[str, Any]]:
    if require_all:
        missing = [
            action_id
            for action_id in action_order
            if action_id not in action_by_id
        ]
        if missing:
            raise ValueError(
                "required safe actions are missing: " + ", ".join(missing)
            )

    steps = []
    for action_id in action_order:
        action = action_by_id.get(action_id)
        if action is None:
            continue
        grounding = _grounding_ids(
            action,
            evidence_ids,
            fallback_evidence_ids,
        )
        if not grounding:
            raise ValueError(
                f"safe action {action_id} has no existing evidence to cite"
            )
        template = ACTION_TEMPLATES[action_id]
        steps.append(
            {
                "step": len(steps) + 1,
                "title": template["title"],
                "why": template["why"],
                "risk_notes": template["risk_notes"],
                "evidence_ids": grounding,
                "action_id": action_id,
            }
        )
    return steps


def _cpa_steps(
    evidence_ids: Sequence[str],
    action_by_id: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    if not evidence_ids:
        raise ValueError("CPA spike plan requires existing evidence")
    steps = [
        {
            "step": 1,
            **CPA_REVIEW_TEMPLATE,
            "evidence_ids": list(evidence_ids),
            "action_id": None,
        }
    ]
    optional_actions = _action_steps(
        FALLBACK_ACTION_ORDER,
        action_by_id=action_by_id,
        evidence_ids=evidence_ids,
        fallback_evidence_ids=evidence_ids,
        require_all=False,
    )
    for optional_step in optional_actions:
        optional_step["step"] = len(steps) + 1
        steps.append(optional_step)
    return steps


def build_investigation_plan(
    analyst_input: Mapping[str, Any],
) -> dict[str, Any]:
    """Build a recommendation-only plan and require T026 verifier approval."""
    if not isinstance(analyst_input, Mapping):
        raise TypeError("analyst_input must be a mapping")

    forbidden_field = _find_forbidden_field(analyst_input)
    if forbidden_field is not None:
        raise ValueError(
            "analyst_input must not contain hidden or eval-only field: "
            f"{forbidden_field}"
        )

    diagnosis_type = analyst_input.get("diagnosis_type")
    evidence_status = analyst_input.get("evidence_status")
    if not isinstance(diagnosis_type, str) or not diagnosis_type.strip():
        raise ValueError("diagnosis_type must be a non-empty string")
    if not isinstance(evidence_status, str) or not evidence_status.strip():
        raise ValueError("evidence_status must be a non-empty string")

    evidence = _records(
        analyst_input.get("evidence"),
        name="evidence",
        id_field="evidence_id",
    )
    claims = _records(
        analyst_input.get("claims"),
        name="claims",
        id_field="claim_id",
    )
    safe_actions = _records(
        analyst_input.get("safe_actions"),
        name="safe_actions",
        id_field="action_id",
    )
    if not evidence:
        raise ValueError("investigation plan requires existing evidence")

    action_by_id = _action_index(safe_actions)
    all_evidence_ids = _all_evidence_ids(evidence)

    if _is_tracking_case(
        diagnosis_type,
        evidence_status,
        evidence,
        claims,
    ):
        mode = "tracking"
        relevant_ids = _relevant_evidence_ids(evidence, mode=mode)
        steps = _action_steps(
            TRACKING_ACTION_ORDER,
            action_by_id=action_by_id,
            evidence_ids=all_evidence_ids,
            fallback_evidence_ids=relevant_ids,
            require_all=True,
        )
        risk_notes = [
            "Reported-conversion risk must be reviewed before operational "
            "changes are considered."
        ]
        escalation = None
    elif _is_fallback_case(
        diagnosis_type,
        evidence_status,
        evidence,
        claims,
    ):
        mode = "fallback"
        relevant_ids = _relevant_evidence_ids(evidence, mode=mode)
        steps = _action_steps(
            FALLBACK_ACTION_ORDER,
            action_by_id=action_by_id,
            evidence_ids=all_evidence_ids,
            fallback_evidence_ids=relevant_ids,
            require_all=False,
        )
        if not steps:
            raise ValueError(
                "fallback plan requires an observation or human-review action"
            )
        risk_notes = [
            "Insufficient or unsupported evidence requires conservative "
            "follow-up."
        ]
        escalation = (
            "Human review is recommended."
            if "escalate_to_human_review" in action_by_id
            else None
        )
    else:
        mode = "cpa"
        relevant_ids = _relevant_evidence_ids(evidence, mode=mode)
        steps = _cpa_steps(relevant_ids, action_by_id)
        risk_notes = [
            "This plan reviews existing evidence and does not execute actions."
        ]
        escalation = None

    output = {
        "steps": steps,
        "risk_notes": risk_notes,
        "escalation": escalation,
    }
    verification = verify_investigation_plan_output(
        output,
        analyst_input=analyst_input,
    )
    if not verification["passed"]:
        messages = "; ".join(
            error["message"] for error in verification["errors"]
        )
        raise ValueError(f"template output failed AnalystVerifier: {messages}")
    return output
