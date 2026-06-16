"""Tests for demo entrypoint: build_demo_summary, format_demo_summary, main,
and --llm-report with fake LLM clients."""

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


def _make_fake_llm_client_success():
    """Return a fake LLM client that produces a T021-compatible report.

    The client works by running the real deterministic report writer for
    the first golden case, then constructing a minimal controlled-LLM
    report that passes schema validation, source consistency, and
    Report Verifier by reusing the exact same field values from the
    deterministic report.
    """
    from copy import deepcopy

    from adops_agent.agent.report_writer import write_report
    from adops_agent.agent.schemas import REPORT_ID, REPORT_TYPE

    first_output = _get_first_case_workflow_output()
    deterministic_report = write_report(
        evidence=first_output["evidence"],
        claims=first_output["claims"],
        safe_actions=first_output["safe_actions"],
        runbook_trace=first_output.get("runbook_trace", []),
        evidence_status_candidate=first_output.get("evidence_gate", {}).get(
            "evidence_status_candidate"
        ),
    )

    llm_report = {
        "report_id": REPORT_ID,
        "report_type": REPORT_TYPE,
        "summary": deterministic_report["summary"],
        "claim_sections": deepcopy(deterministic_report["claim_sections"]),
        "action_sections": deepcopy(deterministic_report["action_sections"]),
        "evidence_references": list(
            deterministic_report["evidence_references"]
        ),
        "runbook_trace": deepcopy(deterministic_report["runbook_trace"]),
        "evidence_status_candidate": deepcopy(
            deterministic_report.get("evidence_status_candidate")
        ),
        "boundary_note": deterministic_report["boundary_note"],
    }

    def client(prompt):
        return deepcopy(llm_report)

    return client


def _make_fake_llm_client_failure():
    """Return a fake LLM client that raises an error."""
    from adops_agent.agent.providers.deepseek_adapter import DeepSeekAdapterError

    def client(prompt):
        raise DeepSeekAdapterError("fake provider error for testing")

    return client


def _make_fake_llm_client_bad_schema():
    """Return a fake LLM client that returns an invalid schema."""
    def client(prompt):
        return {"invalid_key": "not a valid report"}

    return client


def _get_first_case_workflow_output():
    """Get the workflow output for the first golden case."""
    from copy import deepcopy
    from adops_agent.evaluation.eval_workflow import load_golden_cases
    from adops_agent.workflow import run_m0_workflow

    cases = load_golden_cases()
    workflow_input = deepcopy(cases[0]["workflow_input"])
    runtime_rows = workflow_input.pop("runtime_rows")
    return run_m0_workflow(runtime_rows, **workflow_input)


def test_llm_report_summary_present_when_requested():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_success
    )
    assert "llm_report_result" in summary
    assert summary["llm_report_result"]["attempted"] is True


def test_llm_report_not_present_by_default():
    summary = build_demo_summary(verbose=False)
    assert "llm_report_result" not in summary


def test_llm_report_success_does_not_use_fallback():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_success
    )
    assert summary["llm_report_result"]["fallback_used"] is False
    assert summary["llm_report_result"]["fallback_reason"] is None


def test_llm_report_failure_uses_fallback():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_failure
    )
    assert summary["llm_report_result"]["fallback_used"] is True
    assert summary["llm_report_result"]["fallback_reason"] is not None
    assert "fallback" in summary["llm_report_result"]["fallback_reason"].lower()


def test_llm_report_bad_schema_uses_fallback():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_bad_schema
    )
    assert summary["llm_report_result"]["fallback_used"] is True
    assert summary["llm_report_result"]["fallback_reason"] is not None


def test_llm_report_does_not_change_workflow_fields():
    summary_no_llm = build_demo_summary(verbose=False)
    summary_with_llm = build_demo_summary(
        verbose=False, llm_report=True,
        llm_client_factory=_make_fake_llm_client_success,
    )
    for c_no, c_llm in zip(
        summary_no_llm["per_case"], summary_with_llm["per_case"]
    ):
        assert c_no["case_id"] == c_llm["case_id"]
        assert c_no["selected_runbook"] == c_llm["selected_runbook"]
        assert c_no["evidence_status"] == c_llm["evidence_status"]
        assert c_no["safe_action_ids"] == c_llm["safe_action_ids"]
        assert c_no["report_valid"] == c_llm["report_valid"]


def test_llm_report_no_hidden_metadata_in_result():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_success
    )
    hidden_keys = {
        "true_conversions", "ground_truth", "scenario_id",
        "injection_window", "acceptable_outputs", "data_tier",
    }
    if "report" in summary["llm_report_result"]:
        report_text = str(summary["llm_report_result"]["report"])
        for key in hidden_keys:
            assert key not in report_text


def test_format_demo_summary_with_llm_report_success():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_success
    )
    text = format_demo_summary(summary)
    assert "LLM Report Rendering" in text
    assert "Fallback used   : False" in text


def test_format_demo_summary_with_llm_report_fallback():
    summary = build_demo_summary(
        llm_report=True, llm_client_factory=_make_fake_llm_client_failure
    )
    text = format_demo_summary(summary)
    assert "LLM Report Rendering" in text
    assert "Fallback used   : True" in text


def test_format_demo_summary_with_llm_report_not_in_default():
    summary = build_demo_summary(verbose=False)
    text = format_demo_summary(summary)
    assert "LLM Report Rendering" not in text
    assert "No real API calls" in text


def test_main_llm_report_flag_without_key_prints_warning(capsys, monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    exit_code = main(["--llm-report"])
    assert exit_code == 0
    captured = capsys.readouterr()
    assert "golden cases passed" in captured.out
    assert "DEEPSEEK_API_KEY is not set" in captured.err


def test_llm_report_default_demo_never_calls_provider():
    summary = build_demo_summary(verbose=False)
    assert "llm_report_result" not in summary
    assert summary["passed_cases"] == 3