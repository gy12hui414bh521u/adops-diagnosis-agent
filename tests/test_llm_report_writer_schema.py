"""Mock-only tests for the controlled LLM report writer."""

from copy import deepcopy
import json
from pathlib import Path

from adops_agent.agent.llm_report_writer import write_controlled_llm_report
from adops_agent.agent.report_writer import write_report


def _evidence():
    return [
        {
            "evidence_id": "ev_metric_driver_cvr_drop",
            "source_tool": "metric_driver_analyzer",
            "metric_driver": "CVR_DROP",
            "cpa_change_pct": 0.5,
            "cvr_change_pct": -0.4,
        }
    ]


def _claims():
    return [
        {
            "claim_id": "clm_cpa_driver_cvr_drop",
            "claim_type": "metric_driver",
            "statement": (
                "CPA increased by 50.0%, while CVR decreased by 40.0%. "
                "At the metric level, the CPA increase can be explained by "
                "the CVR decrease."
            ),
            "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
            "template_id": "cpa_driver_cvr_drop",
            "allowed_in_report": True,
        }
    ]


def _actions():
    return [
        {
            "action_id": "extend_observation_window",
            "action_type": "investigation",
            "risk": "low",
            "requires_human_execution": True,
            "description": "Collect more runtime data before acting.",
            "supporting_claim_ids": ["clm_cpa_driver_cvr_drop"],
            "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
        }
    ]


def _trace():
    return [{"step": "claim_builder", "status": "completed"}]


def _deterministic_report():
    return write_report(
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        runbook_trace=_trace(),
        evidence_status_candidate="sufficient",
    )


def _legal_llm_report():
    report = _deterministic_report()
    report["report_id"] = "rpt_controlled_llm_v1"
    report["report_type"] = "controlled_llm"
    return report


class FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, prompt):
        self.calls.append(deepcopy(prompt))
        return deepcopy(self.responses[len(self.calls) - 1])


def _write(client, *, max_retries=1):
    return write_controlled_llm_report(
        llm_client=client,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        runbook_trace=_trace(),
        evidence_status="sufficient",
        evidence_status_candidate="sufficient",
        max_retries=max_retries,
    )


def test_valid_mock_report_passes_schema_and_verifier():
    client = FakeClient([json.dumps(_legal_llm_report())])

    result = _write(client)

    assert result["report"]["report_type"] == "controlled_llm"
    assert result["fallback_used"] is False
    assert result["retry_count"] == 0
    assert result["verifier_errors"] == []
    assert len(client.calls) == 1


def test_malformed_json_retries_then_falls_back():
    client = FakeClient(["not-json", "{still-not-json"])

    result = _write(client)

    assert result["report"] == _deterministic_report()
    assert result["fallback_used"] is True
    assert result["retry_count"] == 1
    assert len(result["verifier_errors"]) == 2
    assert all(
        error.startswith("schema_validation:")
        for error in result["verifier_errors"]
    )
    assert len(client.calls) == 2


def test_malformed_structure_falls_back_without_unbounded_retry():
    client = FakeClient([{"summary": "incomplete"}])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert result["retry_count"] == 0
    assert len(client.calls) == 1
    assert "report is missing fields" in result["verifier_errors"][0]


def test_unsupported_evidence_reference_is_rejected_then_falls_back():
    bad_report = _legal_llm_report()
    bad_report["evidence_references"] = ["ev_missing"]
    client = FakeClient([bad_report])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert result["verifier_errors"] == [
        "unsupported_evidence_reference"
    ]


def test_dangerous_action_is_rejected_then_falls_back():
    bad_report = _legal_llm_report()
    bad_report["action_sections"][0]["action_id"] = "pause_campaign"
    client = FakeClient([bad_report])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert "unsupported_action_reference" in result["verifier_errors"]
    assert "forbidden_action" in result["verifier_errors"]


def test_confirmed_root_cause_is_rejected_then_falls_back():
    bad_report = _legal_llm_report()
    bad_report["summary"] = "This is the confirmed root cause."
    client = FakeClient([bad_report])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert result["verifier_errors"] == ["forbidden_causal_language"]


def test_attempt_to_output_final_evidence_status_is_rejected():
    bad_report = _legal_llm_report()
    bad_report["evidence_status"] = "needs_human_review"
    client = FakeClient([bad_report])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert result["report"] == _deterministic_report()
    assert "evidence_status" not in result["report"]
    assert "unexpected fields: evidence_status" in result[
        "verifier_errors"
    ][0]


def test_retry_can_repair_invalid_first_response():
    invalid = _legal_llm_report()
    invalid["summary"] = "Landing page quality caused the decline."
    client = FakeClient([invalid, _legal_llm_report()])

    result = _write(client)

    assert result["fallback_used"] is False
    assert result["retry_count"] == 1
    assert len(client.calls) == 2
    assert result["verifier_errors"]
    assert client.calls[1]["repair_errors"] == result["verifier_errors"]


def test_llm_cannot_add_or_modify_claim_evidence_action_or_summary():
    bad_report = _legal_llm_report()
    bad_report["claim_sections"].append(
        deepcopy(bad_report["claim_sections"][0])
    )
    client = FakeClient([bad_report])

    result = _write(client, max_retries=0)

    assert result["fallback_used"] is True
    assert result["report"]["claim_sections"] == (
        _deterministic_report()["claim_sections"]
    )
    assert any(
        "claim_sections must exactly match" in error
        for error in result["verifier_errors"]
    )


def test_prompt_contains_only_runtime_artifacts_and_contract_context():
    client = FakeClient([_legal_llm_report()])

    _write(client)

    prompt = client.calls[0]
    assert set(prompt) == {
        "system_contract",
        "output_contract",
        "runtime_artifacts",
        "deterministic_report",
        "repair_errors",
    }
    assert prompt["runtime_artifacts"]["evidence_status"] == "sufficient"
    assert "true_conversions" not in str(prompt)
    assert "ground_truth" not in str(prompt)


def test_no_provider_sdk_api_key_env_or_network_dependency():
    project_root = Path(__file__).resolve().parents[1]
    sources = "\n".join(
        (
            project_root / "src" / "adops_agent" / "agent" / filename
        ).read_text(encoding="utf-8").lower()
        for filename in (
            "llm_report_writer.py",
            "prompts.py",
            "schemas.py",
        )
    )

    for forbidden in (
        "openai",
        "deepseek",
        "anthropic",
        "qwen",
        "api_key",
        "dotenv",
        "os.environ",
        "requests",
        "httpx",
        "urllib",
        "socket",
    ):
        assert forbidden not in sources
