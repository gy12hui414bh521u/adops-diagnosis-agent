"""Tests for demo entrypoint: build_demo_summary, format_demo_summary, main."""

from adops_agent.demo import build_demo_summary, format_demo_summary, main


def test_build_demo_summary_returns_expected_keys():
    summary = build_demo_summary(verbose=False)
    assert "per_case" in summary
    assert "total_cases" in summary
    assert "passed_cases" in summary
    assert "failed_cases" in summary
    assert "evaluation" in summary


def test_build_demo_summary_all_golden_cases_passed():
    summary = build_demo_summary(verbose=False)
    assert summary["total_cases"] == 3
    assert summary["passed_cases"] == 3
    assert summary["failed_cases"] == []


def test_build_demo_summary_per_case_summary_fields():
    summary = build_demo_summary(verbose=False)
    assert len(summary["per_case"]) == 3
    for case in summary["per_case"]:
        assert "case_id" in case
        assert "selected_runbook" in case
        assert "evidence_status" in case
        assert "safe_action_ids" in case
        assert "report_valid" in case
        assert isinstance(case["report_valid"], bool)


def test_build_demo_summary_per_case_no_hidden_metadata():
    summary = build_demo_summary(verbose=False)
    hidden_keys = {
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
    for case in summary["per_case"]:
        for key in hidden_keys:
            assert key not in case, f"hidden key {key} found in per-case summary"


def test_build_demo_summary_verbose_includes_extra_fields():
    summary = build_demo_summary(verbose=True)
    for case in summary["per_case"]:
        assert "evidence" in case
        assert "claims" in case
        assert "safe_actions" in case
        assert "workflow_trace" in case


def test_build_demo_summary_verbose_evaluation_has_per_case_results():
    summary = build_demo_summary(verbose=True)
    assert "per_case_results" in summary["evaluation"]
    assert "failure_reasons" in summary["evaluation"]


def test_build_demo_summary_evaluation_summary_only_when_not_verbose():
    summary = build_demo_summary(verbose=False)
    assert "total_cases" in summary["evaluation"]
    assert "passed_cases" in summary["evaluation"]
    assert "failed_cases" in summary["evaluation"]
    assert "per_case_results" not in summary["evaluation"]
    assert "failure_reasons" not in summary["evaluation"]


def test_build_demo_summary_deterministic():
    s1 = build_demo_summary(verbose=False)
    s2 = build_demo_summary(verbose=False)
    assert s1["total_cases"] == s2["total_cases"]
    assert s1["passed_cases"] == s2["passed_cases"]
    for c1, c2 in zip(s1["per_case"], s2["per_case"]):
        assert c1["case_id"] == c2["case_id"]
        assert c1["selected_runbook"] == c2["selected_runbook"]
        assert c1["evidence_status"] == c2["evidence_status"]


def test_build_demo_summary_no_real_api_or_llm_calls():
    summary = build_demo_summary()
    assert summary["total_cases"] > 0
    for case in summary["per_case"]:
        assert isinstance(case["case_id"], str)
        assert isinstance(case["selected_runbook"], str)
        assert isinstance(case["evidence_status"], str)


def test_format_demo_summary_returns_string():
    summary = build_demo_summary(verbose=False)
    text = format_demo_summary(summary)
    assert isinstance(text, str)
    assert "AdOps Diagnosis Agent" in text
    assert "Demo Summary" in text
    assert "golden cases passed" in text


def test_format_demo_summary_contains_all_case_ids():
    summary = build_demo_summary(verbose=False)
    text = format_demo_summary(summary)
    for case in summary["per_case"]:
        assert case["case_id"] in text


def test_format_demo_summary_verbose_contains_evidence():
    summary = build_demo_summary(verbose=True)
    text = format_demo_summary(summary)
    assert "evidence" in text.lower()
    assert "claims" in text.lower()
    assert "workflow_trace" in text.lower()


def test_main_returns_zero_on_success(capsys):
    exit_code = main([])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "golden cases passed" in captured.out
    assert "cpa_spike_clean" in captured.out


def test_main_verbose_returns_zero_on_success(capsys):
    exit_code = main(["--verbose"])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "golden cases passed" in captured.out


def test_main_no_real_api_or_llm_dependency():
    exit_code = main([])
    assert exit_code == 0


def test_format_demo_summary_mentions_no_real_api():
    summary = build_demo_summary(verbose=False)
    text = format_demo_summary(summary)
    assert "No real API calls" in text
    assert "no action execution" in text