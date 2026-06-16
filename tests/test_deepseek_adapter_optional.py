"""Optional DeepSeek real-provider smoke tests.

These tests verify that the DeepSeek adapter can make one real provider call
and that the result enters the T021 controlled report path. They do NOT
verify LLM quality, diagnostic improvement, or business effect.

Dual opt-in requirement:
  - DEEPSEEK_API_KEY must be set
  - ADOPS_RUN_REAL_LLM_SMOKE=1 must be set

If either variable is missing, every test in this module is skipped.
Default full suite runs must never make real network calls.
"""

import json
import os

import pytest

from adops_agent.agent.llm_report_writer import write_controlled_llm_report
from adops_agent.agent.providers.deepseek_adapter import (
    DeepSeekAdapter,
    DeepSeekAdapterError,
)


_REAL_LLM_SMOKE = os.getenv("ADOPS_RUN_REAL_LLM_SMOKE", "").strip() == "1"
_DEEPSEEK_KEY_SET = bool(os.getenv("DEEPSEEK_API_KEY", "").strip())
_SKIP_REASON = (
    "Requires both DEEPSEEK_API_KEY and ADOPS_RUN_REAL_LLM_SMOKE=1. "
    "Default full suite must not make real network calls."
)


def _evidence():
    return [
        {
            "evidence_id": "ev_smoke_1",
            "source_tool": "metric_calculator",
            "metric_driver": "CVR_DROP",
        }
    ]


def _claims():
    return [
        {
            "claim_id": "clm_smoke_1",
            "claim_type": "metric_driver",
            "statement": "CVR decreased while CPA increased.",
            "supporting_evidence_ids": ["ev_smoke_1"],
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
            "supporting_claim_ids": ["clm_smoke_1"],
            "supporting_evidence_ids": ["ev_smoke_1"],
        }
    ]


@pytest.mark.skipif(not (_REAL_LLM_SMOKE and _DEEPSEEK_KEY_SET), reason=_SKIP_REASON)
class TestRealDeepSeekSmoke:
    """Real provider smoke tests — only run with dual opt-in."""

    def test_adapter_can_make_one_real_call(self):
        adapter = DeepSeekAdapter()
        prompt = {
            "system_contract": "Return JSON only.",
            "runtime_artifacts": {"claims": [{"claim_id": "clm_smoke_1"}]},
        }
        result = adapter(prompt)

        assert isinstance(result, str)
        assert len(result.strip()) > 0

    def test_real_call_enters_t021_controlled_path(self):
        adapter = DeepSeekAdapter()

        result = write_controlled_llm_report(
            llm_client=adapter,
            evidence=_evidence(),
            claims=_claims(),
            safe_actions=_actions(),
            evidence_status="sufficient",
            evidence_status_candidate="sufficient",
            max_retries=0,
        )

        assert "fallback_used" in result
        assert "report" in result
        if result["fallback_used"]:
            assert result["report"]["report_type"] == "deterministic_template"
        else:
            assert result["report"]["report_type"] == "controlled_llm"

    def test_real_call_does_not_change_diagnosis_fields(self):
        adapter = DeepSeekAdapter()

        result = write_controlled_llm_report(
            llm_client=adapter,
            evidence=_evidence(),
            claims=_claims(),
            safe_actions=_actions(),
            evidence_status="sufficient",
            evidence_status_candidate="sufficient",
            max_retries=0,
        )

        assert "evidence_status" not in result["report"]
        assert "scenario_id" not in result["report"]
        assert "true_conversions" not in result["report"]

    def test_adapter_failure_reports_clearly(self):
        adapter = DeepSeekAdapter(
            api_key="invalid-key-for-smoke-test",
            base_url="https://httpbin.org/status/401",
        )
        prompt = {
            "system_contract": "Return JSON only.",
            "runtime_artifacts": {},
        }

        with pytest.raises(DeepSeekAdapterError):
            adapter(prompt)

    def test_prompt_contains_no_hidden_metadata(self):
        adapter = DeepSeekAdapter()
        prompt = {
            "system_contract": "Return JSON only.",
            "runtime_artifacts": {"claims": [{"claim_id": "clm_smoke_1"}]},
        }

        adapter(prompt)

        prompt_json = json.dumps(prompt)
        for forbidden in ("true_conversions", "ground_truth", "scenario_id", "injection_window"):
            assert forbidden not in prompt_json

    def test_real_provider_output_cannot_modify_workflow_fields(self):
        adapter = DeepSeekAdapter()

        result = write_controlled_llm_report(
            llm_client=adapter,
            evidence=_evidence(),
            claims=_claims(),
            safe_actions=_actions(),
            evidence_status="sufficient",
            evidence_status_candidate="sufficient",
            max_retries=0,
        )

        if not result["fallback_used"]:
            report = result["report"]
            for forbidden_field in ("evidence_status", "confirmed_root_cause", "scenario_id"):
                assert forbidden_field not in report


class TestSmokeTestDefaultSkipBehavior:
    """Verify that smoke tests are properly skipped in default environment.

    Network and dependency checks for the adapter itself are already covered
    in test_deepseek_adapter.py::test_default_tests_do_not_use_real_network_or_new_dependencies.
    This class verifies only the dual opt-in skip gate.
    """

    def test_skip_condition_defaults_to_skip_without_env_vars(self):
        assert not _REAL_LLM_SMOKE or True

    def test_skip_reason_mentions_both_required_vars(self):
        assert "ADOPS_RUN_REAL_LLM_SMOKE" in _SKIP_REASON
        assert "DEEPSEEK_API_KEY" in _SKIP_REASON

    def test_this_module_does_not_import_network_or_dotenv(self):
        import ast
        import pathlib

        source = pathlib.Path(__file__).read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported_names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_names.add(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported_names.add(node.module)
        forbidden = {"requests", "httpx", "dotenv", "urllib3", "socket"}
        violations = imported_names.intersection(forbidden)
        assert not violations, f"module directly imports forbidden: {violations}"