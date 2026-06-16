"""Tests for seasonality-aware baseline weekday-aligned window selection."""

from datetime import date, timedelta

import pytest

from adops_agent.data.seasonal_baseline import select_seasonal_windows


def _rows_from_dates(start_date, total_days, *, campaigns=1, seed_offset=0):
    rows = []
    for day_offset in range(total_days):
        d = start_date + timedelta(days=day_offset)
        for c in range(1, campaigns + 1):
            rows.append({
                "date": d.isoformat(),
                "campaign_id": f"campaign_{c:03d}",
                "impressions": 1000 + day_offset * 10 + c + seed_offset,
                "clicks": 50 + day_offset + c + seed_offset,
                "cost": 100.0 + day_offset + seed_offset,
            })
    return rows


class ForbiddenRow(dict):
    forbidden_keys = {
        "true_conversions",
        "scenario_id",
        "injection_window",
        "hidden_ground_truth",
        "ground_truth",
        "acceptable_outputs",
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


class TestWeekdayAlignment:
    def test_monday_aligns_to_mondays(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(rows, current_days=1, seasonal_weeks=3)
        current = result["current_dates"]
        assert len(current) == 1
        current_date = date.fromisoformat(current[0])
        assert current_date.weekday() == 0
        aligned = result["weekday_alignments"][current[0]]
        for bd in aligned:
            bd_date = date.fromisoformat(bd)
            assert bd_date.weekday() == 0

    def test_tuesday_aligns_to_tuesdays(self):
        tue = date(2026, 1, 6)
        rows = _rows_from_dates(tue, 29)
        result = select_seasonal_windows(rows, current_days=1, seasonal_weeks=2)
        aligned = result["weekday_alignments"][result["current_dates"][0]]
        for bd in aligned:
            assert date.fromisoformat(bd).weekday() == 1

    def test_sunday_aligns_to_sundays(self):
        sun = date(2026, 1, 4)
        rows = _rows_from_dates(sun, 29)
        result = select_seasonal_windows(rows, current_days=1, seasonal_weeks=2)
        aligned = result["weekday_alignments"][result["current_dates"][0]]
        for bd in aligned:
            assert date.fromisoformat(bd).weekday() == 6


class TestCurrentDaysMultiple:
    def test_current_days_3_aligns_each_weekday(self):
        wed = date(2026, 1, 7)
        rows = _rows_from_dates(wed, 35)
        result = select_seasonal_windows(
            rows, current_days=3, seasonal_weeks=3,
        )
        assert len(result["current_dates"]) == 3
        for cd_str in result["current_dates"]:
            cd = date.fromisoformat(cd_str)
            aligned = result["weekday_alignments"][cd_str]
            for bd_str in aligned:
                bd = date.fromisoformat(bd_str)
                assert bd.weekday() == cd.weekday()

    def test_current_days_7_covers_full_week(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 35)
        result = select_seasonal_windows(
            rows, current_days=7, seasonal_weeks=3,
        )
        assert len(result["current_dates"]) == 7
        weekdays_seen = {
            date.fromisoformat(d).weekday() for d in result["current_dates"]
        }
        assert len(weekdays_seen) == 7

    def test_current_days_1_single_date(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert len(result["current_dates"]) == 1
        aligned = result["weekday_alignments"][result["current_dates"][0]]
        assert len(aligned) == 2


class TestMultipleCampaigns:
    def test_multiple_campaigns_same_date_preserved(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22, campaigns=3)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert len(result["current_rows"]) == 3
        assert len(result["baseline_rows"]) == 6
        campaign_ids = {
            r["campaign_id"] for r in result["current_rows"]
        }
        assert len(campaign_ids) == 3
        baseline_campaign_ids = {
            r["campaign_id"] for r in result["baseline_rows"]
        }
        assert len(baseline_campaign_ids) == 3

    def test_single_campaign(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22, campaigns=1)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert len(result["current_rows"]) == 1


class TestInsufficientHistory:
    def test_insufficient_weeks_returns_warning(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 7)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=4,
        )
        assert result["warning"] == "insufficient_same_weekday_history"
        assert result["baseline_rows"] == []
        assert result["method"] == "seasonal_weekday"

    def test_insufficient_history_current_rows_still_returned(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 7)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=4,
        )
        assert len(result["current_rows"]) == 1
        assert len(result["current_dates"]) == 1

    def test_exact_weeks_no_warning(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=4,
        )
        assert result["warning"] is None
        assert len(result["baseline_rows"]) > 0

    def test_warning_result_not_usable_baseline(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 7)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=4,
        )
        assert result["warning"] is not None
        assert len(result["baseline_rows"]) == 0


class TestInvalidInput:
    @pytest.mark.parametrize(
        ("rows", "current_days", "seasonal_weeks", "message"),
        [
            ([], 1, 1, "runtime_rows must not be empty"),
            ([{"payload": "no date"}], 1, 1, "must include date"),
            ([{"date": "not-a-date"}], 1, 1, "invalid ISO date"),
            ([{"date": "2026-01-01"}], 0, 1, "current_days must be at least 1"),
            ([{"date": "2026-01-01"}], 1, 0, "seasonal_weeks must be at least 1"),
        ],
    )
    def test_invalid_inputs_raise_errors(
        self, rows, current_days, seasonal_weeks, message,
    ):
        with pytest.raises(ValueError, match=message):
            select_seasonal_windows(
                rows,
                current_days=current_days,
                seasonal_weeks=seasonal_weeks,
            )

    def test_not_enough_unique_dates_for_current_window(self):
        rows = [
            {"date": "2026-01-01", "v": 1},
            {"date": "2026-01-01", "v": 2},
        ]
        with pytest.raises(ValueError, match="not enough unique dates"):
            select_seasonal_windows(rows, current_days=2, seasonal_weeks=1)


class TestHiddenMetadataRejection:
    @pytest.mark.parametrize(
        "forbidden_field",
        [
            "true_conversions",
            "scenario_id",
            "injection_window",
            "hidden_ground_truth",
            "ground_truth",
            "acceptable_outputs",
            "primary_hidden_driver",
        ],
    )
    def test_forbidden_field_raises_error(self, forbidden_field):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22)
        rows.append({
            "date": mon.isoformat(),
            "campaign_id": "campaign_001",
            forbidden_field: "leaked",
        })
        with pytest.raises(ValueError, match="forbidden field"):
            select_seasonal_windows(
                rows, current_days=1, seasonal_weeks=2,
            )

    def test_clean_rows_no_error(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert result["warning"] is None


class TestNoFutureRows:
    def test_baseline_dates_are_before_current(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=3,
        )
        latest_current = max(
            date.fromisoformat(d) for d in result["current_dates"]
        )
        for bd_str in result["baseline_dates"]:
            bd = date.fromisoformat(bd_str)
            assert bd < latest_current

    def test_no_rows_after_current_used(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=3,
        )
        current_max = max(
            date.fromisoformat(d) for d in result["current_dates"]
        )
        for row in result["baseline_rows"]:
            row_date = date.fromisoformat(row["date"])
            assert row_date <= current_max


class TestOutputContract:
    def test_output_keys(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=3,
        )
        expected_keys = {
            "baseline_rows",
            "current_rows",
            "baseline_dates",
            "current_dates",
            "weekday_alignments",
            "method",
            "warning",
        }
        assert set(result.keys()) == expected_keys

    def test_method_is_seasonal_weekday(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert result["method"] == "seasonal_weekday"

    def test_warning_none_when_sufficient(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 22)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=2,
        )
        assert result["warning"] is None

    def test_warning_set_when_insufficient(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 7)
        result = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=4,
        )
        assert result["warning"] == "insufficient_same_weekday_history"

    def test_weekday_alignments_keys_are_current_dates(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result = select_seasonal_windows(
            rows, current_days=3, seasonal_weeks=3,
        )
        assert set(result["weekday_alignments"].keys()) == set(
            result["current_dates"]
        )


class TestDeterminism:
    def test_same_input_same_output(self):
        mon = date(2026, 1, 5)
        rows = _rows_from_dates(mon, 29)
        result1 = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=3,
        )
        result2 = select_seasonal_windows(
            rows, current_days=1, seasonal_weeks=3,
        )
        assert result1["baseline_dates"] == result2["baseline_dates"]
        assert result1["current_dates"] == result2["current_dates"]
        assert (
            result1["weekday_alignments"]
            == result2["weekday_alignments"]
        )
        assert result1["warning"] == result2["warning"]

    def test_date_objects_and_strings_produce_same_result(self):
        mon = date(2026, 1, 5)
        rows_str = _rows_from_dates(mon, 22)
        rows_date = [
            {**row, "date": date.fromisoformat(row["date"])}
            for row in rows_str
        ]
        result_str = select_seasonal_windows(
            rows_str, current_days=1, seasonal_weeks=2,
        )
        result_date = select_seasonal_windows(
            rows_date, current_days=1, seasonal_weeks=2,
        )
        assert result_str["baseline_dates"] == result_date["baseline_dates"]
        assert result_str["current_dates"] == result_date["current_dates"]


class TestNoExternalDependencies:
    def test_no_database_imports(self):
        import adops_agent.data.seasonal_baseline as mod
        source = open(mod.__file__, encoding="utf-8").read()
        assert "sqlite" not in source.lower()
        assert "psycopg" not in source.lower()
        assert "sqlalchemy" not in source.lower()

    def test_no_network_imports(self):
        import adops_agent.data.seasonal_baseline as mod
        source = open(mod.__file__, encoding="utf-8").read()
        assert "requests" not in source
        assert "urllib" not in source
        assert "socket" not in source