"""Tests for the minimal clean synthetic environment."""

from datetime import date

import pytest

from adops_agent.data.metrics_schema import RUNTIME_FIELDS, validate_fields
from adops_agent.data.synthetic_env import generate_clean_daily_metrics


def test_output_matches_runtime_schema_without_eval_fields():
    rows = generate_clean_daily_metrics()

    assert rows
    for row in rows:
        validate_fields(tuple(row), mode="runtime", strict=True)
        assert set(row) == set(RUNTIME_FIELDS)
        assert "true_conversions" not in row


def test_generates_campaign_by_day_rows_with_multiple_dates():
    campaign_count = 2
    days = 4

    rows = generate_clean_daily_metrics(
        campaign_count=campaign_count,
        days=days,
        start_date=date(2026, 2, 1),
    )

    assert len(rows) == campaign_count * days
    assert len({row["campaign_id"] for row in rows}) == campaign_count
    assert len({row["date"] for row in rows}) == days


def test_core_values_are_non_negative_and_logically_ordered():
    rows = generate_clean_daily_metrics(campaign_count=2, days=5)

    for row in rows:
        for field in (
            "impressions",
            "clicks",
            "cost",
            "reported_conversions",
            "revenue",
        ):
            assert row[field] >= 0

        assert row["clicks"] <= row["impressions"]
        assert row["reported_conversions"] <= row["clicks"]


def test_same_parameters_are_reproducible():
    parameters = {
        "campaign_count": 2,
        "days": 3,
        "start_date": date(2026, 3, 1),
        "seed": 42,
    }

    assert generate_clean_daily_metrics(
        **parameters
    ) == generate_clean_daily_metrics(**parameters)


@pytest.mark.parametrize(
    ("parameter", "value", "message"),
    [
        ("campaign_count", 0, "campaign_count must be at least 1"),
        ("days", 0, "days must be at least 1"),
    ],
)
def test_rejects_empty_generation_requests(parameter, value, message):
    parameters = {"campaign_count": 1, "days": 1}
    parameters[parameter] = value

    with pytest.raises(ValueError, match=message):
        generate_clean_daily_metrics(**parameters)
