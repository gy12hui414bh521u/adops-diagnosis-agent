"""Tests for blind baseline window selection."""

from datetime import date

import pytest

from adops_agent.data.baseline import select_blind_windows


class DateOnlyRow(dict):
    """Test row that fails if baseline code reads hidden scenario metadata."""

    forbidden_keys = {
        "scenario_id",
        "ground_truth",
        "injection_window",
        "primary_hidden_driver",
    }

    def __contains__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not inspect {key}")
        return super().__contains__(key)

    def __getitem__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().__getitem__(key)


def test_unsorted_input_uses_latest_unique_dates():
    rows = [
        {"date": "2026-01-04", "row_id": "d4"},
        {"date": "2026-01-01", "row_id": "d1"},
        {"date": "2026-01-05", "row_id": "d5"},
        {"date": "2026-01-03", "row_id": "d3"},
        {"date": "2026-01-02", "row_id": "d2"},
    ]

    windows = select_blind_windows(
        rows,
        current_days=2,
        baseline_days=2,
    )

    assert windows["current_dates"] == ["2026-01-04", "2026-01-05"]
    assert windows["baseline_dates"] == ["2026-01-02", "2026-01-03"]
    assert [row["row_id"] for row in windows["current_rows"]] == ["d4", "d5"]
    assert [row["row_id"] for row in windows["baseline_rows"]] == ["d2", "d3"]


def test_multiple_rows_on_same_date_are_all_preserved():
    rows = [
        {"date": "2026-02-03", "campaign_id": "campaign_b"},
        {"date": "2026-02-01", "campaign_id": "campaign_a"},
        {"date": "2026-02-03", "campaign_id": "campaign_a"},
        {"date": "2026-02-02", "campaign_id": "campaign_b"},
        {"date": "2026-02-02", "campaign_id": "campaign_a"},
        {"date": "2026-02-01", "campaign_id": "campaign_b"},
    ]

    windows = select_blind_windows(
        rows,
        current_days=1,
        baseline_days=2,
    )

    assert len(windows["current_rows"]) == 2
    assert len(windows["baseline_rows"]) == 4
    assert {
        row["campaign_id"] for row in windows["current_rows"]
    } == {"campaign_a", "campaign_b"}


def test_date_objects_are_supported_and_dates_are_returned_as_iso_strings():
    rows = [
        {"date": date(2026, 3, day), "value": day}
        for day in range(1, 5)
    ]

    windows = select_blind_windows(
        rows,
        current_days=1,
        baseline_days=2,
    )

    assert windows["baseline_dates"] == ["2026-03-02", "2026-03-03"]
    assert windows["current_dates"] == ["2026-03-04"]


def test_insufficient_unique_dates_has_clear_error():
    rows = [
        {"date": "2026-04-01", "campaign_id": "campaign_a"},
        {"date": "2026-04-01", "campaign_id": "campaign_b"},
        {"date": "2026-04-02", "campaign_id": "campaign_a"},
    ]

    with pytest.raises(
        ValueError,
        match=r"not enough unique dates: need 3, got 2",
    ):
        select_blind_windows(rows, current_days=1, baseline_days=2)


def test_only_date_is_read_and_rows_are_not_enriched_with_metrics():
    rows = [
        DateOnlyRow(date=f"2026-05-0{day}", payload=f"row_{day}")
        for day in range(1, 5)
    ]
    original_rows = [dict(row) for row in rows]

    windows = select_blind_windows(
        rows,
        current_days=1,
        baseline_days=2,
    )

    assert rows == original_rows
    assert set(windows) == {
        "baseline_rows",
        "current_rows",
        "baseline_dates",
        "current_dates",
    }
    assert all(
        set(row) == {"date", "payload"}
        for row in windows["baseline_rows"] + windows["current_rows"]
    )


@pytest.mark.parametrize(
    ("rows", "current_days", "baseline_days", "message"),
    [
        ([], 1, 1, "runtime_rows must not be empty"),
        ([{"payload": "missing date"}], 1, 1, "must include date"),
        ([{"date": "not-a-date"}], 1, 1, "invalid ISO date"),
        ([{"date": "2026-06-01"}], 0, 1, "current_days must be at least 1"),
        ([{"date": "2026-06-01"}], 1, 0, "baseline_days must be at least 1"),
    ],
)
def test_invalid_inputs_have_clear_errors(
    rows,
    current_days,
    baseline_days,
    message,
):
    with pytest.raises(ValueError, match=message):
        select_blind_windows(
            rows,
            current_days=current_days,
            baseline_days=baseline_days,
        )
