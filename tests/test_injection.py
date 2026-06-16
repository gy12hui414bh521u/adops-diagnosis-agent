"""Tests for controlled semi-synthetic anomaly injection."""

import csv
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from adops_agent.data.injection import (
    DEFAULT_CONFIG_PATH,
    inject_semi_synthetic,
    load_injection_config,
)
from adops_agent.data.metrics_schema import RUNTIME_FIELDS, validate_fields
from adops_agent.data.metrics_table import build_runtime_metrics_row
from adops_agent.data.public_dataset_etl import (
    DEFAULT_CONFIG_PATH as DEFAULT_ETL_CONFIG_PATH,
    load_public_dataset_sample,
)


FORBIDDEN_RUNTIME_FIELDS = {
    "true_conversions",
    "ground_truth",
    "hidden_ground_truth",
    "scenario_id",
    "scenario_family",
    "injection_window",
    "injected_factors",
    "primary_hidden_driver",
    "secondary_hidden_driver",
    "acceptable_outputs",
    "affected_entities",
    "data_tier",
    "backbone_dataset",
}


def _runtime_row(
    day,
    *,
    campaign_id="campaign_a",
    device="mobile",
    impressions=100,
    clicks=20,
    conversions=10,
    cost=20.0,
    revenue=100.0,
):
    return build_runtime_metrics_row(
        {
            "date": day,
            "campaign_id": campaign_id,
            "ad_group_id": f"{campaign_id}_group",
            "ad_id": f"{campaign_id}_ad",
            "creative_id": f"{campaign_id}_creative",
            "audience_segment": "general",
            "device": device,
            "geo": "US",
            "placement": "feed",
            "landing_page": "/public-sample",
            "tracking_health": "unknown",
            "impressions": impressions,
            "clicks": clicks,
            "cost": cost,
            "reported_conversions": conversions,
            "revenue": revenue,
            "frequency": 1.2,
            "ctr": clicks / impressions if impressions else None,
            "cpc": cost / clicks if clicks else None,
            "cvr": conversions / clicks if clicks else None,
            "cpa": cost / conversions if conversions else None,
            "roas": revenue / cost if cost else None,
        }
    )


def _rows():
    return [
        _runtime_row("2026-02-01", device="mobile"),
        _runtime_row("2026-02-02", device="mobile"),
        _runtime_row("2026-02-02", device="desktop"),
        _runtime_row("2026-02-02", campaign_id="campaign_b", device="mobile"),
    ]


def _scenario(
    injection_type,
    *,
    factor=None,
    start="2026-02-02",
    end="2026-02-02",
    campaign_ids=None,
    segment_filter=None,
):
    value = {
        "scenario_family": injection_type.upper(),
        "injection_type": injection_type,
        "injection_window": {"start": start, "end": end},
        "selector": {
            "campaign_ids": (
                ["campaign_a"] if campaign_ids is None else campaign_ids
            ),
            "segment_filter": segment_filter or {},
        },
        "primary_hidden_driver": injection_type.upper(),
        "acceptable_outputs": ["needs_human_review"],
    }
    if factor is not None:
        value["factor"] = factor
    return value


def _write_config(tmp_path, scenarios):
    path = tmp_path / "injection.yaml"
    path.write_text(
        yaml.safe_dump(
            {"version": 1, "scenarios": scenarios},
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return path


def _inject(tmp_path, scenario, *, seed=7, rows=None):
    return inject_semi_synthetic(
        _rows() if rows is None else rows,
        scenario_id="test_scenario",
        config_path=_write_config(
            tmp_path,
            {"test_scenario": scenario},
        ),
        seed=seed,
    )


def test_cvr_drop_reduces_current_reported_conversions(tmp_path):
    result = _inject(tmp_path, _scenario("cvr_drop", factor=0.5))
    rows = result["runtime_rows"]

    baseline = next(row for row in rows if row["date"] == "2026-02-01")
    current = next(
        row
        for row in rows
        if row["date"] == "2026-02-02"
        and row["campaign_id"] == "campaign_a"
        and row["device"] == "mobile"
    )

    assert baseline["reported_conversions"] == 10
    assert current["reported_conversions"] == 5
    assert current["cvr"] == 5 / 20
    assert current["cpa"] == 20 / 5


def test_accepts_runtime_rows_produced_by_t032_etl(tmp_path):
    etl_config = yaml.safe_load(
        DEFAULT_ETL_CONFIG_PATH.read_text(encoding="utf-8")
    )
    mapping = etl_config["field_mapping"]
    csv_path = tmp_path / "public_sample.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(mapping.values()))
        writer.writeheader()
        writer.writerow(
            {
                mapping["date"]: "2026-02-02",
                mapping["campaign_id"]: "public_proxy_a",
                mapping["impressions"]: 100,
                mapping["clicks"]: 20,
                mapping["cost"]: 20,
                mapping["reported_conversions"]: 10,
                mapping["revenue"]: 100,
            }
        )
    etl_rows = load_public_dataset_sample(csv_path)
    scenario = _scenario(
        "cvr_drop",
        factor=0.5,
        campaign_ids=["public_proxy_a"],
    )

    result = _inject(tmp_path, scenario, rows=etl_rows)

    assert result["runtime_rows"][0]["reported_conversions"] == 5
    validate_fields(
        tuple(result["runtime_rows"][0]),
        mode="runtime",
        strict=True,
    )


def test_tracking_hard_failure_sets_reported_conversions_to_zero(tmp_path):
    result = _inject(tmp_path, _scenario("tracking_hard_failure"))
    affected = result["hidden_ground_truth"]["affected_entities"]
    current = result["runtime_rows"][1]

    assert current["reported_conversions"] == 0
    assert current["revenue"] == 0
    assert current["cvr"] == 0
    assert current["cpa"] is None
    assert affected["row_count"] == 2


def test_tracking_partial_failure_scales_reported_conversions(tmp_path):
    result = _inject(
        tmp_path,
        _scenario("tracking_partial_failure", factor=0.6),
    )
    current = result["runtime_rows"][1]

    assert current["reported_conversions"] == 6
    assert current["revenue"] == 60
    assert current["cvr"] == 6 / 20


def test_traffic_mix_shift_changes_only_selected_segment_and_is_reproducible(
    tmp_path,
):
    scenario = _scenario(
        "traffic_mix_shift",
        factor=1.5,
        campaign_ids=[],
        segment_filter={"device": "mobile"},
    )
    config_path = _write_config(tmp_path, {"mix": scenario})
    original = _rows()

    first = inject_semi_synthetic(
        original,
        scenario_id="mix",
        config_path=config_path,
        seed=11,
    )
    second = inject_semi_synthetic(
        original,
        scenario_id="mix",
        config_path=config_path,
        seed=11,
    )

    assert first == second
    mobile_current = first["runtime_rows"][1]
    desktop_current = first["runtime_rows"][2]
    assert mobile_current["impressions"] == 150
    assert mobile_current["clicks"] == 30
    assert mobile_current["cost"] == 30
    assert desktop_current == original[2]
    assert FORBIDDEN_RUNTIME_FIELDS.isdisjoint(mobile_current)


def test_traffic_mix_downscale_preserves_count_relationships(tmp_path):
    rows = [
        _runtime_row(
            "2026-02-02",
            impressions=1,
            clicks=1,
            conversions=1,
            cost=1,
            revenue=1,
        )
    ]

    result = _inject(
        tmp_path,
        _scenario("traffic_mix_shift", factor=0.5),
        rows=rows,
        seed=3,
    )
    row = result["runtime_rows"][0]

    assert 0 <= row["reported_conversions"] <= row["clicks"] <= row["impressions"]
    assert row["cost"] >= 0
    assert row["revenue"] >= 0


def test_runtime_rows_remain_strict_schema_without_hidden_metadata(tmp_path):
    result = _inject(tmp_path, _scenario("cvr_drop", factor=0.5))

    assert set(result) == {"runtime_rows", "hidden_ground_truth"}
    for row in result["runtime_rows"]:
        validate_fields(tuple(row), mode="runtime", strict=True)
        assert set(row) == set(RUNTIME_FIELDS)
        assert FORBIDDEN_RUNTIME_FIELDS.isdisjoint(row)


def test_hidden_ground_truth_records_injection_details(tmp_path):
    result = _inject(
        tmp_path,
        _scenario(
            "tracking_partial_failure",
            factor=0.6,
            segment_filter={"device": "mobile"},
        ),
        seed=19,
    )
    truth = result["hidden_ground_truth"]

    assert truth["scenario_id"] == "test_scenario"
    assert truth["scenario_family"] == "TRACKING_PARTIAL_FAILURE"
    assert truth["injection_type"] == "tracking_partial_failure"
    assert truth["injection_window"] == ["2026-02-02", "2026-02-02"]
    assert truth["primary_hidden_driver"] == "TRACKING_PARTIAL_FAILURE"
    assert truth["injected_factors"]["factor"] == 0.6
    assert truth["injected_factors"]["seed"] == 19
    assert truth["affected_entities"] == {
        "campaign_ids": ["campaign_a"],
        "segment_filter": {"device": "mobile"},
        "row_count": 1,
    }
    assert truth["acceptable_outputs"] == ["needs_human_review"]


def test_input_rows_are_not_modified(tmp_path):
    rows = _rows()
    original = deepcopy(rows)

    _inject(
        tmp_path,
        _scenario("tracking_hard_failure"),
        rows=rows,
    )

    assert rows == original


@pytest.mark.parametrize(
    ("scenario", "message"),
    [
        (
            _scenario("unknown_type", factor=0.5),
            "unsupported injection_type",
        ),
        (
            _scenario("cvr_drop", factor=1.0),
            "cvr_drop factor",
        ),
        (
            _scenario("tracking_partial_failure", factor=0.3),
            "tracking_partial_failure factor",
        ),
        (
            _scenario("traffic_mix_shift", factor=1.0),
            "traffic_mix_shift factor",
        ),
        (
            _scenario(
                "cvr_drop",
                factor=0.5,
                start="2026-02-03",
                end="2026-02-02",
            ),
            "window start exceeds end",
        ),
    ],
)
def test_invalid_config_has_clear_errors(tmp_path, scenario, message):
    config_path = _write_config(tmp_path, {"bad": scenario})

    with pytest.raises(ValueError, match=message):
        load_injection_config(config_path)


def test_missing_config_fields_have_clear_error(tmp_path):
    scenario = _scenario("cvr_drop", factor=0.5)
    del scenario["selector"]

    with pytest.raises(ValueError, match="missing fields: selector"):
        load_injection_config(_write_config(tmp_path, {"bad": scenario}))


def test_empty_input_has_clear_error(tmp_path):
    with pytest.raises(ValueError, match="non-empty sequence"):
        _inject(
            tmp_path,
            _scenario("cvr_drop", factor=0.5),
            rows=[],
        )


def test_input_with_missing_runtime_field_has_clear_error(tmp_path):
    row = _runtime_row("2026-02-02")
    del row["clicks"]

    with pytest.raises(ValueError, match="missing required fields: clicks"):
        _inject(
            tmp_path,
            _scenario("cvr_drop", factor=0.5),
            rows=[row],
        )


def test_window_or_selector_without_matching_rows_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="does not match any runtime rows"):
        _inject(
            tmp_path,
            _scenario(
                "cvr_drop",
                factor=0.5,
                start="2026-03-01",
                end="2026-03-02",
            ),
        )


def test_default_config_loads_all_supported_injection_types():
    scenarios = load_injection_config(DEFAULT_CONFIG_PATH)

    assert {
        scenario["injection_type"]
        for scenario in scenarios.values()
    } == {
        "cvr_drop",
        "tracking_hard_failure",
        "tracking_partial_failure",
        "traffic_mix_shift",
    }


def test_injection_has_no_download_llm_or_new_dependency():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root / "src" / "adops_agent" / "data" / "injection.py"
    ).read_text(encoding="utf-8").lower()

    for forbidden in (
        "import pandas",
        "from pandas",
        "pyarrow",
        "duckdb",
        "requests.",
        "urllib.request",
        "httpx",
        "urlopen",
        "download(",
        "deepseek",
        "openai",
        "llm",
    ):
        assert forbidden not in source


class TestM2RegressionBoundaryCases:
    """Additional boundary regression cases for T033 semi-synthetic injection.

    These tests cover gaps identified during T045: forbidden-field validation for
    injection types other than cvr_drop.
    """

    def test_tracking_hard_failure_no_forbidden_fields_in_runtime_rows(self, tmp_path):
        result = _inject(tmp_path, _scenario("tracking_hard_failure"))
        for row in result["runtime_rows"]:
            assert FORBIDDEN_RUNTIME_FIELDS.isdisjoint(row)

    def test_tracking_partial_failure_no_forbidden_fields_in_runtime_rows(self, tmp_path):
        result = _inject(
            tmp_path, _scenario("tracking_partial_failure", factor=0.6)
        )
        for row in result["runtime_rows"]:
            assert FORBIDDEN_RUNTIME_FIELDS.isdisjoint(row)

    def test_traffic_mix_shift_no_forbidden_fields_in_runtime_rows(self, tmp_path):
        scenario = _scenario(
            "traffic_mix_shift",
            factor=1.5,
            campaign_ids=[],
            segment_filter={"device": "mobile"},
        )
        result = _inject(tmp_path, scenario)
        for row in result["runtime_rows"]:
            assert FORBIDDEN_RUNTIME_FIELDS.isdisjoint(row)
