"""Minimal local-CSV ETL for public dataset samples."""

from collections.abc import Mapping
import csv
from datetime import datetime
import math
from pathlib import Path
from typing import Any

import yaml

from .metrics_table import build_runtime_metrics_row


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "public_dataset_etl.yaml"
AGGREGATE_FIELDS = (
    "impressions",
    "clicks",
    "cost",
    "reported_conversions",
    "revenue",
)
INTEGER_FIELDS = frozenset(
    {"impressions", "clicks", "reported_conversions"}
)
REQUIRED_MAPPING_FIELDS = frozenset(
    {"date", "campaign_id", *AGGREGATE_FIELDS}
)
REQUIRED_DEFAULT_FIELDS = frozenset(
    {
        "ad_group_id",
        "ad_id",
        "creative_id",
        "audience_segment",
        "device",
        "geo",
        "placement",
        "landing_page",
        "tracking_health",
        "frequency",
    }
)
FORBIDDEN_OUTPUT_FIELDS = frozenset(
    {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "scenario_family",
        "injection_window",
        "injected_factors",
        "primary_hidden_driver",
        "secondary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    }
)


def _load_config(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    try:
        loaded = yaml.safe_load(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"ETL config could not be read: {source}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"ETL config contains invalid YAML: {source}") from exc

    if not isinstance(loaded, Mapping):
        raise ValueError("ETL config must be a mapping")
    if loaded.get("version") != 1:
        raise ValueError("ETL config version must be integer 1")

    dataset_name = loaded.get("dataset_name")
    date_format = loaded.get("date_format")
    field_mapping = loaded.get("field_mapping")
    runtime_defaults = loaded.get("runtime_defaults")
    if not isinstance(dataset_name, str) or not dataset_name.strip():
        raise ValueError("ETL config needs a non-empty dataset_name")
    if not isinstance(date_format, str) or not date_format.strip():
        raise ValueError("ETL config needs a non-empty date_format")
    if not isinstance(field_mapping, Mapping):
        raise ValueError("ETL config field_mapping must be a mapping")
    if set(field_mapping) != REQUIRED_MAPPING_FIELDS:
        missing = REQUIRED_MAPPING_FIELDS - set(field_mapping)
        extra = set(field_mapping) - REQUIRED_MAPPING_FIELDS
        details = []
        if missing:
            details.append("missing: " + ", ".join(sorted(missing)))
        if extra:
            details.append("unknown: " + ", ".join(sorted(extra)))
        raise ValueError("ETL field_mapping is invalid (" + "; ".join(details) + ")")
    if not all(
        isinstance(value, str) and value.strip()
        for value in field_mapping.values()
    ):
        raise ValueError("ETL field_mapping values must be non-empty strings")
    if len(set(field_mapping.values())) != len(field_mapping):
        raise ValueError("ETL field_mapping source columns must be unique")

    if not isinstance(runtime_defaults, Mapping):
        raise ValueError("ETL config runtime_defaults must be a mapping")
    if set(runtime_defaults) != REQUIRED_DEFAULT_FIELDS:
        missing = REQUIRED_DEFAULT_FIELDS - set(runtime_defaults)
        extra = set(runtime_defaults) - REQUIRED_DEFAULT_FIELDS
        details = []
        if missing:
            details.append("missing: " + ", ".join(sorted(missing)))
        if extra:
            details.append("unknown: " + ", ".join(sorted(extra)))
        raise ValueError(
            "ETL runtime_defaults is invalid (" + "; ".join(details) + ")"
        )
    for field in REQUIRED_DEFAULT_FIELDS - {"frequency"}:
        value = runtime_defaults[field]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"ETL runtime_defaults.{field} must be a non-empty string"
            )
    frequency = runtime_defaults["frequency"]
    if (
        not isinstance(frequency, (int, float))
        or isinstance(frequency, bool)
        or not math.isfinite(float(frequency))
        or frequency < 0
    ):
        raise ValueError(
            "ETL runtime_defaults.frequency must be a non-negative number"
        )

    return {
        "dataset_name": dataset_name,
        "date_format": date_format,
        "field_mapping": dict(field_mapping),
        "runtime_defaults": dict(runtime_defaults),
    }


def _parse_date(value: Any, *, date_format: str, row_number: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"CSV row {row_number} has empty date")
    try:
        parsed = datetime.strptime(value.strip(), date_format).date()
    except ValueError as exc:
        raise ValueError(
            f"CSV row {row_number} has invalid date: {value!r}"
        ) from exc
    return parsed.isoformat()


def _parse_number(field: str, value: Any, *, row_number: int) -> int | float:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"CSV row {row_number} has empty numeric field: {field}")
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"CSV row {row_number} has invalid numeric field {field}: {value!r}"
        ) from exc
    if not math.isfinite(number) or number < 0:
        raise ValueError(
            f"CSV row {row_number} has invalid numeric field {field}: {value!r}"
        )
    if field in INTEGER_FIELDS:
        if not number.is_integer():
            raise ValueError(
                f"CSV row {row_number} field {field} must be a whole number"
            )
        return int(number)
    return number


def _ratio(numerator: int | float, denominator: int | float) -> float | None:
    return numerator / denominator if denominator else None


def _build_output_row(
    *,
    date: str,
    campaign_id: str,
    totals: Mapping[str, int | float],
    runtime_defaults: Mapping[str, Any],
) -> dict[str, Any]:
    impressions = int(totals["impressions"])
    clicks = int(totals["clicks"])
    reported_conversions = int(totals["reported_conversions"])
    cost = round(float(totals["cost"]), 10)
    revenue = round(float(totals["revenue"]), 10)
    if clicks > impressions:
        raise ValueError(
            f"aggregated clicks exceed impressions for {campaign_id} on {date}"
        )
    if reported_conversions > clicks:
        raise ValueError(
            "aggregated reported_conversions exceed clicks for "
            f"{campaign_id} on {date}"
        )

    row = {
        "date": date,
        "campaign_id": campaign_id,
        **runtime_defaults,
        "frequency": float(runtime_defaults["frequency"]),
        "impressions": impressions,
        "clicks": clicks,
        "cost": cost,
        "reported_conversions": reported_conversions,
        "revenue": revenue,
        "ctr": _ratio(clicks, impressions),
        "cpc": _ratio(cost, clicks),
        "cvr": _ratio(reported_conversions, clicks),
        "cpa": _ratio(cost, reported_conversions),
        "roas": _ratio(revenue, cost),
    }
    leaked = set(row) & FORBIDDEN_OUTPUT_FIELDS
    if leaked:
        raise ValueError(
            "ETL output contains forbidden metadata: "
            + ", ".join(sorted(leaked))
        )
    return build_runtime_metrics_row(row)


def load_public_dataset_sample(
    csv_path: str | Path,
    *,
    config_path: str | Path = DEFAULT_CONFIG_PATH,
) -> list[dict[str, Any]]:
    """Read, aggregate, and validate one local public-dataset CSV sample."""
    source = Path(csv_path)
    if not source.is_file():
        raise ValueError(f"CSV sample does not exist: {source}")

    config = _load_config(config_path)
    mapping = config["field_mapping"]
    required_columns = set(mapping.values())
    grouped: dict[tuple[str, str], dict[str, int | float]] = {}

    try:
        handle = source.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise ValueError(f"CSV sample could not be read: {source}") from exc

    with handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV sample is empty")
        missing_columns = required_columns - set(reader.fieldnames)
        if missing_columns:
            raise ValueError(
                "CSV sample is missing required columns: "
                + ", ".join(sorted(missing_columns))
            )

        row_count = 0
        for row_number, source_row in enumerate(reader, start=2):
            row_count += 1
            date = _parse_date(
                source_row[mapping["date"]],
                date_format=config["date_format"],
                row_number=row_number,
            )
            campaign_value = source_row[mapping["campaign_id"]]
            if (
                not isinstance(campaign_value, str)
                or not campaign_value.strip()
            ):
                raise ValueError(f"CSV row {row_number} has empty campaign_id")
            campaign_id = campaign_value.strip()
            key = (campaign_id, date)
            totals = grouped.setdefault(
                key,
                {field: 0 for field in AGGREGATE_FIELDS},
            )
            for field in AGGREGATE_FIELDS:
                totals[field] += _parse_number(
                    field,
                    source_row[mapping[field]],
                    row_number=row_number,
                )

        if row_count == 0:
            raise ValueError("CSV sample contains headers but no data rows")

    return [
        _build_output_row(
            date=date,
            campaign_id=campaign_id,
            totals=grouped[(campaign_id, date)],
            runtime_defaults=config["runtime_defaults"],
        )
        for campaign_id, date in sorted(grouped, key=lambda key: (key[1], key[0]))
    ]
