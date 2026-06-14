"""Tests for deterministic report template rendering."""

from copy import deepcopy
from pathlib import Path

import pytest

from adops_agent.agent.report_writer import write_report


def _metric_evidence():
    return {
        "evidence_id": "ev_metric_driver_cvr_drop",
        "source_tool": "metric_driver_analyzer",
        "metric_driver": "CVR_DROP",
        "cpa_change_pct": 0.50,
        "cvr_change_pct": -0.40,
    }


def _metric_claim():
    return {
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


def _data_quality_evidence():
    return {
        "evidence_id": "ev_data_quality_suspicious",
        "source_tool": "data_quality_checker",
        "data_quality_status": "suspicious",
        "candidate_status": "data_quality_blocked",
    }


def _data_quality_claim():
    return {
        "claim_id": "clm_reported_conversion_data_quality_risk",
        "claim_type": "data_quality_risk",
        "statement": (
            "Reported conversions show a data-quality risk, so this signal "
            "should not be used alone to draw optimization conclusions."
        ),
        "supporting_evidence_ids": ["ev_data_quality_suspicious"],
        "template_id": "reported_conversion_data_quality_risk",
        "allowed_in_report": True,
    }


def _safe_action(action_id, description):
    return {
        "action_id": action_id,
        "action_type": "investigation",
        "risk": "low",
        "requires_human_execution": True,
        "description": description,
        "supporting_claim_ids": [
            "clm_reported_conversion_data_quality_risk"
        ],
        "supporting_evidence_ids": ["ev_data_quality_suspicious"],
    }


def _unsupported_claim():
    return {
        "claim_id": "clm_unsupported_pattern",
        "claim_type": "unsupported_pattern",
        "statement": "No supported claim can be generated from the evidence.",
        "supporting_evidence_ids": [],
        "template_id": None,
        "allowed_in_report": False,
        "unsupported_reason": "no claim template matched",
    }


def test_cpa_spike_report_preserves_existing_claim_and_evidence_ids():
    report = write_report(
        evidence=[_metric_evidence()],
        claims=[_metric_claim()],
        safe_actions=[],
        runbook_trace=[{"step": "claim_builder", "status": "completed"}],
        evidence_status_candidate="sufficient",
    )

    assert report["summary"] == _metric_claim()["statement"]
    assert report["claim_sections"][0]["claim_id"] == (
        "clm_cpa_driver_cvr_drop"
    )
    assert report["evidence_references"] == [
        "ev_metric_driver_cvr_drop"
    ]
    assert report["action_sections"] == []
    assert "evidence_status" not in report


def test_data_quality_report_preserves_safe_action_ids():
    actions = [
        _safe_action(
            "check_tracking_setup",
            "Check the reported-conversion tracking setup.",
        ),
        _safe_action(
            "check_conversion_mapping",
            "Check conversion-event definitions and mapping.",
        ),
        {
            **_safe_action(
                "do_not_execute_budget_change",
                "Do not execute a budget change from the current signal.",
            ),
            "action_type": "safety_guard",
            "risk": "safety_guard",
            "requires_human_execution": False,
        },
    ]

    report = write_report(
        evidence=[_data_quality_evidence()],
        claims=[_data_quality_claim()],
        safe_actions=actions,
        evidence_status_candidate="data_quality_blocked",
    )

    assert [section["action_id"] for section in report["action_sections"]] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert "data-quality risk" in report["summary"]
    assert "confirmed" not in str(report).lower()


def test_fallback_report_does_not_turn_unsupported_claim_into_a_conclusion():
    report = write_report(
        evidence=[],
        claims=[_unsupported_claim()],
        safe_actions=[],
        evidence_status_candidate="needs_human_review",
    )

    assert report["summary"].startswith("No supported diagnostic claim")
    assert report["claim_sections"] == [_unsupported_claim()]
    assert report["evidence_status_candidate"] == "needs_human_review"


def test_writer_does_not_mutate_or_add_claims_evidence_or_actions():
    evidence = [_data_quality_evidence()]
    claims = [_data_quality_claim()]
    actions = [
        _safe_action(
            "check_tracking_setup",
            "Check the reported-conversion tracking setup.",
        )
    ]
    original = deepcopy((evidence, claims, actions))

    report = write_report(
        evidence=evidence,
        claims=claims,
        safe_actions=actions,
    )

    assert (evidence, claims, actions) == original
    assert len(report["claim_sections"]) == len(claims)
    assert len(report["action_sections"]) == len(actions)
    assert report["evidence_references"] == [
        record["evidence_id"] for record in evidence
    ]


def test_writer_rejects_claim_or_action_references_missing_from_inputs():
    bad_claim = _metric_claim()
    bad_claim["supporting_evidence_ids"] = ["ev_missing"]

    with pytest.raises(
        ValueError,
        match="unsupported_evidence_reference",
    ):
        write_report(
            evidence=[_metric_evidence()],
            claims=[bad_claim],
            safe_actions=[],
        )

    with pytest.raises(ValueError, match="unsupported_claim_reference"):
        write_report(
            evidence=[_data_quality_evidence()],
            claims=[_data_quality_claim()],
            safe_actions=[
                {
                    **_safe_action(
                        "check_tracking_setup",
                        "Check tracking.",
                    ),
                    "supporting_claim_ids": ["clm_missing"],
                }
            ],
        )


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
def test_writer_rejects_hidden_or_eval_metadata(forbidden_field):
    evidence = _metric_evidence()
    evidence["nested"] = {forbidden_field: "hidden"}

    with pytest.raises(ValueError, match=forbidden_field):
        write_report(
            evidence=[evidence],
            claims=[_metric_claim()],
            safe_actions=[],
        )


def test_writer_is_deterministic_and_has_no_llm_or_prompt_dependency():
    inputs = {
        "evidence": [_metric_evidence()],
        "claims": [_metric_claim()],
        "safe_actions": [],
        "evidence_status_candidate": "sufficient",
    }

    assert write_report(**inputs) == write_report(**inputs)

    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "agent"
        / "report_writer.py"
    ).read_text(encoding="utf-8").lower()
    assert "openai" not in source
    assert "prompt" not in source
    assert "llm" not in source
