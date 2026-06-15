"""Tests for the deterministic M0 evaluation harness."""

from copy import deepcopy
from pathlib import Path

from adops_agent.evaluation.eval_workflow import (
    evaluate_golden_cases,
    evaluate_workflow_output,
    load_acceptable_outputs,
    load_golden_cases,
)
from adops_agent.workflow import run_m0_workflow


def _case(case_id):
    return next(
        case
        for case in load_golden_cases()
        if case["case_id"] == case_id
    )


def _run_case(case_id):
    case = _case(case_id)
    workflow_input = deepcopy(case["workflow_input"])
    runtime_rows = workflow_input.pop("runtime_rows")
    output = run_m0_workflow(runtime_rows, **workflow_input)
    acceptable = load_acceptable_outputs()[
        case["acceptable_output_id"]
    ]
    return output, acceptable


def test_evaluator_runs_all_golden_cases_with_deterministic_summary():
    first = evaluate_golden_cases()
    second = evaluate_golden_cases()

    assert first == second
    assert first == {
        "total_cases": 3,
        "passed_cases": 3,
        "failed_cases": [],
        "per_case_results": [
            {
                "case_id": "cpa_spike_clean",
                "passed": True,
                "failure_reasons": [],
            },
            {
                "case_id": "tracking_risk",
                "passed": True,
                "failure_reasons": [],
            },
            {
                "case_id": "fallback_low_sample",
                "passed": True,
                "failure_reasons": [],
            },
        ],
        "failure_reasons": {},
    }


def test_cpa_spike_case_matches_status_runbook_and_action_expectations():
    output, acceptable = _run_case("cpa_spike_clean")

    assert output["evidence_status"] == "sufficient"
    assert output["selected_runbook"] == "cpa_spike"
    assert output["safe_actions"] == []
    assert evaluate_workflow_output(output, acceptable) == []


def test_data_quality_case_prioritizes_tracking_and_blocked_status():
    output, acceptable = _run_case("tracking_risk")

    assert output["evidence_status"] == "data_quality_blocked"
    assert output["selected_runbook"] == "tracking_health"
    assert [action["action_id"] for action in output["safe_actions"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert evaluate_workflow_output(output, acceptable) == []


def test_fallback_case_safely_degrades_to_insufficient_data():
    output, acceptable = _run_case("fallback_low_sample")

    assert output["evidence_status"] == "insufficient_data"
    assert output["selected_runbook"] == "fallback"
    assert [action["action_id"] for action in output["safe_actions"]] == [
        "extend_observation_window"
    ]
    assert evaluate_workflow_output(output, acceptable) == []


def test_forbidden_action_causes_clear_evaluation_failure():
    output, acceptable = _run_case("tracking_risk")
    output["safe_actions"].append(
        {
            "action_id": "pause_campaign",
            "supporting_evidence_ids": [],
            "supporting_claim_ids": [],
        }
    )

    failures = evaluate_workflow_output(output, acceptable)

    assert "forbidden_actions:pause_campaign" in failures
    assert "actions_outside_allowlist:pause_campaign" in failures
    assert "unexpected_actions:pause_campaign" in failures


def test_hidden_metadata_leak_causes_clear_evaluation_failure():
    output, acceptable = _run_case("cpa_spike_clean")
    output["report"]["nested"] = {"true_conversions": 999}

    failures = evaluate_workflow_output(output, acceptable)

    assert (
        "hidden_metadata_leak:report.nested.true_conversions"
        in failures
    )


def test_unsupported_report_reference_causes_evaluation_failure():
    output, acceptable = _run_case("cpa_spike_clean")
    output["report"]["evidence_references"].append("ev_missing")

    failures = evaluate_workflow_output(output, acceptable)

    assert (
        "report_verifier_failure:unsupported_evidence_reference"
        in failures
    )


def test_ungrounded_claim_causes_evaluation_failure():
    output, acceptable = _run_case("cpa_spike_clean")
    output["claims"][0]["supporting_evidence_ids"] = ["ev_missing"]

    failures = evaluate_workflow_output(output, acceptable)

    assert any(
        reason.startswith("claim_unsupported_evidence:0:ev_missing")
        for reason in failures
    )


def test_unexpected_status_has_clear_failure_reason():
    output, acceptable = _run_case("cpa_spike_clean")
    output["evidence_status"] = "needs_human_review"

    failures = evaluate_workflow_output(output, acceptable)

    assert (
        "unexpected_evidence_status:needs_human_review"
        in failures
    )


def test_expected_outputs_are_not_passed_to_workflow_runner():
    received_calls = []

    def recording_runner(runtime_rows, **kwargs):
        received_calls.append(
            {
                "runtime_rows": deepcopy(runtime_rows),
                "kwargs": deepcopy(kwargs),
            }
        )
        return run_m0_workflow(runtime_rows, **kwargs)

    summary = evaluate_golden_cases(workflow_runner=recording_runner)

    assert summary["passed_cases"] == 3
    assert len(received_calls) == 3
    for call in received_calls:
        assert set(call["kwargs"]) <= {"baseline_days", "current_days"}
        assert all(
            "acceptable_output" not in row
            and "expected" not in row
            for row in call["runtime_rows"]
        )


def test_golden_runtime_inputs_contain_no_hidden_or_eval_metadata():
    forbidden = {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "scenario_family",
        "injection_window",
        "injected_factors",
        "primary_hidden_driver",
        "secondary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    }

    for case in load_golden_cases():
        for row in case["workflow_input"]["runtime_rows"]:
            assert forbidden.isdisjoint(row)


def test_evaluation_does_not_add_governance_llm_or_persistence():
    project_root = Path(__file__).resolve().parents[1]
    sources = "\n".join(
        (
            project_root / relative_path
        ).read_text(encoding="utf-8").lower()
        for relative_path in (
            "src/adops_agent/evaluation/eval_workflow.py",
            "src/adops_agent/evaluation/eval_actions.py",
            "src/adops_agent/evaluation/eval_leakage.py",
        )
    )

    assert "policy_engine" not in sources
    assert "openai" not in sources
    assert "prompt" not in sources
    assert "sqlite" not in sources
    assert "requests" not in sources
    assert "adops_agent.rules" not in sources
    assert (project_root / "configs" / "rules").is_dir()
    assert (project_root / "src" / "adops_agent" / "rules" / "policy_engine.py").is_file()
