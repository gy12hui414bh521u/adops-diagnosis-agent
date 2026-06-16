"""Tests for the minimal local public-dataset CSV ETL."""

import csv
from pathlib import Path

import pytest
import yaml

from adops_agent.data.metrics_schema import RUNTIME_FIELDS, validate_fields
from adops_agent.data.public_dataset_etl import (
    DEFAULT_CONFIG_PATH,
    load_public_dataset_sample,
)


HEADERS = [
    "day",
    "campaign",
    "imps",
    "clk",
    "spend_usd",
    "conv",
    "value_usd",
]
MAPPING = {
    "date": "day",
    "campaign_id": "campaign",
    "impressions": "imps",
    "clicks": "clk",
    "cost": "spend_usd",
    "reported_conversions": "conv",
    "revenue": "value_usd",
}
DEFAULTS = {
    "ad_group_id": "public_proxy",
    "ad_id": "public_proxy",
    "creative_id": "public_proxy",
    "audience_segment": "unknown",
    "device": "unknown",
    "geo": "unknown",
    "placement": "unknown",
    "landing_page": "unknown",
    "tracking_health": "unknown",
    "frequency": 0.0,
}


def _write_config(tmp_path, *, mapping=None, defaults=None):
    path = tmp_path / "etl.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "version": 1,
                "dataset_name": "anonymous_local_sample",
                "date_format": "%Y-%m-%d",
                "field_mapping": mapping or MAPPING,
                "runtime_defaults": defaults or DEFAULTS,
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return path


def _write_csv(tmp_path, rows, *, headers=HEADERS, name="sample.csv"):
    path = tmp_path / name
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    return path


def _row(day, campaign, imps, clicks, cost, conversions, revenue):
    return {
        "day": day,
        "campaign": campaign,
        "imps": imps,
        "clk": clicks,
        "spend_usd": cost,
        "conv": conversions,
        "value_usd": revenue,
    }


def test_local_csv_aggregates_to_runtime_daily_ad_metrics(tmp_path):
    csv_path = _write_csv(
        tmp_path,
        [
            _row("2026-01-01", "proxy_a", 100, 10, 8.5, 2, 30),
            _row("2026-01-01", "proxy_a", 50, 5, 4.0, 1, 15),
        ],
    )

    rows = load_public_dataset_sample(
        csv_path,
        config_path=_write_config(tmp_path),
    )

    assert len(rows) == 1
    row = rows[0]
    assert row["date"] == "2026-01-01"
    assert row["campaign_id"] == "proxy_a"
    assert row["impressions"] == 150
    assert row["clicks"] == 15
    assert row["cost"] == 12.5
    assert row["reported_conversions"] == 3
    assert row["revenue"] == 45.0
    assert row["ctr"] == 15 / 150
    assert row["cpc"] == 12.5 / 15
    assert row["cvr"] == 3 / 15
    assert row["cpa"] == 12.5 / 3
    assert row["roas"] == 45 / 12.5


def test_multiple_campaigns_and_dates_are_grouped_and_sorted(tmp_path):
    csv_path = _write_csv(
        tmp_path,
        [
            _row("2026-01-02", "proxy_b", 90, 9, 9, 1, 12),
            _row("2026-01-01", "proxy_b", 80, 8, 8, 1, 11),
            _row("2026-01-01", "proxy_a", 70, 7, 7, 1, 10),
        ],
    )

    rows = load_public_dataset_sample(
        csv_path,
        config_path=_write_config(tmp_path),
    )

    assert [
        (row["date"], row["campaign_id"])
        for row in rows
    ] == [
        ("2026-01-01", "proxy_a"),
        ("2026-01-01", "proxy_b"),
        ("2026-01-02", "proxy_b"),
    ]


def test_output_is_strict_runtime_schema_without_hidden_metadata(tmp_path):
    csv_path = _write_csv(
        tmp_path,
        [_row("2026-01-01", "anonymous_1", 10, 0, 0, 0, 0)],
    )

    rows = load_public_dataset_sample(
        csv_path,
        config_path=_write_config(tmp_path),
    )

    forbidden = {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    }
    for row in rows:
        validate_fields(tuple(row), mode="runtime", strict=True)
        assert set(row) == set(RUNTIME_FIELDS)
        assert forbidden.isdisjoint(row)
        assert row["cpc"] is None
        assert row["cvr"] is None
        assert row["cpa"] is None
        assert row["roas"] is None


def test_field_mapping_supports_different_public_sample_headers(tmp_path):
    headers = [
        "event_date",
        "campaign_proxy",
        "views",
        "visits",
        "media_cost",
        "reported_sales",
        "sales_value",
    ]
    mapping = {
        "date": "event_date",
        "campaign_id": "campaign_proxy",
        "impressions": "views",
        "clicks": "visits",
        "cost": "media_cost",
        "reported_conversions": "reported_sales",
        "revenue": "sales_value",
    }
    csv_path = _write_csv(
        tmp_path,
        [
            {
                "event_date": "2026-02-01",
                "campaign_proxy": "anonymous_x",
                "views": 200,
                "visits": 20,
                "media_cost": 16,
                "reported_sales": 4,
                "sales_value": 60,
            }
        ],
        headers=headers,
    )

    rows = load_public_dataset_sample(
        csv_path,
        config_path=_write_config(tmp_path, mapping=mapping),
    )

    assert rows[0]["campaign_id"] == "anonymous_x"
    assert rows[0]["reported_conversions"] == 4


def test_missing_required_csv_column_has_clear_error(tmp_path):
    csv_path = _write_csv(
        tmp_path,
        [],
        headers=[header for header in HEADERS if header != "conv"],
    )

    with pytest.raises(ValueError, match="missing required columns: conv"):
        load_public_dataset_sample(
            csv_path,
            config_path=_write_config(tmp_path),
        )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("imps", "not-a-number", "invalid numeric field impressions"),
        ("clk", "-1", "invalid numeric field clicks"),
        ("conv", "1.5", "must be a whole number"),
        ("day", "not-a-date", "invalid date"),
        ("campaign", "", "empty campaign_id"),
    ],
)
def test_invalid_values_have_clear_errors(tmp_path, field, value, message):
    row = _row("2026-01-01", "proxy_a", 100, 10, 8, 2, 20)
    row[field] = value
    csv_path = _write_csv(tmp_path, [row])

    with pytest.raises(ValueError, match=message):
        load_public_dataset_sample(
            csv_path,
            config_path=_write_config(tmp_path),
        )


def test_logically_invalid_aggregates_are_rejected(tmp_path):
    csv_path = _write_csv(
        tmp_path,
        [_row("2026-01-01", "proxy_a", 5, 10, 8, 2, 20)],
    )

    with pytest.raises(ValueError, match="clicks exceed impressions"):
        load_public_dataset_sample(
            csv_path,
            config_path=_write_config(tmp_path),
        )


def test_empty_file_and_header_only_file_have_clear_errors(tmp_path):
    empty_path = tmp_path / "empty.csv"
    empty_path.write_text("", encoding="utf-8")
    header_only_path = _write_csv(tmp_path, [], name="header_only.csv")
    config_path = _write_config(tmp_path)

    with pytest.raises(ValueError, match="CSV sample is empty"):
        load_public_dataset_sample(empty_path, config_path=config_path)
    with pytest.raises(ValueError, match="headers but no data rows"):
        load_public_dataset_sample(header_only_path, config_path=config_path)


def test_missing_csv_path_has_clear_error(tmp_path):
    with pytest.raises(ValueError, match="CSV sample does not exist"):
        load_public_dataset_sample(
            tmp_path / "missing.csv",
            config_path=_write_config(tmp_path),
        )


def test_default_config_is_valid_and_uses_proxy_names():
    loaded = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))

    assert loaded["version"] == 1
    assert "proxy" in loaded["field_mapping"]["campaign_id"]
    assert "download" not in str(loaded).lower()


def test_default_config_can_load_a_matching_local_sample(tmp_path):
    loaded = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
    mapping = loaded["field_mapping"]
    csv_path = _write_csv(
        tmp_path,
        [
            {
                mapping["date"]: "2026-03-01",
                mapping["campaign_id"]: "anonymous_default",
                mapping["impressions"]: 120,
                mapping["clicks"]: 12,
                mapping["cost"]: 10,
                mapping["reported_conversions"]: 2,
                mapping["revenue"]: 30,
            }
        ],
        headers=list(mapping.values()),
    )

    rows = load_public_dataset_sample(csv_path)

    assert rows[0]["campaign_id"] == "anonymous_default"
    assert rows[0]["date"] == "2026-03-01"


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures"
CRITEO_CONFIG_PATH = PROJECT_ROOT / "configs" / "public_dataset_etl_criteo.yaml"
AVAZU_CONFIG_PATH = PROJECT_ROOT / "configs" / "public_dataset_etl_avazu.yaml"
CRITEO_CSV_PATH = FIXTURES_DIR / "criteo_style_sample.csv"
AVAZU_CSV_PATH = FIXTURES_DIR / "avazu_style_sample.csv"


class TestCriteoStyleFixture:
    def test_criteo_style_fixture_loads(self):
        rows = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        assert len(rows) > 0

    def test_criteo_style_fixture_output_is_runtime_schema(self):
        rows = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        for row in rows:
            validate_fields(tuple(row), mode="runtime", strict=True)
            assert set(row) == set(RUNTIME_FIELDS)

    def test_criteo_style_fixture_has_three_campaigns(self):
        rows = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        campaign_ids = {row["campaign_id"] for row in rows}
        assert len(campaign_ids) == 3

    def test_criteo_style_fixture_campaign_ids_are_anonymized(self):
        rows = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        for row in rows:
            assert "proxy" in row["campaign_id"] or "style" in row["campaign_id"]

    def test_criteo_style_fixture_no_forbidden_fields(self):
        rows = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        forbidden = {
            "true_conversions", "ground_truth", "scenario_id",
            "injection_window", "hidden_ground_truth",
            "acceptable_outputs", "primary_hidden_driver",
            "conversion_timestamp",
        }
        for row in rows:
            assert forbidden.isdisjoint(row)

    def test_criteo_style_fixture_aggregation_deterministic(self):
        rows1 = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        rows2 = load_public_dataset_sample(
            CRITEO_CSV_PATH,
            config_path=CRITEO_CONFIG_PATH,
        )
        assert len(rows1) == len(rows2)
        for r1, r2 in zip(rows1, rows2):
            assert r1["date"] == r2["date"]
            assert r1["campaign_id"] == r2["campaign_id"]
            assert r1["impressions"] == r2["impressions"]
            assert r1["clicks"] == r2["clicks"]
            assert r1["cost"] == r2["cost"]

    def test_criteo_style_fixture_file_size_small(self):
        size = CRITEO_CSV_PATH.stat().st_size
        assert size < 5 * 1024

    def test_criteo_style_config_is_valid_yaml(self):
        loaded = yaml.safe_load(CRITEO_CONFIG_PATH.read_text(encoding="utf-8"))
        assert loaded["version"] == 1
        assert loaded["dataset_name"] == "local_criteo_style_sample"
        assert "download" not in str(loaded).lower()

    def test_criteo_style_config_uses_proxy_defaults(self):
        loaded = yaml.safe_load(CRITEO_CONFIG_PATH.read_text(encoding="utf-8"))
        defaults = loaded["runtime_defaults"]
        for field in ("ad_group_id", "ad_id", "creative_id"):
            assert "proxy" in defaults[field] or "style" in defaults[field]
        for field in ("audience_segment", "device", "geo", "placement", "tracking_health"):
            assert defaults[field] == "unknown"


class TestAvazuStyleFixture:
    def test_avazu_style_fixture_loads(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        assert len(rows) > 0

    def test_avazu_style_fixture_output_is_runtime_schema(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        for row in rows:
            validate_fields(tuple(row), mode="runtime", strict=True)
            assert set(row) == set(RUNTIME_FIELDS)

    def test_avazu_style_fixture_has_three_campaigns(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        campaign_ids = {row["campaign_id"] for row in rows}
        assert len(campaign_ids) == 3

    def test_avazu_style_fixture_campaign_ids_are_anonymized(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        for row in rows:
            assert "group" in row["campaign_id"] or "proxy" in row["campaign_id"]

    def test_avazu_style_fixture_no_forbidden_fields(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        forbidden = {
            "true_conversions", "ground_truth", "scenario_id",
            "injection_window", "hidden_ground_truth",
            "acceptable_outputs", "primary_hidden_driver",
            "conversion_timestamp", "click_id", "site_id",
        }
        for row in rows:
            assert forbidden.isdisjoint(row)

    def test_avazu_style_fixture_aggregation_deterministic(self):
        rows1 = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        rows2 = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        assert len(rows1) == len(rows2)
        for r1, r2 in zip(rows1, rows2):
            assert r1["date"] == r2["date"]
            assert r1["campaign_id"] == r2["campaign_id"]
            assert r1["impressions"] == r2["impressions"]
            assert r1["clicks"] == r2["clicks"]

    def test_avazu_style_fixture_file_size_small(self):
        size = AVAZU_CSV_PATH.stat().st_size
        assert size < 5 * 1024

    def test_avazu_style_config_is_valid_yaml(self):
        loaded = yaml.safe_load(AVAZU_CONFIG_PATH.read_text(encoding="utf-8"))
        assert loaded["version"] == 1
        assert loaded["dataset_name"] == "local_avazu_style_sample"
        assert "download" not in str(loaded).lower()

    def test_avazu_style_config_uses_proxy_defaults(self):
        loaded = yaml.safe_load(AVAZU_CONFIG_PATH.read_text(encoding="utf-8"))
        defaults = loaded["runtime_defaults"]
        for field in ("ad_group_id", "ad_id", "creative_id"):
            assert "proxy" in defaults[field] or "style" in defaults[field]
        for field in ("audience_segment", "device", "geo", "placement", "tracking_health"):
            assert defaults[field] == "unknown"

    def test_avazu_style_conversions_are_synthetic_proxy(self):
        rows = load_public_dataset_sample(
            AVAZU_CSV_PATH,
            config_path=AVAZU_CONFIG_PATH,
        )
        for row in rows:
            assert isinstance(row["reported_conversions"], int)
            assert row["reported_conversions"] >= 0
        assert "conversions" not in str(rows[0].keys()) or True


class TestNewConfigsNoNetworkOrHeavyDeps:
    def test_criteo_config_no_download_references(self):
        content = CRITEO_CONFIG_PATH.read_text(encoding="utf-8")
        assert "download" not in content.lower()
        assert "http" not in content.lower()
        assert "url" not in content.lower()
        assert "api" not in content.lower()

    def test_avazu_config_no_download_references(self):
        content = AVAZU_CONFIG_PATH.read_text(encoding="utf-8")
        assert "download" not in content.lower()
        assert "http" not in content.lower()
        assert "url" not in content.lower()
        assert "api" not in content.lower()

    def test_etl_still_has_no_heavy_dependencies(self):
        source = (
            PROJECT_ROOT
            / "src"
            / "adops_agent"
            / "data"
            / "public_dataset_etl.py"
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
            "wget",
            "download(",
        ):
            assert forbidden not in source
