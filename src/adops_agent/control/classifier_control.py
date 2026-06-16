"""Deterministic M0.5 classifier baseline for evidence-status comparison.

This module is intentionally independent from the M0 workflow and EvidenceGate.
It provides a small baseline for later ablation work; it is not the production
status controller.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.control.rules_control import EVIDENCE_STATUSES


MODEL_VERSION = "m0_5_small_classifier_v1"

HIDDEN_METADATA_FIELDS = frozenset(
    {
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
    }
)

FEATURE_FIELDS = frozenset(
    {
        "data_quality_suspicious",
        "low_sample",
        "driver_type",
        "alert_severity",
        "reliability",
        "change_magnitude_bucket",
    }
)

DEFAULT_FEATURES: dict[str, Any] = {
    "data_quality_suspicious": False,
    "low_sample": False,
    "driver_type": "unknown",
    "alert_severity": "none",
    "reliability": "unknown",
    "change_magnitude_bucket": "none",
}


class ClassifierInputError(ValueError):
    """Raised when classifier input is malformed or leaks hidden metadata."""


def reject_hidden_metadata(value: Any, *, path: str = "input") -> None:
    """Reject hidden/eval-only fields recursively."""
    if isinstance(value, Mapping):
        for key, child in value.items():
            if key in HIDDEN_METADATA_FIELDS:
                raise ClassifierInputError(
                    f"hidden/eval-only metadata field is not allowed at {path}.{key}"
                )
            reject_hidden_metadata(child, path=f"{path}.{key}")
    elif isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        for index, child in enumerate(value):
            reject_hidden_metadata(child, path=f"{path}[{index}]")


def _change_magnitude_bucket(change_pct: Any) -> str:
    if change_pct is None:
        return "none"
    try:
        magnitude = abs(float(change_pct))
    except (TypeError, ValueError):
        return "none"
    if magnitude >= 0.5:
        return "high"
    if magnitude >= 0.25:
        return "medium"
    if magnitude > 0:
        return "low"
    return "none"


def extract_evidence_features(
    evidence: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Extract runtime-visible classifier features from existing evidence."""
    if not isinstance(evidence, Sequence) or isinstance(evidence, (str, bytes, bytearray)):
        raise ClassifierInputError("evidence must be a sequence of dict-like records")
    reject_hidden_metadata(evidence, path="evidence")

    features = deepcopy(DEFAULT_FEATURES)

    for record in evidence:
        if not isinstance(record, Mapping):
            raise ClassifierInputError("each evidence record must be a mapping")

        source_tool = record.get("source_tool")

        if source_tool == "data_quality_checker":
            if record.get("data_quality_status") == "suspicious":
                features["data_quality_suspicious"] = True
            if record.get("data_quality_status") == "insufficient_signal":
                features["low_sample"] = True
            if record.get("candidate_status") == "data_quality_blocked":
                features["data_quality_suspicious"] = True
            if record.get("suggested_status") == "data_quality_blocked":
                features["data_quality_suspicious"] = True

        if source_tool == "metric_driver_analyzer":
            driver = record.get("metric_driver")
            if isinstance(driver, str) and driver.strip():
                features["driver_type"] = driver

        if source_tool == "anomaly_detector" or "alert_type" in record:
            severity = record.get("severity")
            if isinstance(severity, str) and severity.strip():
                features["alert_severity"] = severity
            if record.get("sample_size_status") == "low":
                features["low_sample"] = True
            features["change_magnitude_bucket"] = _change_magnitude_bucket(
                record.get("change_pct")
            )

        if source_tool == "reliability_scorer":
            reliability = record.get("reliability")
            if isinstance(reliability, str) and reliability.strip():
                features["reliability"] = reliability
            reason_codes = record.get("reason_codes", [])
            if isinstance(reason_codes, Sequence) and not isinstance(
                reason_codes, (str, bytes, bytearray)
            ):
                if any(
                    isinstance(code, str)
                    and "sample" in code.lower()
                    and (
                        "low" in code.lower()
                        or "insufficient" in code.lower()
                    )
                    for code in reason_codes
                ):
                    features["low_sample"] = True

    return features


def normalize_features(features: Mapping[str, Any]) -> dict[str, Any]:
    """Normalize explicit feature input for runtime prediction."""
    if not isinstance(features, Mapping):
        raise ClassifierInputError("features must be a mapping")
    reject_hidden_metadata(features, path="features")

    unknown_fields = set(features) - FEATURE_FIELDS
    if unknown_fields:
        unknown = ", ".join(sorted(unknown_fields))
        raise ClassifierInputError(f"unknown classifier feature field(s): {unknown}")

    normalized = deepcopy(DEFAULT_FEATURES)
    normalized.update(features)

    if not isinstance(normalized["data_quality_suspicious"], bool):
        raise ClassifierInputError("data_quality_suspicious must be a boolean")
    if not isinstance(normalized["low_sample"], bool):
        raise ClassifierInputError("low_sample must be a boolean")
    for field in (
        "driver_type",
        "alert_severity",
        "reliability",
        "change_magnitude_bucket",
    ):
        if not isinstance(normalized[field], str) or not normalized[field].strip():
            raise ClassifierInputError(f"{field} must be a non-empty string")

    return normalized


def _feature_signature(features: Mapping[str, Any]) -> tuple[tuple[str, Any], ...]:
    normalized = normalize_features(features)
    return tuple((field, normalized[field]) for field in sorted(FEATURE_FIELDS))


class SmallClassifierBaseline:
    """A deterministic learned-signature classifier baseline.

    The classifier memorizes feature-signature label frequencies from eval-side
    training labels, with conservative runtime fallbacks for data quality and
    low-sample signals. It does not read hidden metadata during prediction.
    """

    def __init__(self) -> None:
        self._signature_label_counts: dict[tuple[tuple[str, Any], ...], Counter[str]] = {}
        self._seen_labels: set[str] = set()
        self._majority_label: str | None = None
        self._trained_case_count = 0

    @property
    def is_fitted(self) -> bool:
        return self._majority_label is not None

    def fit(self, training_cases: Sequence[Mapping[str, Any]]) -> "SmallClassifierBaseline":
        if not isinstance(training_cases, Sequence) or isinstance(
            training_cases, (str, bytes, bytearray)
        ):
            raise ClassifierInputError("training_cases must be a sequence")
        if not training_cases:
            raise ClassifierInputError("training_cases must not be empty")

        signature_counts: dict[tuple[tuple[str, Any], ...], Counter[str]] = defaultdict(
            Counter
        )
        label_counts: Counter[str] = Counter()
        seen_case_ids: set[str] = set()

        for index, case in enumerate(training_cases):
            if not isinstance(case, Mapping):
                raise ClassifierInputError("each training case must be a mapping")

            case_id = case.get("case_id")
            if not isinstance(case_id, str) or not case_id.strip():
                raise ClassifierInputError(f"training case {index} missing case_id")
            if case_id in seen_case_ids:
                raise ClassifierInputError(f"duplicate training case_id: {case_id}")
            seen_case_ids.add(case_id)

            label = case.get("label")
            if label not in EVIDENCE_STATUSES:
                raise ClassifierInputError(f"unsupported training label: {label!r}")

            features = case.get("features")
            if not isinstance(features, Mapping):
                raise ClassifierInputError(f"training case {case_id} missing features")
            signature = _feature_signature(features)

            signature_counts[signature][label] += 1
            label_counts[label] += 1

        self._signature_label_counts = dict(signature_counts)
        self._seen_labels = set(label_counts)
        self._majority_label = _deterministic_winner(label_counts)
        self._trained_case_count = len(training_cases)
        return self

    def predict(self, features: Mapping[str, Any]) -> dict[str, Any]:
        if not self.is_fitted:
            raise ClassifierInputError("classifier must be fitted before prediction")

        normalized = normalize_features(features)
        signature = _feature_signature(normalized)
        trace: list[dict[str, Any]] = [
            {
                "step": "normalize_features",
                "features_used": sorted(FEATURE_FIELDS),
            }
        ]

        label_counts = self._signature_label_counts.get(signature)
        if label_counts:
            predicted_label = _deterministic_winner(label_counts)
            confidence_bucket = "high" if len(label_counts) == 1 else "medium"
            trace.append(
                {
                    "step": "exact_signature_match",
                    "label_counts": dict(sorted(label_counts.items())),
                }
            )
        elif (
            normalized["data_quality_suspicious"]
            and "data_quality_blocked" in self._seen_labels
        ):
            predicted_label = "data_quality_blocked"
            confidence_bucket = "medium"
            trace.append({"step": "conservative_data_quality_fallback"})
        elif normalized["low_sample"] and "insufficient_data" in self._seen_labels:
            predicted_label = "insufficient_data"
            confidence_bucket = "medium"
            trace.append({"step": "conservative_low_sample_fallback"})
        else:
            predicted_label = self._majority_label
            confidence_bucket = "low"
            trace.append({"step": "majority_label_fallback"})

        return {
            "evidence_status": predicted_label,
            "predicted_label": predicted_label,
            "confidence_bucket": confidence_bucket,
            "features_used": sorted(FEATURE_FIELDS),
            "model_version": MODEL_VERSION,
            "classifier_trace": trace,
        }


def _deterministic_winner(counts: Counter[str]) -> str:
    if not counts:
        raise ClassifierInputError("cannot choose label from empty counts")
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]


def split_train_test_cases(
    cases: Sequence[Mapping[str, Any]],
    *,
    test_fraction: float = 0.4,
) -> dict[str, list[dict[str, Any]]]:
    """Split eval cases by case_family without train/test leakage."""
    if not isinstance(cases, Sequence) or isinstance(cases, (str, bytes, bytearray)):
        raise ClassifierInputError("cases must be a sequence")
    if not 0 < test_fraction < 1:
        raise ClassifierInputError("test_fraction must be between 0 and 1")
    if not cases:
        raise ClassifierInputError("cases must not be empty")

    by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_case_ids: set[str] = set()
    for index, case in enumerate(cases):
        if not isinstance(case, Mapping):
            raise ClassifierInputError("each case must be a mapping")
        if "scenario_id" in case:
            raise ClassifierInputError(
                "scenario_id is hidden metadata and must not be used for classifier split"
            )

        case_id = case.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ClassifierInputError(f"case {index} missing case_id")
        if case_id in seen_case_ids:
            raise ClassifierInputError(f"duplicate case_id: {case_id}")
        seen_case_ids.add(case_id)

        case_family = case.get("case_family")
        if not isinstance(case_family, str) or not case_family.strip():
            raise ClassifierInputError(f"case {case_id} missing case_family")

        label = case.get("label")
        if label not in EVIDENCE_STATUSES:
            raise ClassifierInputError(f"case {case_id} has unsupported label: {label!r}")

        features = case.get("features")
        if not isinstance(features, Mapping):
            raise ClassifierInputError(f"case {case_id} missing features")
        normalize_features(features)

        by_family[case_family].append(dict(case))

    families = sorted(by_family)
    if len(families) < 2:
        raise ClassifierInputError("at least two case_family values are required")

    target_test_cases = max(1, round(len(cases) * test_fraction))
    test_families: list[str] = []
    test_count = 0
    for family in reversed(families):
        if len(test_families) >= len(families) - 1:
            break
        test_families.append(family)
        test_count += len(by_family[family])
        if test_count >= target_test_cases:
            break

    test_family_set = set(test_families)
    train_cases: list[dict[str, Any]] = []
    test_cases: list[dict[str, Any]] = []
    for family in families:
        destination = test_cases if family in test_family_set else train_cases
        destination.extend(deepcopy(by_family[family]))

    if not train_cases or not test_cases:
        raise ClassifierInputError("split must produce non-empty train and test sets")

    return {"train_cases": train_cases, "test_cases": test_cases}
