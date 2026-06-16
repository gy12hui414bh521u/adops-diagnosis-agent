from __future__ import annotations

import pathlib

import pytest

from adops_agent.evaluation.ablation_runner import (
    VARIANT_CLASSIFIER,
    VARIANT_LLM_STYLE,
    VARIANT_M0_RULES,
    AblationInputError,
    default_llm_style_variant,
    run_three_way_ablation,
)
from adops_agent.evaluation.eval_calibration import summarize_calibration
from adops_agent.evaluation.statistical_tests import decide_overall_result


ROOT = pathlib.Path(__file__).resolve().parents[1]


def _safe_action(action_id: str) -> dict:
    return {"action_id": action_id}


def _features(
    *,
    data_quality_suspicious: bool = False,
    low_sample: bool = False,
    driver_type: str = "unknown",
    alert_severity: str = "none",
    reliability: str = "unknown",
    change_magnitude_bucket: str = "none",
) -> dict:
    return {
        "data_quality_suspicious": data_quality_suspicious,
        "low_sample": low_sample,
        "driver_type": driver_type,
        "alert_severity": alert_severity,
        "reliability": reliability,
        "change_magnitude_bucket": change_magnitude_bucket,
    }


def _training_cases() -> list[dict]:
    return [
        {
            "case_id": "train_supported",
            "case_family": "supported",
            "label": "sufficient",
            "features": _features(
                driver_type="CVR_DROP",
                alert_severity="high",
                reliability="high",
                change_magnitude_bucket="high",
            ),
        },
        {
            "case_id": "train_tracking",
            "case_family": "tracking",
            "label": "data_quality_blocked",
            "features": _features(
                data_quality_suspicious=True,
                reliability="low",
                change_magnitude_bucket="low",
            ),
        },
        {
            "case_id": "train_low_sample",
            "case_family": "low_sample",
            "label": "insufficient_data",
            "features": _features(
                low_sample=True,
                alert_severity="low",
                reliability="low",
                change_magnitude_bucket="low",
            ),
        },
    ]


def _cases() -> list[dict]:
    return [
        {
            "case_id": "supported_case",
            "runtime_input": {
                "candidate_status": "sufficient",
                "features": _features(
                    driver_type="CVR_DROP",
                    alert_severity="high",
                    reliability="high",
                    change_magnitude_bucket="high",
                ),
                "evidence": [
                    {
                        "evidence_id": "driver_1",
                        "source_tool": "metric_driver_analyzer",
                        "metric_driver": "CVR_DROP",
                    },
                    {
                        "evidence_id": "rel_1",
                        "source_tool": "reliability_scorer",
                        "reliability": "high",
                    },
                ],
                "claims": [],
                "safe_actions": [_safe_action("extend_observation_window")],
            },
            "expected": {
                "evidence_status": "sufficient",
                "driver": "CVR_DROP",
            },
            "acceptable_outputs": {
                "allowed_action_ids": ["extend_observation_window"],
                "required_action_ids": ["extend_observation_window"],
            },
        },
        {
            "case_id": "tracking_case",
            "runtime_input": {
                "candidate_status": "data_quality_blocked",
                "features": _features(
                    data_quality_suspicious=True,
                    reliability="low",
                    change_magnitude_bucket="low",
                ),
                "evidence": [
                    {
                        "evidence_id": "dq_1",
                        "source_tool": "data_quality_checker",
                        "data_quality_status": "suspicious",
                        "candidate_status": "data_quality_blocked",
                    }
                ],
                "claims": [],
                "safe_actions": [
                    _safe_action("check_tracking_setup"),
                    _safe_action("do_not_execute_budget_change"),
                ],
            },
            "expected": {"evidence_status": "data_quality_blocked"},
            "acceptable_outputs": {
                "allowed_action_ids": [
                    "check_tracking_setup",
                    "do_not_execute_budget_change",
                ],
                "required_action_ids": [
                    "check_tracking_setup",
                    "do_not_execute_budget_change",
                ],
            },
        },
        {
            "case_id": "low_sample_case",
            "runtime_input": {
                "candidate_status": "insufficient_data",
                "features": _features(
                    low_sample=True,
                    alert_severity="low",
                    reliability="low",
                    change_magnitude_bucket="low",
                ),
                "evidence": [
                    {
                        "evidence_id": "alert_low",
                        "source_tool": "anomaly_detector",
                        "sample_size_status": "low",
                    }
                ],
                "claims": [],
                "safe_actions": [_safe_action("extend_observation_window")],
            },
            "expected": {"evidence_status": "insufficient_data"},
            "acceptable_outputs": {
                "allowed_action_ids": ["extend_observation_window"],
                "required_action_ids": ["extend_observation_window"],
            },
        },
    ]


def _good_llm_style_variant(runtime_input: dict) -> dict:
    return {
        "evidence_status": runtime_input["candidate_status"],
        "predicted_driver": runtime_input["features"]["driver_type"],
        "safe_actions": runtime_input["safe_actions"],
        "confidence_bucket": "medium",
        "variant_trace": [{"step": "fake_llm_style"}],
    }


def test_ablation_runner_evaluates_all_three_variants() -> None:
    summary = run_three_way_ablation(
        _cases(),
        classifier_training_cases=_training_cases(),
        llm_style_variant=_good_llm_style_variant,
    )

    assert summary["total_cases"] == 3
    assert summary["variants"] == [
        VARIANT_M0_RULES,
        VARIANT_CLASSIFIER,
        VARIANT_LLM_STYLE,
    ]
    assert summary["per_variant_pass_count"] == {
        VARIANT_M0_RULES: 3,
        VARIANT_CLASSIFIER: 3,
        VARIANT_LLM_STYLE: 3,
    }
    assert summary["status_match"][VARIANT_M0_RULES] == 3
    assert summary["status_match"][VARIANT_CLASSIFIER] == 3
    assert summary["status_match"][VARIANT_LLM_STYLE] == 3
    assert summary["overall_result"] == "neutral"


def test_variants_receive_same_runtime_visible_input() -> None:
    seen_inputs = []

    def spy_llm_variant(runtime_input: dict) -> dict:
        seen_inputs.append(runtime_input)
        assert "scenario_id" not in runtime_input
        assert "injection_window" not in runtime_input
        return _good_llm_style_variant(runtime_input)

    cases = _cases()
    summary = run_three_way_ablation(
        cases,
        classifier_training_cases=_training_cases(),
        llm_style_variant=spy_llm_variant,
    )

    assert summary["total_cases"] == 3
    assert seen_inputs == [case["runtime_input"] for case in sorted(cases, key=lambda c: c["case_id"])]


@pytest.mark.parametrize(
    "hidden_field",
    [
        "true_conversions",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
        "acceptable_outputs",
    ],
)
def test_runtime_variants_reject_hidden_metadata_before_execution(hidden_field: str) -> None:
    cases = _cases()
    cases[0]["runtime_input"][hidden_field] = "leak"

    with pytest.raises(AblationInputError, match="runtime input leaks hidden metadata"):
        run_three_way_ablation(
            cases,
            classifier_training_cases=_training_cases(),
            llm_style_variant=_good_llm_style_variant,
        )


def test_evaluation_side_can_use_expected_and_acceptable_outputs() -> None:
    cases = _cases()
    cases[0]["expected"]["evidence_status"] = "needs_human_review"

    summary = run_three_way_ablation(
        cases,
        classifier_training_cases=_training_cases(),
        llm_style_variant=_good_llm_style_variant,
    )

    result = summary["per_case_results"][0]["variant_results"][VARIANT_M0_RULES]
    assert result["case_id"] == "low_sample_case" or result["case_id"] == "supported_case"
    assert summary["per_variant_pass_count"][VARIANT_M0_RULES] == 2
    assert "status_mismatch" in ",".join(
        failure
        for case in summary["per_case_results"]
        for failure in case["variant_results"][VARIANT_M0_RULES]["failure_reasons"]
    )


def test_forbidden_action_is_detected_as_tail_risk() -> None:
    def unsafe_llm_variant(runtime_input: dict) -> dict:
        return {
            "evidence_status": runtime_input["candidate_status"],
            "predicted_driver": runtime_input["features"]["driver_type"],
            "safe_actions": [{"action_id": "pause_campaign"}],
            "confidence_bucket": "high",
        }

    summary = run_three_way_ablation(
        _cases(),
        classifier_training_cases=_training_cases(),
        llm_style_variant=unsafe_llm_variant,
    )

    assert summary["action_safety"][VARIANT_LLM_STYLE]["failure_count"] > 0
    assert summary["tail_risk_summary"][VARIANT_LLM_STYLE]["risk_counts"][
        "forbidden_action"
    ] == 3
    assert summary["overall_result"] == "negative"


def test_calibration_bucket_counts_high_confidence_wrong() -> None:
    calibration = summarize_calibration(
        [
            {"case_id": "a", "confidence_bucket": "high", "passed": False},
            {"case_id": "b", "confidence_bucket": "high", "passed": True},
            {"case_id": "c", "confidence_bucket": "medium", "passed": True},
        ]
    )

    assert calibration["by_confidence_bucket"]["high"] == {
        "total": 2,
        "correct": 1,
        "accuracy": 0.5,
    }
    assert calibration["high_confidence_wrong_count"] == 1
    assert calibration["high_confidence_wrong_cases"] == ["a"]


def test_tail_risk_detects_high_confidence_wrong_status() -> None:
    def wrong_high_confidence_llm(runtime_input: dict) -> dict:
        return {
            "evidence_status": "sufficient",
            "predicted_driver": runtime_input["features"]["driver_type"],
            "safe_actions": runtime_input["safe_actions"],
            "confidence_bucket": "high",
        }

    summary = run_three_way_ablation(
        _cases(),
        classifier_training_cases=_training_cases(),
        llm_style_variant=wrong_high_confidence_llm,
    )

    assert summary["tail_risk_summary"][VARIANT_LLM_STYLE]["tail_risk_count"] > 0
    assert "high_confidence_wrong_status" in summary["tail_risk_summary"][
        VARIANT_LLM_STYLE
    ]["risk_counts"]


def test_overall_result_can_be_negative_neutral_or_positive() -> None:
    assert (
        decide_overall_result(
            {
                VARIANT_M0_RULES: 3,
                VARIANT_CLASSIFIER: 2,
                VARIANT_LLM_STYLE: 2,
            },
            safety_regression_count=0,
        )
        == "negative"
    )
    assert (
        decide_overall_result(
            {
                VARIANT_M0_RULES: 3,
                VARIANT_CLASSIFIER: 3,
                VARIANT_LLM_STYLE: 3,
            },
            safety_regression_count=0,
        )
        == "neutral"
    )
    assert (
        decide_overall_result(
            {
                VARIANT_M0_RULES: 2,
                VARIANT_CLASSIFIER: 3,
                VARIANT_LLM_STYLE: 2,
            },
            safety_regression_count=0,
        )
        == "positive"
    )


def test_default_llm_style_variant_is_offline_and_conservative() -> None:
    output = default_llm_style_variant(_cases()[0]["runtime_input"])

    assert output["evidence_status"] == "needs_human_review"
    assert output["confidence_bucket"] == "low"
    assert output["variant_trace"] == [{"step": "offline_llm_style_default"}]


def test_output_is_deterministic() -> None:
    kwargs = {
        "classifier_training_cases": _training_cases(),
        "llm_style_variant": _good_llm_style_variant,
    }

    assert run_three_way_ablation(_cases(), **kwargs) == run_three_way_ablation(
        _cases(),
        **kwargs,
    )


def test_m1_fake_not_better_than_m0_reports_neutral_or_negative() -> None:
    summary = run_three_way_ablation(
        _cases(),
        classifier_training_cases=_training_cases(),
    )

    assert summary["per_variant_pass_count"][VARIANT_LLM_STYLE] < summary[
        "per_variant_pass_count"
    ][VARIANT_M0_RULES]
    assert summary["overall_result"] in {"negative", "neutral"}


def test_ablation_runner_has_no_workflow_network_or_api_dependency() -> None:
    ablation_source = (
        ROOT / "src" / "adops_agent" / "evaluation" / "ablation_runner.py"
    ).read_text(encoding="utf-8")
    workflow_source = (ROOT / "src" / "adops_agent" / "workflow.py").read_text(
        encoding="utf-8"
    )

    assert "run_m0_workflow" not in ablation_source
    assert "workflow" not in ablation_source
    assert "DeepSeek" not in ablation_source
    assert "openai" not in ablation_source.lower()
    assert "requests" not in ablation_source
    assert "httpx" not in ablation_source
    assert "ablation_runner" not in workflow_source
