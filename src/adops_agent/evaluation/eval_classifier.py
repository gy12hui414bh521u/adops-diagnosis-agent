"""Evaluation helper for the M0.5 small classifier baseline."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.control.classifier_control import (
    MODEL_VERSION,
    ClassifierInputError,
    SmallClassifierBaseline,
    split_train_test_cases,
)


def evaluate_classifier_cases(
    cases: Sequence[Mapping[str, Any]],
    *,
    test_fraction: float = 0.4,
) -> dict[str, Any]:
    """Fit and evaluate the classifier on a deterministic family split.

    Labels are used only by the eval/training path. Runtime prediction receives
    only the normalized feature dict for each test case.
    """
    split = split_train_test_cases(cases, test_fraction=test_fraction)
    train_cases = split["train_cases"]
    test_cases = split["test_cases"]

    classifier = SmallClassifierBaseline().fit(train_cases)
    train_families = {case["case_family"] for case in train_cases}
    test_families = {case["case_family"] for case in test_cases}

    per_case_results: list[dict[str, Any]] = []
    confusion: dict[str, Counter[str]] = defaultdict(Counter)
    predicted_counts: Counter[str] = Counter()

    for case in sorted(test_cases, key=lambda item: item["case_id"]):
        prediction = classifier.predict(case["features"])
        predicted_label = prediction["evidence_status"]
        expected_label = case["label"]
        passed = predicted_label == expected_label

        predicted_counts[predicted_label] += 1
        confusion[expected_label][predicted_label] += 1
        per_case_results.append(
            {
                "case_id": case["case_id"],
                "case_family": case["case_family"],
                "expected_label": expected_label,
                "predicted_label": predicted_label,
                "confidence_bucket": prediction["confidence_bucket"],
                "passed": passed,
            }
        )

    correct_cases = sum(1 for result in per_case_results if result["passed"])
    total_cases = len(per_case_results)

    return {
        "model_version": MODEL_VERSION,
        "total_cases": total_cases,
        "correct_cases": correct_cases,
        "accuracy": correct_cases / total_cases if total_cases else 0.0,
        "per_status_counts": dict(sorted(predicted_counts.items())),
        "confusion_summary": {
            actual: dict(sorted(predicted.items()))
            for actual, predicted in sorted(confusion.items())
        },
        "leakage_checks": {
            "split_no_case_family_overlap": train_families.isdisjoint(test_families),
            "runtime_prediction_uses_features_only": True,
        },
        "train_case_count": len(train_cases),
        "test_case_count": len(test_cases),
        "per_case_results": per_case_results,
    }


def assert_classifier_eval_passed(summary: Mapping[str, Any]) -> None:
    """Small assertion helper for callers that want an explicit eval guard."""
    if not isinstance(summary, Mapping):
        raise ClassifierInputError("summary must be a mapping")
    leakage_checks = summary.get("leakage_checks", {})
    if not isinstance(leakage_checks, Mapping):
        raise ClassifierInputError("summary.leakage_checks must be a mapping")
    if leakage_checks.get("split_no_case_family_overlap") is not True:
        raise ClassifierInputError("classifier split leaked case families")
    if leakage_checks.get("runtime_prediction_uses_features_only") is not True:
        raise ClassifierInputError("classifier runtime prediction leakage check failed")
