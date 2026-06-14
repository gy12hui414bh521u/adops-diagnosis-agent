"""Tests for conservative fallback orchestration."""

from pathlib import Path

import pytest

from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS
from adops_agent.runbooks.fallback import run_fallback


def _unknown_evidence(**overrides):
    record = {
        "evidence_id": "ev_unknown_signal",
        "source_tool": "unknown_runtime_tool",
        "signal": "unknown",
    }
    record.update(overrides)
    return record


def _low_sample_evidence():
    return {
        "evidence_id": "ev_alert_low_sample",
        "source_tool": "anomaly_detector",
        "alert_type": None,
        "sample_size_status": "low",
    }


def _unsupported_claim():
    return {
        "claim_id": "clm_unsupported_pattern",
        "claim_type": "unsupported_pattern",
        "statement": "No supported claim can be generated from the evidence.",
        "supporting_evidence_ids": [],
        "template_id": None,
        "allowed_in_report": False,
        "unsupported_reason": "unknown runtime pattern",
    }


def _contains_key(value, key):
    if isinstance(value, dict):
        return key in value or any(
            _contains_key(nested, key) for nested in value.values()
        )
    if isinstance(value, list):
        return any(_contains_key(item, key) for item in value)
    return False


def test_unknown_evidence_safely_degrades_without_inventing_claim():
    result = run_fallback([_unknown_evidence()])

    assert result["runbook_id"] == "fallback"
    assert result["evidence_status_candidate"] == "needs_human_review"
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert result["claims"][0]["allowed_in_report"] is False
    assert [action["action_id"] for action in result["safe_actions"]] == [
        "extend_observation_window"
    ]


def test_low_sample_returns_insufficient_data_candidate():
    result = run_fallback([_low_sample_evidence()])

    assert result["evidence_status_candidate"] == "insufficient_data"
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert [action["action_id"] for action in result["safe_actions"]] == [
        "extend_observation_window"
    ]


def test_supplied_unsupported_claim_is_preserved():
    claim = _unsupported_claim()

    result = run_fallback([_unknown_evidence()], [claim])

    assert result["claims"] == [claim]
    assert result["unsupported_reason"] == "unknown runtime pattern"
    assert result["runbook_trace"][1] == {
        "step": "claim_builder",
        "status": "input_provided",
    }


def test_fallback_actions_are_allowlisted_recommendations_only():
    result = run_fallback([_unknown_evidence()])

    assert result["safe_actions"]
    assert {
        action["action_id"] for action in result["safe_actions"]
    } <= APPROVED_ACTION_IDS
    assert not _contains_key(result, "evidence_status")
    assert not _contains_key(result, "execution_result")


def test_empty_unknown_input_still_returns_clear_safe_degradation():
    result = run_fallback()

    assert result["evidence"] == []
    assert result["claims"][0]["claim_type"] == "unsupported_pattern"
    assert result["evidence_status_candidate"] == "needs_human_review"
    assert result["unsupported_reason"]


def test_fallback_trace_has_fixed_existing_component_order():
    result = run_fallback([_unknown_evidence()])

    assert [record["step"] for record in result["runbook_trace"]] == [
        "evidence_store",
        "claim_builder",
        "action_selector",
    ]


@pytest.mark.parametrize(
    "forbidden_field",
    [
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
    ],
)
def test_hidden_or_eval_metadata_is_rejected(forbidden_field):
    evidence = _unknown_evidence(
        nested={"items": [{forbidden_field: "hidden"}]}
    )

    with pytest.raises(ValueError, match=forbidden_field):
        run_fallback([evidence])


def test_fallback_has_no_execution_or_governance_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "runbooks"
        / "fallback.py"
    ).read_text(encoding="utf-8").lower()

    assert "requests" not in source
    assert "http" not in source
    assert "execute(" not in source
    assert "llm" not in source
    assert "planner" not in source
    assert "policyengine" not in source
    assert "evidencegate" not in source
