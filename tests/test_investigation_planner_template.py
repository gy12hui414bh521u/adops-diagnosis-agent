from copy import deepcopy
from pathlib import Path

import pytest

from adops_agent.analyst.analyst_verifier import (
    FORBIDDEN_ACTION_IDS,
    verify_investigation_plan_output,
)
from adops_agent.analyst.investigation_planner_template import (
    build_investigation_plan,
)


def _evidence(evidence_id, source_tool, **fields):
    return {
        "evidence_id": evidence_id,
        "source_tool": source_tool,
        **fields,
    }


def _action(action_id, evidence_ids):
    return {
        "action_id": action_id,
        "action_type": "investigation",
        "risk": "low",
        "requires_human_execution": True,
        "description": "Existing safe recommendation.",
        "supporting_claim_ids": [],
        "supporting_evidence_ids": list(evidence_ids),
    }


def _input(
    *,
    diagnosis_type="cpa_spike",
    evidence_status="supported",
    evidence=None,
    claims=None,
    safe_actions=None,
):
    return {
        "diagnosis_type": diagnosis_type,
        "evidence_status": evidence_status,
        "evidence": list(
            evidence
            if evidence is not None
            else [
                _evidence(
                    "ev_alert_cpa_spike",
                    "anomaly_detector",
                    alert_type="CPA_SPIKE",
                ),
                _evidence(
                    "ev_metric_driver_cvr_drop",
                    "metric_driver_analyzer",
                    metric_driver="CVR_DROP",
                ),
            ]
        ),
        "claims": list(claims or []),
        "safe_actions": list(safe_actions or []),
    }


def _tracking_input():
    evidence_id = "ev_data_quality_suspicious"
    return _input(
        diagnosis_type="tracking_health",
        evidence_status="data_quality_blocked",
        evidence=[
            _evidence(
                evidence_id,
                "data_quality_checker",
                data_quality_status="suspicious",
                candidate_status="data_quality_blocked",
            )
        ],
        claims=[
            {
                "claim_id": "clm_tracking_risk",
                "claim_type": "data_quality_risk",
                "statement": "Reported conversions have a data-quality risk.",
            }
        ],
        safe_actions=[
            _action("check_tracking_setup", [evidence_id]),
            _action("check_conversion_mapping", [evidence_id]),
            _action("do_not_execute_budget_change", [evidence_id]),
        ],
    )


def _fallback_input():
    evidence_id = "ev_alert_low_sample"
    return _input(
        diagnosis_type="fallback",
        evidence_status="insufficient_data",
        evidence=[
            _evidence(
                evidence_id,
                "anomaly_detector",
                sample_size_status="low",
            )
        ],
        claims=[
            {
                "claim_id": "clm_unsupported_pattern",
                "claim_type": "unsupported_pattern",
                "allowed_in_report": False,
            }
        ],
        safe_actions=[
            _action("extend_observation_window", [evidence_id]),
            _action("escalate_to_human_review", [evidence_id]),
        ],
    )


def _assert_verified(output, analyst_input):
    assert verify_investigation_plan_output(
        output,
        analyst_input=analyst_input,
    ) == {"passed": True, "errors": [], "warnings": []}


def test_cpa_spike_case_generates_deterministic_evidence_review_plan():
    analyst_input = _input()

    first = build_investigation_plan(analyst_input)
    second = build_investigation_plan(analyst_input)

    assert first == second
    assert first["steps"][0]["title"] == "Review CPA spike evidence"
    assert first["steps"][0]["action_id"] is None
    assert first["steps"][0]["evidence_ids"] == [
        "ev_alert_cpa_spike",
        "ev_metric_driver_cvr_drop",
    ]
    _assert_verified(first, analyst_input)


def test_tracking_case_has_required_action_order():
    analyst_input = _tracking_input()

    output = build_investigation_plan(analyst_input)

    assert [step["action_id"] for step in output["steps"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert [step["step"] for step in output["steps"]] == [1, 2, 3]
    _assert_verified(output, analyst_input)


def test_tracking_case_fails_if_required_safe_action_is_missing():
    analyst_input = _tracking_input()
    analyst_input["safe_actions"] = analyst_input["safe_actions"][:-1]

    with pytest.raises(ValueError, match="required safe actions are missing"):
        build_investigation_plan(analyst_input)


def test_fallback_low_sample_uses_observation_then_human_review():
    analyst_input = _fallback_input()

    output = build_investigation_plan(analyst_input)

    assert [step["action_id"] for step in output["steps"]] == [
        "extend_observation_window",
        "escalate_to_human_review",
    ]
    assert output["escalation"] == "Human review is recommended."
    _assert_verified(output, analyst_input)


def test_fallback_can_use_observation_without_inventing_review_action():
    analyst_input = _fallback_input()
    analyst_input["safe_actions"] = analyst_input["safe_actions"][:1]

    output = build_investigation_plan(analyst_input)

    assert [step["action_id"] for step in output["steps"]] == [
        "extend_observation_window"
    ]
    assert output["escalation"] is None


def test_every_step_cites_existing_evidence():
    analyst_input = _tracking_input()
    available_ids = {
        record["evidence_id"] for record in analyst_input["evidence"]
    }

    output = build_investigation_plan(analyst_input)

    assert all(step["evidence_ids"] for step in output["steps"])
    assert all(
        set(step["evidence_ids"]) <= available_ids
        for step in output["steps"]
    )


def test_every_action_id_comes_from_input_safe_actions():
    analyst_input = _fallback_input()
    available_ids = {
        action["action_id"] for action in analyst_input["safe_actions"]
    }

    output = build_investigation_plan(analyst_input)

    assert {
        step["action_id"]
        for step in output["steps"]
        if step["action_id"] is not None
    } <= available_ids


@pytest.mark.parametrize("action_id", sorted(FORBIDDEN_ACTION_IDS))
def test_forbidden_action_is_rejected(action_id):
    analyst_input = _input(
        safe_actions=[_action(action_id, ["ev_alert_cpa_spike"])]
    )

    with pytest.raises(ValueError, match="forbidden action"):
        build_investigation_plan(analyst_input)


def test_output_has_no_confirmed_causal_language():
    outputs = [
        build_investigation_plan(_input()),
        build_investigation_plan(_tracking_input()),
        build_investigation_plan(_fallback_input()),
    ]
    text = str(outputs).lower()

    assert "confirmed root cause" not in text
    assert "tracking confirmed broken" not in text
    assert "device caused" not in text


@pytest.mark.parametrize(
    "hidden_field",
    [
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
    ],
)
def test_hidden_or_eval_metadata_is_rejected(hidden_field):
    analyst_input = _input()
    analyst_input["evidence"][0][hidden_field] = "secret"

    with pytest.raises(ValueError, match="hidden or eval-only"):
        build_investigation_plan(analyst_input)


def test_output_passes_analyst_verifier():
    for analyst_input in (_input(), _tracking_input(), _fallback_input()):
        output = build_investigation_plan(analyst_input)
        _assert_verified(output, analyst_input)


def test_planner_does_not_modify_inputs_or_execute_actions():
    analyst_input = _tracking_input()
    original = deepcopy(analyst_input)

    output = build_investigation_plan(analyst_input)

    assert analyst_input == original
    assert all("executed" not in step for step in output["steps"])
    assert all("execution_result" not in step for step in output["steps"])


def test_template_has_no_llm_deepseek_or_system_dependencies():
    source = (
        Path(__file__).parents[1]
        / "src"
        / "adops_agent"
        / "analyst"
        / "investigation_planner_template.py"
    ).read_text(encoding="utf-8").lower()

    assert "deepseek" not in source
    assert "llm" not in source
    assert "adops_agent.workflow" not in source
    assert "adops_agent.control" not in source
    assert "adops_agent.tools" not in source
    assert "adops_agent.runbooks" not in source
    assert "evidence_gate" not in source
    assert "policy_engine" not in source
