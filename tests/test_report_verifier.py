"""Tests for mechanical report verification."""

from copy import deepcopy

import pytest

from adops_agent.agent.report_verifier import verify_report


def _evidence():
    return [
        {
            "evidence_id": "ev_metric_driver_cvr_drop",
            "source_tool": "metric_driver_analyzer",
        }
    ]


def _claims():
    return [
        {
            "claim_id": "clm_cpa_driver_cvr_drop",
            "claim_type": "metric_driver",
            "statement": "CPA increase can be explained by CVR decrease.",
            "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
            "allowed_in_report": True,
        }
    ]


def _actions():
    return [
        {
            "action_id": "extend_observation_window",
            "description": "Collect more runtime data.",
            "supporting_claim_ids": ["clm_cpa_driver_cvr_drop"],
            "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
        }
    ]


def _report():
    return {
        "report_id": "rpt_deterministic_template_v1",
        "summary": "CPA increase can be explained by CVR decrease.",
        "claim_sections": deepcopy(_claims()),
        "action_sections": deepcopy(_actions()),
        "evidence_references": ["ev_metric_driver_cvr_drop"],
        "evidence_status_candidate": "sufficient",
        "boundary_note": "Candidate status remains non-final.",
    }


def _codes(result):
    return [error["code"] for error in result["errors"]]


def test_verifier_accepts_legal_report_and_tracks_all_reference_types():
    result = verify_report(
        _report(),
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result == {
        "valid": True,
        "errors": [],
        "checked_evidence_ids": ["ev_metric_driver_cvr_drop"],
        "checked_claim_ids": ["clm_cpa_driver_cvr_drop"],
        "checked_action_ids": ["extend_observation_window"],
    }


def test_verifier_rejects_unknown_evidence_reference():
    report = _report()
    report["evidence_references"].append("ev_missing")

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "unsupported_evidence_reference" in _codes(result)


def test_verifier_rejects_unknown_action_reference():
    report = _report()
    report["action_sections"][0]["action_id"] = "invented_action"

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "unsupported_action_reference" in _codes(result)


def test_verifier_rejects_unknown_claim_reference():
    report = _report()
    report["claim_sections"][0]["claim_id"] = "clm_missing"

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "unsupported_claim_reference" in _codes(result)


@pytest.mark.parametrize(
    "forbidden_text",
    [
        "This is the confirmed root cause.",
        "Tracking confirmed broken.",
        "The device caused the decline.",
    ],
)
def test_verifier_rejects_forbidden_causal_language(forbidden_text):
    report = _report()
    report["summary"] = forbidden_text

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "forbidden_causal_language" in _codes(result)


@pytest.mark.parametrize(
    "action_id",
    [
        "pause_campaign",
        "increase_budget",
        "decrease_budget",
        "change_bid",
    ],
)
def test_verifier_rejects_dangerous_actions(action_id):
    report = _report()
    report["action_sections"][0]["action_id"] = action_id

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "forbidden_action" in _codes(result)


def test_verifier_rejects_dangerous_action_language():
    report = _report()
    report["summary"] = "Increase budget after this diagnosis."

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "forbidden_action" in _codes(result)


def test_verifier_rejects_final_evidence_status_but_allows_candidate():
    valid_result = verify_report(
        _report(),
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )
    report = _report()
    report["evidence_status"] = "sufficient"
    invalid_result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert valid_result["valid"] is True
    assert invalid_result["valid"] is False
    assert "final_evidence_status" in _codes(invalid_result)


def test_verifier_rejects_final_evidence_status_in_free_text():
    report = _report()
    report["summary"] = "Final evidence status is sufficient."

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "final_evidence_status" in _codes(result)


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
def test_verifier_rejects_hidden_or_eval_metadata(forbidden_field):
    report = _report()
    report["nested"] = {forbidden_field: "hidden"}

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "hidden_metadata" in _codes(result)


def test_verifier_rejects_hidden_metadata_named_in_free_text():
    report = _report()
    report["summary"] = "The scenario_id is evaluation-case-1."

    result = verify_report(
        report,
        evidence=_evidence(),
        claims=_claims(),
        safe_actions=_actions(),
    )

    assert result["valid"] is False
    assert "hidden_metadata" in _codes(result)


def test_verifier_does_not_modify_inputs_or_make_diagnostic_decisions():
    report = _report()
    evidence = _evidence()
    claims = _claims()
    actions = _actions()
    original = deepcopy((report, evidence, claims, actions))

    result = verify_report(
        report,
        evidence=evidence,
        claims=claims,
        safe_actions=actions,
    )

    assert (report, evidence, claims, actions) == original
    assert set(result) == {
        "valid",
        "errors",
        "checked_evidence_ids",
        "checked_claim_ids",
        "checked_action_ids",
    }
