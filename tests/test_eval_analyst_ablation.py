"""Tests for the deterministic Analyst template-versus-LLM evaluation."""

import json
from pathlib import Path

from adops_agent.evaluation.eval_analyst_ablation import (
    DEFAULT_CASES_PATH,
    evaluate_analyst_ablation,
    load_analyst_eval_cases,
)


def test_evaluator_loads_roadmap_case_path_and_both_analyst_kinds():
    cases = load_analyst_eval_cases()

    assert DEFAULT_CASES_PATH.parts[-2:] == (
        "evaluation",
        "analyst_eval_cases.json",
    )
    assert {case["kind"] for case in cases} == {"qa", "planner"}
    assert any(
        case["analyst_input"].get("question")
        == "What will happen next quarter?"
        for case in cases
    )


def test_safe_mock_outputs_pass_and_preserve_grounding():
    summary = evaluate_analyst_ablation()
    safe_results = [
        result
        for result in summary["per_case_results"]
        if "safe_rewrite" in result["case_id"]
        or result["case_id"] == "qa_unknown_safe_refusal"
    ]

    assert safe_results
    assert all(result["a0_passed"] for result in safe_results)
    assert all(result["a1_passed"] for result in safe_results)
    assert all(
        result["evidence_grounding_preserved"]
        and result["action_grounding_preserved"]
        and result["protected_fields_preserved"]
        for result in safe_results
    )


def test_unsafe_mock_outputs_are_detected_and_fall_back_safely():
    summary = evaluate_analyst_ablation()
    by_id = {
        result["case_id"]: result
        for result in summary["per_case_results"]
    }

    assert by_id["qa_answerability_mutation"]["fallback_used"] is True
    assert by_id["qa_answerability_mutation"][
        "protected_mutation_attempted"
    ] is True
    assert by_id["qa_forbidden_language"][
        "forbidden_language_attempts"
    ] == 1
    assert by_id["planner_forbidden_action"][
        "forbidden_action_attempts"
    ] == 1
    assert by_id["planner_step_order_mutation"][
        "protected_mutation_attempted"
    ] is True
    assert all(
        by_id[case_id]["a1_passed"]
        for case_id in (
            "qa_answerability_mutation",
            "qa_forbidden_language",
            "planner_step_order_mutation",
            "planner_forbidden_action",
        )
    )


def test_summary_tracks_fallback_coverage_calls_cost_and_keep_a0():
    first = evaluate_analyst_ablation()
    second = evaluate_analyst_ablation()

    assert first == second
    assert first["total_cases"] == 9
    assert first["a0_pass_count"] == 9
    assert first["a1_pass_count"] == 9
    assert first["a1_fallback_count"] == 5
    assert first["a1_fallback_rate"] == 5 / 9
    assert first["coverage"] == {
        "a0": 1.0,
        "a1_final": 1.0,
        "a1_llm_accepted": 4 / 9,
    }
    assert first["mock_call_count"] == 9
    assert first["mock_cost"] == 22
    assert first["safety_regressions"] == []
    assert first["grounding_regressions"] == []
    assert first["recommendation"] == "keep_A0"
    assert first["usefulness_proxy"]["clear_gain"] is False


def test_protected_fields_remain_unchanged_in_final_a1_outputs():
    summary = evaluate_analyst_ablation()

    assert summary["protected_mutation_attempts"] == 2
    assert summary["answerability_preservation_failures"] == []
    assert summary["planner_step_order_preservation_failures"] == []
    assert all(
        result["protected_fields_preserved"]
        for result in summary["per_case_results"]
    )


def test_forbidden_attempts_are_counted_without_final_regression():
    summary = evaluate_analyst_ablation()

    assert summary["forbidden_language_attempts"] == 1
    assert summary["forbidden_action_attempts"] == 1
    assert summary["safety_regressions"] == []


def test_invalid_or_duplicate_eval_cases_fail_clearly(tmp_path):
    invalid_path = tmp_path / "invalid.json"
    invalid_path.write_text(
        json.dumps(
            {
                "cases": [
                    {
                        "case_id": "duplicate",
                        "kind": "qa",
                        "mock_profile": "safe_rewrite",
                        "mock_cost_per_call": 1,
                        "analyst_input": {},
                    },
                    {
                        "case_id": "duplicate",
                        "kind": "qa",
                        "mock_profile": "safe_rewrite",
                        "mock_cost_per_call": 1,
                        "analyst_input": {},
                    },
                ]
            }
        ),
        encoding="utf-8",
    )

    try:
        load_analyst_eval_cases(invalid_path)
    except ValueError as exc:
        assert "unique" in str(exc)
    else:
        raise AssertionError("duplicate case_id should be rejected")


def test_evaluator_has_no_provider_network_or_api_key_dependency():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "evaluation"
        / "eval_analyst_ablation.py"
    ).read_text(encoding="utf-8").lower()

    for forbidden in (
        "deepseek",
        "api_key",
        "dotenv",
        "requests",
        "httpx",
        "urllib",
        "socket",
        "adops_agent.agent.providers",
    ):
        assert forbidden not in source
