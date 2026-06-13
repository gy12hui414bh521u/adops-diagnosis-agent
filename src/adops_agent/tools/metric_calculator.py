"""Window-level advertising metric calculation."""

from collections.abc import Mapping, Sequence
from typing import Any


METRIC_FORMULAS = {
    "ctr": ("clicks", "impressions"),
    "cpc": ("cost", "clicks"),
    "cvr": ("reported_conversions", "clicks"),
    "cpa": ("cost", "reported_conversions"),
    "roas": ("revenue", "cost"),
}

SAMPLE_SIZE_FIELDS = (
    "impressions",
    "clicks",
    "reported_conversions",
    "cost",
)

AGGREGATE_FIELDS = SAMPLE_SIZE_FIELDS + ("revenue",)


def _aggregate_window(
    rows: Sequence[Mapping[str, Any]],
    *,
    window_name: str,
) -> dict[str, float]:
    if not rows:
        raise ValueError(f"{window_name}_rows must not be empty")

    totals = {field: 0.0 for field in AGGREGATE_FIELDS}
    for row in rows:
        for field in AGGREGATE_FIELDS:
            if field not in row:
                raise ValueError(
                    f"every {window_name} row must include {field}"
                )
            value = row[field]
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                raise ValueError(
                    f"{window_name} row field {field} must be numeric"
                )
            totals[field] += float(value)

    return totals


def _safe_divide(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return numerator / denominator


def calculate_metric_evidence(
    baseline_rows: Sequence[Mapping[str, Any]],
    current_rows: Sequence[Mapping[str, Any]],
) -> list[dict[str, Any]]:
    """Calculate five deterministic metric evidence records."""
    baseline_totals = _aggregate_window(
        baseline_rows,
        window_name="baseline",
    )
    current_totals = _aggregate_window(
        current_rows,
        window_name="current",
    )
    sample_size = {
        "baseline": {
            field: baseline_totals[field] for field in SAMPLE_SIZE_FIELDS
        },
        "current": {
            field: current_totals[field] for field in SAMPLE_SIZE_FIELDS
        },
    }

    evidence = []
    for metric, (numerator_field, denominator_field) in (
        METRIC_FORMULAS.items()
    ):
        evidence.append(
            {
                "evidence_id": f"ev_metric_{metric}",
                "source_tool": "metric_calculator",
                "metric": metric,
                "current_value": _safe_divide(
                    current_totals[numerator_field],
                    current_totals[denominator_field],
                ),
                "baseline_value": _safe_divide(
                    baseline_totals[numerator_field],
                    baseline_totals[denominator_field],
                ),
                "sample_size": {
                    window: dict(values)
                    for window, values in sample_size.items()
                },
            }
        )

    return evidence
