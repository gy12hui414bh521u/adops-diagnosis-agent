from __future__ import annotations

import pathlib

import pytest

from adops_agent.control.classifier_control import (
    MODEL_VERSION,
    ClassifierInputError,
    SmallClassifierBaseline,
    extract_evidence_features,
    normalize_features,
    split_train_test_cases,
)
from adops_agent.evaluation.eval_classifier import (
    assert_classifier_eval_passed,
    evaluate_classifier_cases,
)


ROOT = pathlib.Path(__file__).resolve().parents[1]


def _training_cases() -> list[dict]:
    return [
        {
            "case_id": "tracking_train",
            "case_family": "tracking",
            "label": "data_quality_blocked",
            "features": {
                "data_quality_suspicious": True,
                "low_sample": False,
                "driver_type": "unknown",
                "alert_severity": "none",
                "reliability": "medium",
                "change_magnitude_bucket": "none",
            },
        },
        {
            "case_id": "low_sample_train",
            "case_family": "low_sample",
            "label": "insufficient_data",
            "features": {
                "data_quality_suspicious": False,
                "low_sample": True,
                "driver_type": "unknown",
                "alert_severity": "low",
                "reliability": "low",
                "change_magnitude_bucket": "low",
            },
        },
        {
            "case_id": "supported_train",
            "case_family": "supported",
            "label": "sufficient",
            "features": {
                "data_quality_suspicious": False,
                "low_sample": False,
                "driver_type": "CVR_DROP",
                "alert_severity": "high",
                "reliability": "high",
                "change_magnitude_bucket": "high",
            },
        },
    ]


def _eval_cases() -> list[dict]:
    return _training_cases() + [
        {
            "case_id": "needs_review_test",
            "case_family": "unsupported",
            "label": "needs_human_review",
            "features": {
                "data_quality_suspicious": False,
                "low_sample": False,
                "driver_type": "unknown",
                "alert_severity": "none",
                "reliability": "unknown",
                "change_magnitude_bucket": "none",
            },
        }
    ]


def test_extracts_runtime_visible_evidence_features() -> None:
    evidence = [
        {
            "evidence_id": "alert_1",
            "source_tool": "anomaly_detector",
            "alert_type": "CPA_SPIKE",
            "metric": "CPA",
            "change_pct": 0.8,
            "severity": "high",
            "sample_size_status": "ok",
        },
        {
            "evidence_id": "driver_1",
            "source_tool": "metric_driver_analyzer",
            "metric_driver": "CVR_DROP",
        },
        {
            "evidence_id": "rel_1",
            "source_tool": "reliability_scorer",
            "reliability": "high",
            "reason_codes": ["sample_size_ok"],
        },
    ]

    features = extract_evidence_features(evidence)

    assert features == {
        "data_quality_suspicious": False,
        "low_sample": False,
        "driver_type": "CVR_DROP",
        "alert_severity": "high",
        "reliability": "high",
        "change_magnitude_bucket": "high",
    }


def test_classifier_can_fit_and_predict_status_with_confidence_bucket() -> None:
    classifier = SmallClassifierBaseline().fit(_training_cases())

    prediction = classifier.predict(_training_cases()[2]["features"])

    assert prediction["evidence_status"] == "sufficient"
    assert prediction["predicted_label"] == "sufficient"
    assert prediction["confidence_bucket"] == "high"
    assert prediction["model_version"] == MODEL_VERSION
    assert "features_used" in prediction
    assert "classifier_trace" in prediction
    assert "evidence" not in prediction
    assert "claims" not in prediction
    assert "safe_actions" not in prediction


def test_prediction_is_deterministic() -> None:
    classifier = SmallClassifierBaseline().fit(_training_cases())
    features = _training_cases()[0]["features"]

    assert classifier.predict(features) == classifier.predict(features)


def test_data_quality_suspicious_predicts_blocked_label() -> None:
    classifier = SmallClassifierBaseline().fit(_training_cases())
    features = {
        "data_quality_suspicious": True,
        "low_sample": False,
        "driver_type": "unknown",
        "alert_severity": "low",
        "reliability": "low",
        "change_magnitude_bucket": "low",
    }

    prediction = classifier.predict(features)

    assert prediction["evidence_status"] == "data_quality_blocked"
    assert prediction["confidence_bucket"] in {"high", "medium"}


def test_low_sample_predicts_insufficient_data_label() -> None:
    classifier = SmallClassifierBaseline().fit(_training_cases())
    features = {
        "data_quality_suspicious": False,
        "low_sample": True,
        "driver_type": "MIXED_DRIVER",
        "alert_severity": "medium",
        "reliability": "medium",
        "change_magnitude_bucket": "medium",
    }

    prediction = classifier.predict(features)

    assert prediction["evidence_status"] == "insufficient_data"
    assert prediction["confidence_bucket"] == "medium"


def test_train_test_split_does_not_leak_case_family() -> None:
    split = split_train_test_cases(_eval_cases(), test_fraction=0.25)

    train_families = {case["case_family"] for case in split["train_cases"]}
    test_families = {case["case_family"] for case in split["test_cases"]}

    assert train_families
    assert test_families
    assert train_families.isdisjoint(test_families)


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
def test_runtime_predict_rejects_hidden_metadata(hidden_field: str) -> None:
    classifier = SmallClassifierBaseline().fit(_training_cases())
    features = dict(_training_cases()[2]["features"])
    features[hidden_field] = "leak"

    with pytest.raises(ClassifierInputError, match="hidden/eval-only metadata"):
        classifier.predict(features)


def test_extract_features_rejects_nested_hidden_metadata() -> None:
    evidence = [
        {
            "evidence_id": "dq_1",
            "source_tool": "data_quality_checker",
            "data_quality_status": "normal",
            "nested": {"ground_truth": {"label": "hidden"}},
        }
    ]

    with pytest.raises(ClassifierInputError, match="hidden/eval-only metadata"):
        extract_evidence_features(evidence)


def test_split_rejects_scenario_id_in_eval_cases() -> None:
    cases = _eval_cases()
    cases[0] = dict(cases[0], scenario_id="hidden_case")

    with pytest.raises(ClassifierInputError, match="scenario_id"):
        split_train_test_cases(cases)


def test_missing_features_safely_normalize_to_defaults() -> None:
    assert normalize_features({}) == {
        "data_quality_suspicious": False,
        "low_sample": False,
        "driver_type": "unknown",
        "alert_severity": "none",
        "reliability": "unknown",
        "change_magnitude_bucket": "none",
    }


def test_unknown_feature_field_has_clear_error() -> None:
    with pytest.raises(ClassifierInputError, match="unknown classifier feature"):
        normalize_features({"surprise": True})


def test_eval_helper_generates_summary() -> None:
    summary = evaluate_classifier_cases(_eval_cases(), test_fraction=0.25)

    assert summary["model_version"] == MODEL_VERSION
    assert summary["total_cases"] == 1
    assert summary["correct_cases"] in {0, 1}
    assert 0.0 <= summary["accuracy"] <= 1.0
    assert summary["confusion_summary"]
    assert summary["per_status_counts"]
    assert summary["leakage_checks"] == {
        "split_no_case_family_overlap": True,
        "runtime_prediction_uses_features_only": True,
    }
    assert_classifier_eval_passed(summary)


def test_classifier_is_not_integrated_into_workflow() -> None:
    workflow_source = (ROOT / "src" / "adops_agent" / "workflow.py").read_text(
        encoding="utf-8"
    )

    assert "classifier_control" not in workflow_source
    assert "eval_classifier" not in workflow_source


def test_no_new_dependency_or_llm_usage_in_classifier_sources() -> None:
    source_paths = [
        ROOT / "src" / "adops_agent" / "control" / "classifier_control.py",
        ROOT / "src" / "adops_agent" / "evaluation" / "eval_classifier.py",
    ]
    combined_source = "\n".join(path.read_text(encoding="utf-8") for path in source_paths)

    assert "sklearn" not in combined_source
    assert "pandas" not in combined_source
    assert "deepseek" not in combined_source.lower()
    assert "openai" not in combined_source.lower()
    assert "requests" not in combined_source
    assert "httpx" not in combined_source
