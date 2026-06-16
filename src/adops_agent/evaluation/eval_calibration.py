"""Minimal deterministic calibration summary for ablation variants."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from typing import Any

from adops_agent.evaluation.statistical_tests import safe_rate


CONFIDENCE_BUCKETS = ("high", "medium", "low", "unknown")


def normalize_confidence_bucket(value: Any) -> str:
    if isinstance(value, str) and value in CONFIDENCE_BUCKETS:
        return value
    return "unknown"


def summarize_calibration(
    per_case_results: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Summarize correctness by confidence bucket.

    This is a simple regression metric, not a full calibration framework.
    """
    totals: Counter[str] = Counter()
    correct: Counter[str] = Counter()
    high_confidence_wrong: list[str] = []

    for result in per_case_results:
        bucket = normalize_confidence_bucket(result.get("confidence_bucket"))
        totals[bucket] += 1
        if result.get("passed") is True:
            correct[bucket] += 1
        elif bucket == "high":
            case_id = result.get("case_id")
            if isinstance(case_id, str):
                high_confidence_wrong.append(case_id)

    by_bucket = {}
    for bucket in CONFIDENCE_BUCKETS:
        by_bucket[bucket] = {
            "total": totals[bucket],
            "correct": correct[bucket],
            "accuracy": safe_rate(correct[bucket], totals[bucket]),
        }

    return {
        "by_confidence_bucket": by_bucket,
        "high_confidence_wrong_count": len(high_confidence_wrong),
        "high_confidence_wrong_cases": sorted(high_confidence_wrong),
    }


def summarize_calibration_by_variant(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
) -> dict[str, dict[str, Any]]:
    return {
        variant: summarize_calibration(results)
        for variant, results in sorted(per_variant_results.items())
    }
