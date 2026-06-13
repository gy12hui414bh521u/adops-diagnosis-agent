"""Tests for the clean CPA spike scenario."""

from datetime import date

from adops_agent.data.metrics_schema import RUNTIME_FIELDS, validate_fields
from adops_agent.data.scenario_generator import (
    generate_cpa_spike_clean_scenario,
)


RUNTIME_FORBIDDEN_FIELDS = {
    "true_conversions",
    "scenario_id",
    "scenario_family",
    "scenario_type",
    "injection_window",
    "ground_truth",
    "primary_hidden_driver",
}


def _aggregate_cpa(rows):
    return sum(float(row["cost"]) for row in rows) / sum(
        int(row["reported_conversions"]) for row in rows
    )


def _rows_in_window(rows, window):
    start_date, end_date = window
    return [
        row
        for row in rows
        if start_date <= str(row["date"]) <= end_date
    ]


def test_generates_baseline_and_current_windows_with_clear_cpa_spike():
    scenario = generate_cpa_spike_clean_scenario(
        baseline_days=5,
        current_days=4,
        start_date=date(2026, 4, 1),
        seed=42,
    )
    rows = scenario["runtime_rows"]
    ground_truth = scenario["ground_truth"]
    baseline_rows = _rows_in_window(rows, ground_truth["baseline_window"])
    current_rows = _rows_in_window(rows, ground_truth["current_window"])

    assert len(baseline_rows) == 5
    assert len(current_rows) == 4
    assert _aggregate_cpa(current_rows) >= _aggregate_cpa(
        baseline_rows
    ) * 1.5


def test_runtime_rows_match_schema_and_exclude_eval_only_metadata():
    scenario = generate_cpa_spike_clean_scenario()

    for row in scenario["runtime_rows"]:
        validate_fields(tuple(row), mode="runtime", strict=True)
        assert set(row) == set(RUNTIME_FIELDS)
        assert RUNTIME_FORBIDDEN_FIELDS.isdisjoint(row)


def test_ground_truth_is_separate_and_records_scenario_windows():
    scenario = generate_cpa_spike_clean_scenario(
        baseline_days=3,
        current_days=2,
        start_date=date(2026, 5, 10),
    )
    ground_truth = scenario["ground_truth"]

    assert set(scenario) == {"runtime_rows", "ground_truth"}
    assert ground_truth["scenario_family"] == "CPA_SPIKE"
    assert ground_truth["scenario_type"] == "clean"
    assert ground_truth["baseline_window"] == [
        "2026-05-10",
        "2026-05-12",
    ]
    assert ground_truth["current_window"] == [
        "2026-05-13",
        "2026-05-14",
    ]
    assert ground_truth["injection_window"] == ground_truth["current_window"]
    assert ground_truth["primary_hidden_driver"] == "CVR_DROP"
    assert all(
        RUNTIME_FORBIDDEN_FIELDS.isdisjoint(row)
        for row in scenario["runtime_rows"]
    )


def test_same_parameters_and_seed_are_reproducible():
    parameters = {
        "baseline_days": 6,
        "current_days": 3,
        "start_date": date(2026, 6, 1),
        "seed": 17,
        "conversion_factor": 0.4,
    }

    assert generate_cpa_spike_clean_scenario(
        **parameters
    ) == generate_cpa_spike_clean_scenario(**parameters)
