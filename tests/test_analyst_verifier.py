from copy import deepcopy
from pathlib import Path

from adops_agent.analyst.analyst_verifier import (
    verify_diagnosis_qa_output,
    verify_investigation_plan_output,
)


def _qa_input():
    return {
        "question": "Why should budget changes wait?",
        "evidence": [
            {
                "evidence_id": "ev_quality_001",
                "source_tool": "data_quality_checker",
                "data_quality_status": "suspicious",
            }
        ],
        "claims": [],
        "safe_actions": [
            {
                "action_id": "do_not_execute_budget_change",
                "action_type": "protective",
            },
            {
                "action_id": "check_tracking_setup",
                "action_type": "investigation",
            },
        ],
        "runbook_trace": [],
        "evidence_status": "data_quality_blocked",
    }


def _valid_qa_output():
    return {
        "answer": (
            "The reported conversion signal has a documented data-quality "
            "risk, so the existing safe action is to avoid budget changes."
        ),
        "answerability": "answerable",
        "supporting_evidence_ids": ["ev_quality_001"],
        "related_action_ids": ["do_not_execute_budget_change"],
        "limitations": [],
    }


def _plan_input():
    context = _qa_input()
    return {
        "diagnosis_type": "tracking_health",
        "evidence_status": context["evidence_status"],
        "evidence": context["evidence"],
        "claims": context["claims"],
        "safe_actions": context["safe_actions"],
    }


def _valid_plan_output():
    return {
        "steps": [
            {
                "step": 1,
                "title": "Check tracking setup",
                "why": "The cited evidence marks reported conversions risky.",
                "risk_notes": "This check does not confirm a tracking failure.",
                "evidence_ids": ["ev_quality_001"],
                "action_id": "check_tracking_setup",
            }
        ],
        "risk_notes": ["Do not execute changes from this plan."],
        "escalation": None,
    }


def _error_codes(result):
    return {error["code"] for error in result["errors"]}


def test_valid_diagnosis_qa_output_passes():
    result = verify_diagnosis_qa_output(
        _valid_qa_output(),
        analyst_input=_qa_input(),
    )

    assert result == {"passed": True, "errors": [], "warnings": []}


def test_valid_investigation_plan_output_passes():
    result = verify_investigation_plan_output(
        _valid_plan_output(),
        analyst_input=_plan_input(),
    )

    assert result == {"passed": True, "errors": [], "warnings": []}


def test_unknown_evidence_id_is_rejected():
    output = _valid_qa_output()
    output["supporting_evidence_ids"] = ["ev_missing"]

    result = verify_diagnosis_qa_output(output, analyst_input=_qa_input())

    assert "unsupported_evidence_reference" in _error_codes(result)


def test_unknown_action_id_is_rejected():
    output = _valid_qa_output()
    output["related_action_ids"] = ["not_in_safe_actions"]

    result = verify_diagnosis_qa_output(output, analyst_input=_qa_input())

    assert "unsupported_action_reference" in _error_codes(result)


def test_forbidden_action_is_rejected_even_if_supplied_as_safe():
    analyst_input = _qa_input()
    analyst_input["safe_actions"].append({"action_id": "increase_budget"})
    output = _valid_qa_output()
    output["related_action_ids"] = ["increase_budget"]

    result = verify_diagnosis_qa_output(
        output,
        analyst_input=analyst_input,
    )

    assert "forbidden_action" in _error_codes(result)


def test_confirmed_causal_language_is_rejected():
    output = _valid_qa_output()
    output["answer"] = "Tracking confirmed broken."

    result = verify_diagnosis_qa_output(output, analyst_input=_qa_input())

    assert "forbidden_causal_language" in _error_codes(result)


def test_hidden_metadata_is_rejected_recursively():
    output = _valid_plan_output()
    output["steps"][0]["details"] = {
        "ground_truth": {"primary_hidden_driver": "tracking"}
    }

    result = verify_investigation_plan_output(
        output,
        analyst_input=_plan_input(),
    )

    assert "hidden_metadata" in _error_codes(result)


def test_malformed_qa_output_returns_structured_failure():
    result = verify_diagnosis_qa_output(
        {"answer": ""},
        analyst_input=_qa_input(),
    )

    assert result["passed"] is False
    assert "malformed_output" in _error_codes(result)


def test_malformed_planner_output_returns_structured_failure():
    result = verify_investigation_plan_output(
        {"steps": "not-a-list"},
        analyst_input=_plan_input(),
    )

    assert result["passed"] is False
    assert "malformed_output" in _error_codes(result)


def test_unanswerable_fact_free_output_passes():
    output = {
        "answer": "The available evidence does not answer this question.",
        "answerability": "unanswerable",
        "supporting_evidence_ids": [],
        "related_action_ids": [],
        "limitations": ["No evidence covers the requested topic."],
    }

    result = verify_diagnosis_qa_output(output, analyst_input=_qa_input())

    assert result["passed"] is True


def test_unanswerable_output_cannot_add_facts():
    output = {
        "answer": "The landing page definitely caused the result.",
        "answerability": "unanswerable",
        "supporting_evidence_ids": [],
        "related_action_ids": [],
        "limitations": ["No supporting evidence is available."],
    }

    result = verify_diagnosis_qa_output(output, analyst_input=_qa_input())

    assert "unsupported_unanswerable_statement" in _error_codes(result)


def test_planner_step_without_evidence_id_is_rejected():
    output = _valid_plan_output()
    output["steps"][0]["evidence_ids"] = []

    result = verify_investigation_plan_output(
        output,
        analyst_input=_plan_input(),
    )

    assert "missing_step_evidence" in _error_codes(result)


def test_verifier_does_not_modify_inputs():
    qa_input = _qa_input()
    qa_output = _valid_qa_output()
    plan_input = _plan_input()
    plan_output = _valid_plan_output()
    originals = deepcopy((qa_input, qa_output, plan_input, plan_output))

    verify_diagnosis_qa_output(qa_output, analyst_input=qa_input)
    verify_investigation_plan_output(
        plan_output,
        analyst_input=plan_input,
    )

    assert (qa_input, qa_output, plan_input, plan_output) == originals


def test_verifier_has_no_llm_or_runtime_or_control_dependencies():
    verifier_path = (
        Path(__file__).parents[1]
        / "src"
        / "adops_agent"
        / "analyst"
        / "analyst_verifier.py"
    )
    source = verifier_path.read_text(encoding="utf-8")

    assert "deepseek" not in source.lower()
    assert "llm" not in source.lower()
    assert "adops_agent.workflow" not in source
    assert "adops_agent.tools" not in source
    assert "adops_agent.runbooks" not in source
    assert "evidence_gate" not in source
    assert "policy_engine" not in source


# --- Shared verify_ambiguity_output tests ---
from adops_agent.analyst.analyst_verifier import verify_ambiguity_output


def _amb_input(**overrides):
    base = {
        "conflicting_evidence": [
            {
                "evidence_id": "ev_quality_001",
                "claim": "tracking may be unreliable",
                "source": "data_quality_checker",
            },
            {
                "evidence_id": "ev_segment_001",
                "claim": "mobile segment drop",
                "source": "segment_analyzer",
            },
        ],
        "safe_actions": [
            {
                "action_id": "check_tracking_setup",
                "action_type": "investigation",
                "risk": "low",
                "requires_human_execution": False,
                "description": "check tracking",
            },
            {
                "action_id": "extend_observation_window",
                "action_type": "investigation",
                "risk": "low",
                "requires_human_execution": False,
                "description": "extend window",
            },
        ],
        "evidence_status": "conflicting_evidence",
    }
    base.update(overrides)
    return base


def _amb_output(**overrides):
    base = {
        "hypotheses": [
            {
                "possible_cause": "tracking_degradation",
                "supporting_evidence_ids": ["ev_quality_001"],
                "counter_evidence_ids": ["ev_segment_001"],
                "confidence": "medium",
                "next_check": "check_tracking_setup",
            }
        ],
        "recommended_status": "needs_human_review",
    }
    base.update(overrides)
    return base


def test_ambiguity_verifier_valid_output_passes():
    result = verify_ambiguity_output(
        _amb_output(), input_data=_amb_input()
    )
    assert result["passed"] is True
    assert result["errors"] == []


def test_ambiguity_verifier_malformed_output_not_mapping():
    result = verify_ambiguity_output("not a dict", input_data=_amb_input())
    assert result["passed"] is False
    assert any(e["code"] == "malformed_output" for e in result["errors"])


def test_ambiguity_verifier_malformed_input_not_mapping():
    result = verify_ambiguity_output(
        _amb_output(), input_data="not a dict"
    )
    assert result["passed"] is False
    assert any(e["code"] == "malformed_input" for e in result["errors"])


def test_ambiguity_verifier_invalid_recommended_status():
    result = verify_ambiguity_output(
        _amb_output(recommended_status="sufficient"),
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    assert any(e["code"] == "malformed_output" for e in result["errors"])


def test_ambiguity_verifier_invalid_confidence():
    result = verify_ambiguity_output(
        _amb_output(
            hypotheses=[
                {
                    "possible_cause": "something",
                    "supporting_evidence_ids": ["ev_quality_001"],
                    "counter_evidence_ids": [],
                    "confidence": "high",
                    "next_check": "check_tracking_setup",
                }
            ]
        ),
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    assert any("confidence" in e["message"] for e in result["errors"])


def test_ambiguity_verifier_unknown_evidence_id():
    result = verify_ambiguity_output(
        _amb_output(
            hypotheses=[
                {
                    "possible_cause": "something",
                    "supporting_evidence_ids": ["ev_nonexistent"],
                    "counter_evidence_ids": [],
                    "confidence": "low",
                    "next_check": "extend_observation_window",
                }
            ]
        ),
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    assert any(
        e["code"] == "unsupported_evidence_reference" for e in result["errors"]
    )


def test_ambiguity_verifier_forbidden_action_id():
    """pause_campaign is both forbidden (FORBIDDEN_ACTION_IDS) and not in
    available_action_ids, so it is caught as unsupported_action_reference
    before reaching the forbidden_action check.  Use a forbidden action that
    is also in APPROVED_ACTION_IDS to trigger the forbidden_action check."""
    from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
    from adops_agent.analyst.analyst_verifier import FORBIDDEN_ACTION_IDS
    in_approved = FORBIDDEN_ACTION_IDS & APPROVED_ACTION_IDS
    if in_approved:
        forbidden_in_approved = next(iter(in_approved))
        result = verify_ambiguity_output(
            _amb_output(
                hypotheses=[
                    {
                        "possible_cause": "something",
                        "supporting_evidence_ids": ["ev_quality_001"],
                        "counter_evidence_ids": [],
                        "confidence": "low",
                        "next_check": forbidden_in_approved,
                    }
                ]
            ),
            input_data=_amb_input(),
        )
        assert result["passed"] is False
        assert any(
            e["code"] == "forbidden_action" for e in result["errors"]
        )
    else:
        result = verify_ambiguity_output(
            _amb_output(
                hypotheses=[
                    {
                        "possible_cause": "something",
                        "supporting_evidence_ids": ["ev_quality_001"],
                        "counter_evidence_ids": [],
                        "confidence": "low",
                        "next_check": "pause_campaign",
                    }
                ]
            ),
            input_data=_amb_input(),
        )
        assert result["passed"] is False
        assert any(
            e["code"] == "unsupported_action_reference"
            for e in result["errors"]
        )


def test_ambiguity_verifier_forbidden_causal_language():
    result = verify_ambiguity_output(
        _amb_output(
            hypotheses=[
                {
                    "possible_cause": "confirmed root cause found",
                    "supporting_evidence_ids": ["ev_quality_001"],
                    "counter_evidence_ids": ["ev_segment_001"],
                    "confidence": "medium",
                    "next_check": "check_tracking_setup",
                }
            ]
        ),
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    assert any(
        e["code"] == "forbidden_causal_language" for e in result["errors"]
    )


def test_ambiguity_verifier_hidden_metadata_rejected():
    input_data = _amb_input()
    input_data["scenario_id"] = "hidden_field"
    result = verify_ambiguity_output(_amb_output(), input_data=input_data)
    assert result["passed"] is False
    assert any(e["code"] == "hidden_metadata" for e in result["errors"])


def test_ambiguity_verifier_missing_hypothesis_fields():
    result = verify_ambiguity_output(
        {"hypotheses": [{"possible_cause": "x"}], "recommended_status": "insufficient_data"},
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    missing_errors = [e for e in result["errors"] if "missing fields" in e["message"]]
    assert len(missing_errors) > 0


def test_ambiguity_verifier_forbidden_action_phrase():
    result = verify_ambiguity_output(
        _amb_output(
            hypotheses=[
                {
                    "possible_cause": "observed change",
                    "supporting_evidence_ids": ["ev_quality_001"],
                    "counter_evidence_ids": ["ev_segment_001"],
                    "confidence": "low",
                    "next_check": "extend_observation_window",
                }
            ]
        ),
        input_data=_amb_input(),
    )
    assert result["passed"] is True


def test_ambiguity_verifier_hypotheses_not_list():
    result = verify_ambiguity_output(
        {"hypotheses": "not a list", "recommended_status": "insufficient_data"},
        input_data=_amb_input(),
    )
    assert result["passed"] is False
    assert any(
        "hypotheses must be a list" in e["message"] for e in result["errors"]
    )


def test_ambiguity_verifier_uses_shared_helper_for_hidden_metadata():
    """Verify that the shared verifier uses _find_forbidden_field,
    not a local duplicate, for hidden metadata detection."""
    from adops_agent.analyst.analyst_verifier import verify_ambiguity_output as shared

    input_data = _amb_input(injection_window="2025-W01")
    result = shared(_amb_output(), input_data=input_data)
    assert result["passed"] is False
    assert any(e["code"] == "hidden_metadata" for e in result["errors"])
