"""Small deterministic comparison helpers for ablation summaries.

These helpers are intentionally lightweight. They are not a statistical
significance framework and do not claim p-values or causal conclusions.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def safe_rate(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        return 0.0
    return numerator / denominator


def compare_pass_counts(
    per_variant_pass_count: Mapping[str, int],
    *,
    baseline_variant: str = "M0_rules_only",
) -> dict[str, Any]:
    """Compare variant pass counts against the rules-only baseline."""
    if baseline_variant not in per_variant_pass_count:
        raise ValueError(f"missing baseline variant: {baseline_variant}")

    baseline_count = per_variant_pass_count[baseline_variant]
    deltas = {
        variant: count - baseline_count
        for variant, count in sorted(per_variant_pass_count.items())
        if variant != baseline_variant
    }

    return {
        "baseline_variant": baseline_variant,
        "baseline_pass_count": baseline_count,
        "pass_count_delta_vs_baseline": deltas,
        "best_variant": sorted(
            per_variant_pass_count.items(),
            key=lambda item: (-item[1], item[0]),
        )[0][0],
    }


def decide_overall_result(
    per_variant_pass_count: Mapping[str, int],
    *,
    safety_regression_count: int,
    baseline_variant: str = "M0_rules_only",
) -> str:
    """Return negative/neutral/positive without overstating small fixtures."""
    comparison = compare_pass_counts(
        per_variant_pass_count,
        baseline_variant=baseline_variant,
    )
    deltas = comparison["pass_count_delta_vs_baseline"]
    if safety_regression_count > 0:
        return "negative"
    if any(delta > 0 for delta in deltas.values()):
        return "positive"
    if all(delta == 0 for delta in deltas.values()):
        return "neutral"
    return "negative"
