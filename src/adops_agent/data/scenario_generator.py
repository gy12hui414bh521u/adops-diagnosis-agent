"""Minimal clean CPA spike scenario generation."""

from datetime import date, timedelta
from typing import Any

from .metrics_schema import validate_fields
from .synthetic_env import generate_clean_daily_metrics


def generate_cpa_spike_clean_scenario(
    *,
    baseline_days: int = 7,
    current_days: int = 7,
    start_date: date = date(2026, 1, 1),
    seed: int = 0,
    conversion_factor: float = 0.5,
) -> dict[str, Any]:
    """Return runtime rows and separate hidden ground truth for CPA_SPIKE."""
    if baseline_days < 1:
        raise ValueError("baseline_days must be at least 1")
    if current_days < 1:
        raise ValueError("current_days must be at least 1")
    if not 0 < conversion_factor < 1:
        raise ValueError("conversion_factor must be between 0 and 1")

    total_days = baseline_days + current_days
    runtime_rows = generate_clean_daily_metrics(
        campaign_count=1,
        days=total_days,
        start_date=start_date,
        seed=seed,
    )

    for row in runtime_rows[baseline_days:]:
        original_conversions = int(row["reported_conversions"])
        reduced_conversions = max(
            1,
            round(original_conversions * conversion_factor),
        )
        revenue_per_conversion = (
            float(row["revenue"]) / original_conversions
        )

        row["reported_conversions"] = reduced_conversions
        row["revenue"] = round(
            reduced_conversions * revenue_per_conversion,
            2,
        )
        row["cvr"] = reduced_conversions / int(row["clicks"])
        row["cpa"] = float(row["cost"]) / reduced_conversions
        row["roas"] = float(row["revenue"]) / float(row["cost"])
        validate_fields(tuple(row), mode="runtime", strict=True)

    baseline_end = start_date + timedelta(days=baseline_days - 1)
    current_start = baseline_end + timedelta(days=1)
    current_end = current_start + timedelta(days=current_days - 1)

    ground_truth = {
        "scenario_id": "cpa_spike_clean_001",
        "scenario_family": "CPA_SPIKE",
        "scenario_type": "clean",
        "baseline_window": [
            start_date.isoformat(),
            baseline_end.isoformat(),
        ],
        "current_window": [
            current_start.isoformat(),
            current_end.isoformat(),
        ],
        "injection_window": [
            current_start.isoformat(),
            current_end.isoformat(),
        ],
        "primary_hidden_driver": "CVR_DROP",
        "conversion_factor": conversion_factor,
    }

    return {
        "runtime_rows": runtime_rows,
        "ground_truth": ground_truth,
    }
