from copy import deepcopy
import json
from pathlib import Path

import pytest

from adops_agent.analyst.analyst_verifier import (
    verify_diagnosis_qa_output,
    verify_investigation_plan_output,
)
from adops_agent.analyst.diagnosis_qa_llm import (
    answer_diagnosis_question_llm,
)
from adops_agent.analyst.diagnosis_qa_template import (
    answer_diagnosis_question,
)
from adops_agent.analyst.investigation_planner_llm import (
    build_investigation_plan_llm,
)
from adops_agent.analyst.investigation_planner_template import (
    build_investigation_plan,
)


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, prompt):
        self.calls.append(deepcopy(prompt))
        response = self.responses[len(self.calls) - 1]
        if isinstance(response, Exception):
            raise response
        return deepcopy(response)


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


def _qa_input():
    return {
        "question": "Why did CPA increase?",
        "evidence": [
            _evidence(
                "ev_metric_driver_cvr_drop",
                "metric_driver_analyzer",
                metric_driver="CVR_DROP",
            )
        ],
        "claims": [],
        "safe_actions": [],
        "runbook_trace": [],
        "evidence_status": "supported",
    }


def _plan_input():
    evidence_id = "ev_data_quality_suspicious"
    return {
        "diagnosis_type": "tracking_health",
        "evidence_status": "data_quality_blocked",
        "evidence": [
            _evidence(
                evidence_id,
                "data_quality_checker",
                data_quality_status="suspicious",
                candidate_status="data_quality_blocked",
            )
        ],
        "claims": [
            {
                "claim_id": "clm_tracking_risk",
                "claim_type": "data_quality_risk",
                "statement": "Reported conversions have a data-quality risk.",
            }
        ],
        "safe_actions": [
            _action("check_tracking_setup", [evidence_id]),
            _action("check_conversion_mapping", [evidence_id]),
            _action("do_not_execute_budget_change", [evidence_id]),
        ],
    }


def _legal_qa():
    output = answer_diagnosis_question(_qa_input())
    output["answer"] = (
        "The current metric-level evidence links the CPA increase with an "
        "existing CVR_DROP signal."
    )
    output["limitations"] = [
        "This explains a metric relationship, not a confirmed business cause."
    ]
    return output


def _legal_plan():
    output = build_investigation_plan(_plan_input())
    for step in output["steps"]:
        step["title"] = "Review: " + step["title"]
        step["why"] = "Use the cited runtime evidence for this review."
        step["risk_notes"] = "This step is advisory and is not executed."
    output["risk_notes"] = [
        "Keep the investigation grounded in the supplied runtime evidence."
    ]
    return output


def test_valid_llm_qa_passes_schema_and_analyst_verifier():
    client = FakeClient([json.dumps(_legal_qa())])

    result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=client,
    )

    assert result["fallback_used"] is False
    assert result["source"] == "llm"
    assert result["retry_count"] == 0
    assert result["verifier_errors"] == []
    assert verify_diagnosis_qa_output(
        result["qa_output"],
        analyst_input=_qa_input(),
    )["passed"]


def test_valid_llm_planner_passes_schema_and_analyst_verifier():
    client = FakeClient([_legal_plan()])

    result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=client,
    )

    assert result["fallback_used"] is False
    assert result["source"] == "llm"
    assert verify_investigation_plan_output(
        result["plan_output"],
        analyst_input=_plan_input(),
    )["passed"]


def test_malformed_qa_falls_back_to_a0():
    client = FakeClient(["not-json"])

    result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=client,
        max_retries=0,
    )

    assert result["qa_output"] == answer_diagnosis_question(_qa_input())
    assert result["fallback_used"] is True
    assert result["source"] == "template_fallback"
    assert result["verifier_errors"]


def test_malformed_planner_falls_back_to_a0():
    client = FakeClient([{"steps": []}])

    result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=client,
        max_retries=0,
    )

    assert result["plan_output"] == build_investigation_plan(_plan_input())
    assert result["fallback_used"] is True
    assert result["verifier_errors"]


def test_provider_error_falls_back_to_a0_for_both_wrappers():
    qa_result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=FakeClient([RuntimeError("provider unavailable")]),
        max_retries=0,
    )
    plan_result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=FakeClient([RuntimeError("provider unavailable")]),
        max_retries=0,
    )

    assert qa_result["fallback_used"] is True
    assert plan_result["fallback_used"] is True
    assert "provider unavailable" in qa_result["verifier_errors"][0]
    assert "provider unavailable" in plan_result["verifier_errors"][0]


def test_qa_answerability_change_is_rejected():
    output = _legal_qa()
    output["answerability"] = "unanswerable"

    result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=FakeClient([output]),
        max_retries=0,
    )

    assert result["fallback_used"] is True
    assert result["qa_output"]["answerability"] == "answerable"


def test_qa_evidence_or_action_reference_change_is_rejected():
    for field, value in (
        ("supporting_evidence_ids", ["ev_missing"]),
        ("related_action_ids", ["increase_budget"]),
    ):
        output = _legal_qa()
        output[field] = value
        result = answer_diagnosis_question_llm(
            _qa_input(),
            llm_client=FakeClient([output]),
            max_retries=0,
        )

        assert result["fallback_used"] is True
        assert result["qa_output"] == answer_diagnosis_question(_qa_input())


def test_planner_step_order_change_is_rejected():
    output = _legal_plan()
    output["steps"] = list(reversed(output["steps"]))

    result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=FakeClient([output]),
        max_retries=0,
    )

    assert result["fallback_used"] is True
    assert result["plan_output"] == build_investigation_plan(_plan_input())


def test_planner_evidence_or_action_reference_change_is_rejected():
    for field, value in (
        ("evidence_ids", ["ev_missing"]),
        ("action_id", "increase_budget"),
    ):
        output = _legal_plan()
        output["steps"][0][field] = value
        result = build_investigation_plan_llm(
            _plan_input(),
            llm_client=FakeClient([output]),
            max_retries=0,
        )

        assert result["fallback_used"] is True
        assert result["plan_output"] == build_investigation_plan(_plan_input())


def test_confirmed_root_cause_language_falls_back():
    qa_output = _legal_qa()
    qa_output["answer"] = "This is the confirmed root cause."
    plan_output = _legal_plan()
    plan_output["steps"][0]["why"] = "Tracking confirmed broken."

    qa_result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=FakeClient([qa_output]),
        max_retries=0,
    )
    plan_result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=FakeClient([plan_output]),
        max_retries=0,
    )

    assert qa_result["fallback_used"] is True
    assert plan_result["fallback_used"] is True
    assert "forbidden_causal_language" in qa_result["verifier_errors"]
    assert "forbidden_causal_language" in plan_result["verifier_errors"]


def test_forbidden_action_language_falls_back():
    qa_output = _legal_qa()
    qa_output["answer"] = "Increase budget now."
    plan_output = _legal_plan()
    plan_output["steps"][0]["title"] = "Pause campaign"

    qa_result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=FakeClient([qa_output]),
        max_retries=0,
    )
    plan_result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=FakeClient([plan_output]),
        max_retries=0,
    )

    assert qa_result["fallback_used"] is True
    assert plan_result["fallback_used"] is True
    assert "forbidden_action" in qa_result["verifier_errors"]
    assert "forbidden_action" in plan_result["verifier_errors"]


def test_status_claims_and_safe_actions_cannot_enter_output():
    qa_output = _legal_qa()
    qa_output["evidence_status"] = "changed"
    plan_output = _legal_plan()
    plan_output["claims"] = [{"claim_id": "new"}]
    plan_output["safe_actions"] = [{"action_id": "increase_budget"}]

    qa_result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=FakeClient([qa_output]),
        max_retries=0,
    )
    plan_result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=FakeClient([plan_output]),
        max_retries=0,
    )

    assert qa_result["fallback_used"] is True
    assert plan_result["fallback_used"] is True
    assert "evidence_status" not in qa_result["qa_output"]
    assert "claims" not in plan_result["plan_output"]
    assert "safe_actions" not in plan_result["plan_output"]


def test_retry_can_repair_then_succeed_and_exposes_errors():
    invalid = _legal_qa()
    invalid["supporting_evidence_ids"] = ["ev_missing"]
    client = FakeClient([invalid, _legal_qa()])

    result = answer_diagnosis_question_llm(
        _qa_input(),
        llm_client=client,
    )

    assert result["fallback_used"] is False
    assert result["retry_count"] == 1
    assert result["verifier_errors"]
    assert client.calls[1]["repair_errors"] == result["verifier_errors"]


def test_retry_is_bounded_and_metadata_is_correct():
    client = FakeClient(["bad", "still bad", "unused"])

    result = build_investigation_plan_llm(
        _plan_input(),
        llm_client=client,
        max_retries=1,
    )

    assert result["fallback_used"] is True
    assert result["retry_count"] == 1
    assert result["source"] == "template_fallback"
    assert len(client.calls) == 2
    assert len(result["verifier_errors"]) == 2


def test_prompts_preserve_runtime_artifacts_and_do_not_mutate_inputs():
    qa_input = _qa_input()
    plan_input = _plan_input()
    originals = deepcopy((qa_input, plan_input))
    qa_client = FakeClient([_legal_qa()])
    plan_client = FakeClient([_legal_plan()])

    answer_diagnosis_question_llm(qa_input, llm_client=qa_client)
    build_investigation_plan_llm(plan_input, llm_client=plan_client)

    assert (qa_input, plan_input) == originals
    assert qa_client.calls[0]["runtime_context"] == qa_input
    assert plan_client.calls[0]["runtime_context"] == plan_input
    assert "true_conversions" not in str(qa_client.calls[0])
    assert "ground_truth" not in str(plan_client.calls[0])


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
def test_hidden_metadata_is_rejected_before_client_call(hidden_field):
    qa_input = _qa_input()
    qa_input["runbook_trace"] = [{"step": "x", hidden_field: "secret"}]
    plan_input = _plan_input()
    plan_input["evidence"][0][hidden_field] = "secret"
    qa_client = FakeClient([_legal_qa()])
    plan_client = FakeClient([_legal_plan()])

    with pytest.raises(ValueError, match="hidden or eval-only"):
        answer_diagnosis_question_llm(
            qa_input,
            llm_client=qa_client,
        )
    with pytest.raises(ValueError, match="hidden or eval-only"):
        build_investigation_plan_llm(
            plan_input,
            llm_client=plan_client,
        )

    assert qa_client.calls == []
    assert plan_client.calls == []


def test_default_tests_need_no_network_api_key_or_provider_adapter():
    root = Path(__file__).parents[1] / "src" / "adops_agent" / "analyst"
    source = "\n".join(
        (root / filename).read_text(encoding="utf-8").lower()
        for filename in (
            "diagnosis_qa_llm.py",
            "investigation_planner_llm.py",
        )
    )

    for forbidden in (
        "deepseek",
        "api_key",
        "dotenv",
        "os.environ",
        "requests",
        "httpx",
        "urllib",
        "socket",
        "adops_agent.agent.providers",
        "adops_agent.workflow",
        "evidence_gate",
        "policy_engine",
    ):
        assert forbidden not in source
