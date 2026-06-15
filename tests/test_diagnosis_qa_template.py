from copy import deepcopy
from pathlib import Path

import pytest

from adops_agent.analyst.analyst_verifier import (
    FORBIDDEN_ACTION_IDS,
    verify_diagnosis_qa_output,
)
from adops_agent.analyst.diagnosis_qa_template import (
    answer_diagnosis_question,
)
from adops_agent.analyst.evidence_selector import select_qa_context


def _metric(metric):
    return {
        "evidence_id": f"ev_metric_{metric}",
        "source_tool": "metric_calculator",
        "metric": metric,
        "baseline_value": 1.0,
        "current_value": 1.5,
        "sample_size": {},
    }


def _driver(driver="CVR_DROP"):
    return {
        "evidence_id": f"ev_metric_driver_{driver.lower()}",
        "source_tool": "metric_driver_analyzer",
        "metric_driver": driver,
        "driver_reason": "A supported metric-level pattern was detected.",
        "cpa_change_pct": 0.5,
        "cpc_change_pct": 0.05,
        "cvr_change_pct": -0.4,
        "supporting_evidence_ids": [
            "ev_metric_cpa",
            "ev_metric_cpc",
            "ev_metric_cvr",
        ],
    }


def _data_quality(status="suspicious"):
    return {
        "evidence_id": f"ev_data_quality_{status}",
        "source_tool": "data_quality_checker",
        "data_quality_status": status,
        "candidate_status": (
            "data_quality_blocked" if status == "suspicious" else None
        ),
        "reason": "Runtime-visible data-quality check result.",
        "supporting_evidence_ids": ["ev_metric_cpa"],
        "sample_size": {},
    }


def _safe_action(action_id, evidence_ids):
    return {
        "action_id": action_id,
        "action_type": "investigation",
        "risk": "low",
        "requires_human_execution": True,
        "description": "Existing safe recommendation.",
        "supporting_claim_ids": [],
        "supporting_evidence_ids": list(evidence_ids),
    }


def _input(question, *, evidence=None, claims=None, safe_actions=None):
    return {
        "question": question,
        "evidence": list(
            evidence
            if evidence is not None
            else [
                _metric("cpa"),
                _metric("cpc"),
                _metric("cvr"),
                _driver(),
                _data_quality(),
            ]
        ),
        "claims": list(claims or []),
        "safe_actions": list(safe_actions or []),
        "runbook_trace": [],
        "evidence_status": "supported",
    }


def _assert_verified(output, analyst_input):
    verification = verify_diagnosis_qa_output(
        output,
        analyst_input=analyst_input,
    )
    assert verification == {"passed": True, "errors": [], "warnings": []}


def test_cpa_spike_cvr_driver_question_is_answered_with_evidence():
    analyst_input = _input("Why did CPA increase?")

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "answerable"
    assert output["supporting_evidence_ids"] == [
        "ev_metric_driver_cvr_drop"
    ]
    assert "CVR_DROP" in output["answer"]
    _assert_verified(output, analyst_input)


@pytest.mark.parametrize(
    ("driver", "expected"),
    [
        ("CVR_DROP", "CVR_DROP"),
        ("CPC_INCREASE", "CPC_INCREASE"),
        ("MIXED_DRIVER", "MIXED_DRIVER"),
    ],
)
def test_cpc_cvr_driver_question_uses_existing_driver(driver, expected):
    analyst_input = _input(
        "Is this a CPC increase or CVR decline?",
        evidence=[_metric("cpa"), _metric("cpc"), _metric("cvr"), _driver(driver)],
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "answerable"
    assert expected in output["answer"]
    assert output["supporting_evidence_ids"] == [
        f"ev_metric_driver_{driver.lower()}"
    ]
    _assert_verified(output, analyst_input)


def test_data_quality_risk_question_is_answered_conservatively():
    analyst_input = _input("Is tracking or data quality suspicious?")

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "answerable"
    assert "suspicious" in output["answer"]
    assert "confirm" not in output["answer"].lower()
    assert output["supporting_evidence_ids"] == [
        "ev_data_quality_suspicious"
    ]
    _assert_verified(output, analyst_input)


def test_safe_action_question_only_returns_grounded_input_actions():
    actions = [
        _safe_action(
            "check_tracking_setup",
            ["ev_data_quality_suspicious"],
        ),
        _safe_action("extend_observation_window", ["ev_missing"]),
    ]
    analyst_input = _input(
        "What can I safely do next?",
        safe_actions=actions,
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["related_action_ids"] == ["check_tracking_setup"]
    assert "extend_observation_window" not in output["answer"]
    assert output["supporting_evidence_ids"] == [
        "ev_data_quality_suspicious"
    ]
    _assert_verified(output, analyst_input)


def test_evidence_support_question_lists_only_existing_evidence_ids():
    analyst_input = _input(
        "What evidence supports this?",
        evidence=[_metric("cpa"), _driver()],
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["supporting_evidence_ids"] == [
        "ev_metric_cpa",
        "ev_metric_driver_cvr_drop",
    ]
    assert "ev_missing" not in output["answer"]
    _assert_verified(output, analyst_input)


def test_missing_driver_evidence_returns_unanswerable():
    analyst_input = _input(
        "Why did CPA increase?",
        evidence=[_metric("cpa")],
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "unanswerable"
    assert output["supporting_evidence_ids"] == []
    assert output["related_action_ids"] == []
    _assert_verified(output, analyst_input)


def test_unknown_question_returns_fact_free_unanswerable():
    analyst_input = _input("Which creative should we launch tomorrow?")

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "unanswerable"
    assert output["answer"] in {
        "The available evidence does not answer this question.",
        "Available evidence is insufficient to answer this question.",
    }
    assert output["supporting_evidence_ids"] == []
    _assert_verified(output, analyst_input)


def test_selector_never_promotes_nested_missing_evidence_reference():
    analyst_input = _input(
        "Why did CPA increase?",
        evidence=[_driver()],
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["supporting_evidence_ids"] == [
        "ev_metric_driver_cvr_drop"
    ]
    assert "ev_metric_cpa" not in output["supporting_evidence_ids"]


def test_forbidden_action_is_never_returned():
    analyst_input = _input(
        "What can I safely do next?",
        safe_actions=[
            _safe_action(
                "increase_budget",
                ["ev_data_quality_suspicious"],
            )
        ],
    )

    with pytest.raises(ValueError, match="forbidden action"):
        answer_diagnosis_question(analyst_input)

    assert "increase_budget" in FORBIDDEN_ACTION_IDS


def test_output_contains_no_confirmed_causal_language():
    analyst_input = _input("Why did CPA increase?")

    output = answer_diagnosis_question(analyst_input)
    lowered = output["answer"].lower()

    assert "confirmed root cause" not in lowered
    assert "tracking confirmed broken" not in lowered
    assert "device caused" not in lowered


@pytest.mark.parametrize(
    "hidden_field",
    [
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
    ],
)
def test_hidden_or_eval_metadata_is_rejected(hidden_field):
    evidence = _driver()
    evidence[hidden_field] = "secret"
    analyst_input = _input("Why did CPA increase?", evidence=[evidence])

    with pytest.raises(ValueError, match="hidden or eval-only"):
        answer_diagnosis_question(analyst_input)


def test_answerability_question_is_grounded_when_evidence_exists():
    analyst_input = _input(
        "Can this be answered?",
        evidence=[_metric("cpa")],
    )

    output = answer_diagnosis_question(analyst_input)

    assert output["answerability"] == "answerable"
    assert output["supporting_evidence_ids"] == ["ev_metric_cpa"]
    _assert_verified(output, analyst_input)


def test_results_are_deterministic_and_inputs_are_not_modified():
    analyst_input = _input(
        "What can I safely do next?",
        safe_actions=[
            _safe_action(
                "check_tracking_setup",
                ["ev_data_quality_suspicious"],
            )
        ],
    )
    original = deepcopy(analyst_input)

    first = answer_diagnosis_question(analyst_input)
    second = answer_diagnosis_question(analyst_input)

    assert first == second
    assert analyst_input == original


def test_selector_returns_defensive_copies_only():
    evidence = [_driver()]
    claims = [
        {
            "claim_id": "clm_driver",
            "claim_type": "metric_driver",
            "statement": "Existing metric-level statement.",
        }
    ]
    actions = []

    selected = select_qa_context(
        "Why did CPA increase?",
        evidence=evidence,
        claims=claims,
        safe_actions=actions,
    )
    selected["evidence"][0]["metric_driver"] = "CHANGED"
    selected["claims"][0]["statement"] = "CHANGED"

    assert evidence[0]["metric_driver"] == "CVR_DROP"
    assert claims[0]["statement"] == "Existing metric-level statement."


def test_template_has_no_llm_deepseek_or_system_dependencies():
    root = Path(__file__).parents[1]
    source = "\n".join(
        (
            (
                root
                / "src"
                / "adops_agent"
                / "analyst"
                / "evidence_selector.py"
            ).read_text(encoding="utf-8"),
            (
                root
                / "src"
                / "adops_agent"
                / "analyst"
                / "diagnosis_qa_template.py"
            ).read_text(encoding="utf-8"),
        )
    ).lower()

    assert "deepseek" not in source
    assert "llm" not in source
    assert "adops_agent.workflow" not in source
    assert "evidence_gate" not in source
    assert "policy_engine" not in source
