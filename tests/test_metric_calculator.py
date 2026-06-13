"""Tests for window-level metric evidence calculation."""

import pytest

from adops_agent.tools.metric_calculator import calculate_metric_evidence


FORBIDDEN_OUTPUT_FIELDS = {
    "change_pct",
    "severity",
    "reliability",
    "evidence_status",
}


class MetricOnlyRow(dict):
    """Test row that fails if metric calculation reads hidden metadata."""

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


def _row(
    *,
    impressions,
    clicks,
    cost,
    reported_conversions,
    revenue,
):
    return MetricOnlyRow(
        impressions=impressions,
        clicks=clicks,
        cost=cost,
        reported_conversions=reported_conversions,
        revenue=revenue,
    )


def _by_metric(evidence):
    return {record["metric"]: record for record in evidence}


def test_formulas_use_separate_baseline_and_current_aggregates():
    baseline_rows = [
        _row(
            impressions=100,
            clicks=10,
            cost=20,
            reported_conversions=2,
            revenue=50,
        ),
        _row(
            impressions=300,
            clicks=30,
            cost=60,
            reported_conversions=6,
            revenue=150,
        ),
    ]
    current_rows = [
        _row(
            impressions=200,
            clicks=40,
            cost=100,
            reported_conversions=5,
            revenue=250,
        ),
        _row(
            impressions=300,
            clicks=60,
            cost=150,
            reported_conversions=5,
            revenue=250,
        ),
    ]

    metrics = _by_metric(
        calculate_metric_evidence(baseline_rows, current_rows)
    )

    assert metrics["ctr"]["baseline_value"] == pytest.approx(40 / 400)
    assert metrics["ctr"]["current_value"] == pytest.approx(100 / 500)
    assert metrics["cpc"]["baseline_value"] == pytest.approx(80 / 40)
    assert metrics["cpc"]["current_value"] == pytest.approx(250 / 100)
    assert metrics["cvr"]["baseline_value"] == pytest.approx(8 / 40)
    assert metrics["cvr"]["current_value"] == pytest.approx(10 / 100)
    assert metrics["cpa"]["baseline_value"] == pytest.approx(80 / 8)
    assert metrics["cpa"]["current_value"] == pytest.approx(250 / 10)
    assert metrics["roas"]["baseline_value"] == pytest.approx(200 / 80)
    assert metrics["roas"]["current_value"] == pytest.approx(500 / 250)


def test_zero_denominators_return_none_without_division_errors():
    zero_row = _row(
        impressions=0,
        clicks=0,
        cost=0,
        reported_conversions=0,
        revenue=0,
    )

    metrics = _by_metric(calculate_metric_evidence([zero_row], [zero_row]))

    assert all(
        record["baseline_value"] is None
        and record["current_value"] is None
        for record in metrics.values()
    )


def test_evidence_structure_ids_and_sample_size_are_complete():
    baseline_rows = [
        _row(
            impressions=100,
            clicks=20,
            cost=40,
            reported_conversions=4,
            revenue=80,
        )
    ]
    current_rows = [
        _row(
            impressions=150,
            clicks=30,
            cost=75,
            reported_conversions=5,
            revenue=125,
        )
    ]

    first = calculate_metric_evidence(baseline_rows, current_rows)
    second = calculate_metric_evidence(baseline_rows, current_rows)

    assert first == second
    assert [record["evidence_id"] for record in first] == [
        "ev_metric_ctr",
        "ev_metric_cpc",
        "ev_metric_cvr",
        "ev_metric_cpa",
        "ev_metric_roas",
    ]
    for record in first:
        assert set(record) == {
            "evidence_id",
            "source_tool",
            "metric",
            "current_value",
            "baseline_value",
            "sample_size",
        }
        assert record["source_tool"] == "metric_calculator"
        assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(record)
        assert record["sample_size"] == {
            "baseline": {
                "impressions": 100.0,
                "clicks": 20.0,
                "reported_conversions": 4.0,
                "cost": 40.0,
            },
            "current": {
                "impressions": 150.0,
                "clicks": 30.0,
                "reported_conversions": 5.0,
                "cost": 75.0,
            },
        }


def test_hidden_metadata_is_not_needed_or_read():
    baseline = _row(
        impressions=100,
        clicks=10,
        cost=20,
        reported_conversions=2,
        revenue=40,
    )
    current = _row(
        impressions=100,
        clicks=10,
        cost=20,
        reported_conversions=2,
        revenue=40,
    )

    evidence = calculate_metric_evidence([baseline], [current])

    assert len(evidence) == 5


@pytest.mark.parametrize(
    ("baseline_rows", "current_rows", "message"),
    [
        ([], [_row(
            impressions=1,
            clicks=1,
            cost=1,
            reported_conversions=1,
            revenue=1,
        )], "baseline_rows must not be empty"),
        ([_row(
            impressions=1,
            clicks=1,
            cost=1,
            reported_conversions=1,
            revenue=1,
        )], [], "current_rows must not be empty"),
    ],
)
def test_empty_windows_have_clear_errors(
    baseline_rows,
    current_rows,
    message,
):
    with pytest.raises(ValueError, match=message):
        calculate_metric_evidence(baseline_rows, current_rows)
