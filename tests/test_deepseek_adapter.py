"""Mock-only tests for the optional DeepSeek-compatible adapter."""

from copy import deepcopy
import json
from pathlib import Path

import pytest

from adops_agent.agent.llm_report_writer import write_controlled_llm_report
from adops_agent.agent.providers.deepseek_adapter import (
    DeepSeekAdapter,
    DeepSeekAdapterError,
)
from adops_agent.agent.report_writer import write_report


class FakeTransport:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.calls = []

    def __call__(self, url, headers, body, timeout):
        self.calls.append(
            {
                "url": url,
                "headers": deepcopy(headers),
                "body": bytes(body),
                "timeout": timeout,
            }
        )
        if self.error is not None:
            raise self.error
        return deepcopy(self.response)


def _prompt():
    return {
        "system_contract": "Return JSON only.",
        "runtime_artifacts": {"claims": [{"claim_id": "clm_1"}]},
    }


def _evidence():
    return [
        {
            "evidence_id": "ev_1",
            "source_tool": "metric_driver_analyzer",
            "metric_driver": "CVR_DROP",
        }
    ]


def _claims():
    return [
        {
            "claim_id": "clm_1",
            "claim_type": "metric_driver",
            "statement": "CPA increased while CVR decreased.",
            "supporting_evidence_ids": ["ev_1"],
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
            "supporting_claim_ids": ["clm_1"],
            "supporting_evidence_ids": ["ev_1"],
        }
    ]


def _legal_provider_content():
    report = write_report(
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        evidence_status_candidate="sufficient",
    )
    report["report_id"] = "rpt_controlled_llm_v1"
    report["report_type"] = "controlled_llm"
    return json.dumps(report)


def _provider_response(content=None):
    return {
        "choices": [
            {
                "message": {
                    "content": content or _legal_provider_content(),
                }
            }
        ]
    }


def test_missing_api_key_fails_before_transport(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    transport = FakeTransport(_provider_response())

    with pytest.raises(DeepSeekAdapterError, match="API key is required"):
        DeepSeekAdapter(transport=transport)

    assert transport.calls == []


def test_request_construction_uses_configurable_values():
    transport = FakeTransport(_provider_response("report-json"))
    adapter = DeepSeekAdapter(
        api_key="test-key",
        base_url="https://provider.example/v1/",
        model="deepseek-test",
        timeout=7.5,
        transport=transport,
    )
    prompt = _prompt()

    result = adapter(prompt)

    assert result == "report-json"
    assert prompt == _prompt()
    assert len(transport.calls) == 1
    call = transport.calls[0]
    assert call["url"] == "https://provider.example/v1/chat/completions"
    assert call["headers"] == {
        "Authorization": "Bearer test-key",
        "Content-Type": "application/json",
    }
    assert call["timeout"] == 7.5
    body = json.loads(call["body"])
    assert body["model"] == "deepseek-test"
    assert body["response_format"] == {"type": "json_object"}
    assert body["stream"] is False
    assert body["temperature"] == 0
    assert json.loads(body["messages"][0]["content"]) == prompt


def test_environment_configuration_is_optional_and_explicit(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "env-key")
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://env.example")
    monkeypatch.setenv("DEEPSEEK_MODEL", "env-model")
    transport = FakeTransport(_provider_response("ok"))

    adapter = DeepSeekAdapter(transport=transport)

    assert adapter(_prompt()) == "ok"
    assert transport.calls[0]["url"] == (
        "https://env.example/chat/completions"
    )
    assert json.loads(transport.calls[0]["body"])["model"] == "env-model"


def test_mocked_success_response_returns_only_content():
    transport = FakeTransport(
        json.dumps(_provider_response('{"report_id":"example"}')).encode()
    )
    adapter = DeepSeekAdapter(api_key="test-key", transport=transport)

    assert adapter(_prompt()) == '{"report_id":"example"}'


@pytest.mark.parametrize(
    "response, message",
    [
        ({"error": {"message": "rate limited"}}, "rate limited"),
        ({"choices": []}, "at least one choice"),
        ({"choices": [{}]}, "message object"),
        (
            {"choices": [{"message": {"content": ""}}]},
            "non-empty string",
        ),
        ("not-json", "not valid JSON"),
    ],
)
def test_provider_and_malformed_responses_fail_safely(response, message):
    adapter = DeepSeekAdapter(
        api_key="test-key",
        transport=FakeTransport(response),
    )

    with pytest.raises(DeepSeekAdapterError, match=message):
        adapter(_prompt())


def test_transport_error_is_wrapped_for_controlled_fallback():
    adapter = DeepSeekAdapter(
        api_key="test-key",
        transport=FakeTransport(error=RuntimeError("offline")),
    )

    with pytest.raises(DeepSeekAdapterError, match="transport failed"):
        adapter(_prompt())


def test_adapter_is_callable_and_remains_behind_t021_safety_chain():
    transport = FakeTransport(_provider_response())
    adapter = DeepSeekAdapter(api_key="test-key", transport=transport)

    result = write_controlled_llm_report(
        llm_client=adapter,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        evidence_status="sufficient",
        evidence_status_candidate="sufficient",
        max_retries=0,
    )

    assert callable(adapter)
    assert result["fallback_used"] is False
    assert result["report"]["summary"] == _claims()[0]["statement"]
    assert "evidence_status" not in result["report"]
    assert result["report"]["claim_sections"][0]["claim_id"] == "clm_1"
    assert result["report"]["action_sections"][0]["action_id"] == (
        "extend_observation_window"
    )


def test_invalid_provider_report_uses_existing_deterministic_fallback():
    transport = FakeTransport(_provider_response('{"invented":"report"}'))
    adapter = DeepSeekAdapter(api_key="test-key", transport=transport)

    result = write_controlled_llm_report(
        llm_client=adapter,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        evidence_status="sufficient",
        evidence_status_candidate="sufficient",
        max_retries=0,
    )

    expected = write_report(
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        evidence_status_candidate="sufficient",
    )
    assert result["fallback_used"] is True
    assert result["report"] == expected


def test_provider_error_uses_existing_deterministic_fallback():
    adapter = DeepSeekAdapter(
        api_key="test-key",
        transport=FakeTransport(
            {"error": {"message": "temporary provider failure"}}
        ),
    )

    result = write_controlled_llm_report(
        llm_client=adapter,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
        evidence_status="sufficient",
        evidence_status_candidate="sufficient",
        max_retries=0,
    )

    assert result["fallback_used"] is True
    assert result["report"]["report_type"] == "deterministic_template"
    assert "temporary provider failure" in result["verifier_errors"][0]


def test_adapter_has_no_hidden_metadata_or_business_decision_logic():
    source = (
        Path(__file__).resolve().parents[1]
        / "src"
        / "adops_agent"
        / "agent"
        / "providers"
        / "deepseek_adapter.py"
    ).read_text(encoding="utf-8").lower()

    for forbidden in (
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "evidence_status =",
        "claim_builder",
        "action_selector",
        "anomaly_detector",
    ):
        assert forbidden not in source


def test_default_tests_do_not_use_real_network_or_new_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    test_source = Path(__file__).read_text(encoding="utf-8").lower()
    pyproject = (project_root / "pyproject.toml").read_text(encoding="utf-8")

    assert ("url" + "open(") not in test_source
    for dependency in ("openai", "httpx", "requests"):
        assert dependency not in pyproject.lower()
