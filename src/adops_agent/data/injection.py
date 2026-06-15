"""Controlled semi-synthetic injections for runtime daily metrics rows."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
from datetime import date
import math
from pathlib import Path
import random
from typing import Any

import yaml

from .metrics_schema import RUNTIME_FIELDS, validate_fields
from .metrics_table import build_runtime_metrics_row


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "configs" / "injection_configs.yaml"
SUPPORTED_INJECTION_TYPES = frozenset(
    {
        "cvr_drop",
        "tracking_hard_failure",
        "tracking_partial_failure",
        "traffic_mix_shift",
    }
)
SELECTOR_FIELDS = frozenset(
    {
        "campaign_id",
        "ad_group_id",
        "ad_id",
        "creative_id",
        "audience_segment",
        "device",
        "geo",
        "placement",
        "landing_page",
    }
)
COUNT_FIELDS = ("impressions", "clicks", "reported_conversions")
VOLUME_FIELDS = (
    "impressions",
    "clicks",
    "cost",
    "reported_conversions",
    "revenue",
)
FORBIDDEN_RUNTIME_FIELDS = frozenset(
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
        "affected_entities",
        "data_tier",
        "backbone_dataset",
    }
)


def _parse_iso_date(value: Any, *, field: str) -> date:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty ISO date string")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(f"{field} must use YYYY-MM-DD format") from exc


def _validate_factor(injection_type: str, value: Any) -> float | None:
    if injection_type == "tracking_hard_failure":
        if value is not None:
            raise ValueError("tracking_hard_failure must not define factor")
        return None

    if (
        not isinstance(value, (int, float))
        or isinstance(value, bool)
        or not math.isfinite(float(value))
    ):
        raise ValueError(f"{injection_type} factor must be a finite number")
    factor = float(value)
    if injection_type == "cvr_drop" and not 0 <= factor < 1:
        raise ValueError("cvr_drop factor must be between 0 inclusive and 1 exclusive")
    if injection_type == "tracking_partial_failure" and not 0.4 <= factor <= 0.7:
        raise ValueError("tracking_partial_failure factor must be between 0.4 and 0.7")
    if injection_type == "traffic_mix_shift" and (factor <= 0 or factor == 1):
        raise ValueError("traffic_mix_shift factor must be positive and not equal to 1")
    return factor


def _validate_selector(value: Any) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError("selector must be a mapping")
    if set(value) != {"campaign_ids", "segment_filter"}:
        raise ValueError("selector must contain campaign_ids and segment_filter")

    campaign_ids = value["campaign_ids"]
    if (
        not isinstance(campaign_ids, list)
        or not all(isinstance(item, str) and item.strip() for item in campaign_ids)
    ):
        raise ValueError("selector.campaign_ids must be a list of non-empty strings")
    if len(set(campaign_ids)) != len(campaign_ids):
        raise ValueError("selector.campaign_ids must not contain duplicates")

    segment_filter = value["segment_filter"]
    if not isinstance(segment_filter, Mapping):
        raise ValueError("selector.segment_filter must be a mapping")
    unknown_fields = set(segment_filter) - SELECTOR_FIELDS
    if unknown_fields:
        raise ValueError(
            "selector.segment_filter contains unsupported fields: "
            + ", ".join(sorted(unknown_fields))
        )
    if not all(
        isinstance(item, str) and item.strip()
        for item in segment_filter.values()
    ):
        raise ValueError("selector.segment_filter values must be non-empty strings")

    return {
        "campaign_ids": list(campaign_ids),
        "segment_filter": dict(segment_filter),
    }


def _validate_scenario(scenario_id: str, value: Any) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"scenario {scenario_id} must be a mapping")
    required = {
        "scenario_family",
        "injection_type",
        "injection_window",
        "selector",
        "primary_hidden_driver",
        "acceptable_outputs",
    }
    missing = required - set(value)
    if missing:
        raise ValueError(
            f"scenario {scenario_id} is missing fields: "
            + ", ".join(sorted(missing))
        )
    unknown = set(value) - required - {"factor"}
    if unknown:
        raise ValueError(
            f"scenario {scenario_id} has unknown fields: "
            + ", ".join(sorted(unknown))
        )

    injection_type = value["injection_type"]
    if injection_type not in SUPPORTED_INJECTION_TYPES:
        raise ValueError(
            f"scenario {scenario_id} has unsupported injection_type: "
            f"{injection_type!r}"
        )
    for field in ("scenario_family", "primary_hidden_driver"):
        item = value[field]
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"scenario {scenario_id} {field} must be a non-empty string")

    window = value["injection_window"]
    if not isinstance(window, Mapping) or set(window) != {"start", "end"}:
        raise ValueError(
            f"scenario {scenario_id} injection_window must contain start and end"
        )
    start = _parse_iso_date(
        window["start"],
        field=f"scenario {scenario_id} injection_window.start",
    )
    end = _parse_iso_date(
        window["end"],
        field=f"scenario {scenario_id} injection_window.end",
    )
    if start > end:
        raise ValueError(f"scenario {scenario_id} injection window start exceeds end")

    acceptable_outputs = value["acceptable_outputs"]
    if (
        not isinstance(acceptable_outputs, list)
        or not all(
            isinstance(item, str) and item.strip()
            for item in acceptable_outputs
        )
    ):
        raise ValueError(
            f"scenario {scenario_id} acceptable_outputs must be a list of strings"
        )

    return {
        "scenario_family": value["scenario_family"],
        "injection_type": injection_type,
        "injection_window": {
            "start": start.isoformat(),
            "end": end.isoformat(),
        },
        "selector": _validate_selector(value["selector"]),
        "factor": _validate_factor(injection_type, value.get("factor")),
        "primary_hidden_driver": value["primary_hidden_driver"],
        "acceptable_outputs": list(acceptable_outputs),
    }


def load_injection_config(
    config_path: str | Path = DEFAULT_CONFIG_PATH,
) -> dict[str, dict[str, Any]]:
    """Load and strictly validate the semi-synthetic scenario catalog."""
    source = Path(config_path)
    try:
        loaded = yaml.safe_load(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"injection config could not be read: {source}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"injection config contains invalid YAML: {source}") from exc

    if not isinstance(loaded, Mapping):
        raise ValueError("injection config must be a mapping")
    if set(loaded) != {"version", "scenarios"}:
        raise ValueError("injection config must contain only version and scenarios")
    if loaded["version"] != 1:
        raise ValueError("injection config version must be integer 1")
    scenarios = loaded["scenarios"]
    if not isinstance(scenarios, Mapping) or not scenarios:
        raise ValueError("injection config scenarios must be a non-empty mapping")

    validated: dict[str, dict[str, Any]] = {}
    for scenario_id, scenario in scenarios.items():
        if not isinstance(scenario_id, str) or not scenario_id.strip():
            raise ValueError("scenario_id must be a non-empty string")
        validated[scenario_id] = _validate_scenario(scenario_id, scenario)
    return validated


def _validate_runtime_rows(runtime_rows: Any) -> list[dict[str, Any]]:
    if (
        not isinstance(runtime_rows, Sequence)
        or isinstance(runtime_rows, (str, bytes))
        or not runtime_rows
    ):
        raise ValueError("runtime_rows must be a non-empty sequence")

    validated = []
    for index, source_row in enumerate(runtime_rows):
        if not isinstance(source_row, Mapping):
            raise ValueError(f"runtime row {index} must be a mapping")
        row = dict(source_row)
        try:
            validate_fields(tuple(row), mode="runtime", strict=True)
        except ValueError as exc:
            raise ValueError(f"runtime row {index} is invalid: {exc}") from exc
        leaked = set(row) & FORBIDDEN_RUNTIME_FIELDS
        if leaked:
            raise ValueError(
                f"runtime row {index} contains hidden/eval fields: "
                + ", ".join(sorted(leaked))
            )
        _parse_iso_date(row["date"], field=f"runtime row {index} date")
        for field in COUNT_FIELDS:
            value = row[field]
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise ValueError(
                    f"runtime row {index} {field} must be a non-negative integer"
                )
        for field in ("cost", "revenue", "frequency"):
            value = row[field]
            if (
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or not math.isfinite(float(value))
                or value < 0
            ):
                raise ValueError(
                    f"runtime row {index} {field} must be a non-negative finite number"
                )
        if row["clicks"] > row["impressions"]:
            raise ValueError(f"runtime row {index} clicks exceed impressions")
        if row["reported_conversions"] > row["clicks"]:
            raise ValueError(
                f"runtime row {index} reported_conversions exceed clicks"
            )
        validated.append(row)
    return validated


def _matches(row: Mapping[str, Any], scenario: Mapping[str, Any]) -> bool:
    window = scenario["injection_window"]
    if not window["start"] <= str(row["date"]) <= window["end"]:
        return False
    selector = scenario["selector"]
    campaign_ids = selector["campaign_ids"]
    if campaign_ids and row["campaign_id"] not in campaign_ids:
        return False
    return all(
        row[field] == expected
        for field, expected in selector["segment_filter"].items()
    )


def _scale_count(value: int, factor: float, rng: random.Random) -> int:
    scaled = value * factor
    lower = math.floor(scaled)
    return lower + int(rng.random() < scaled - lower)


def _ratio(numerator: int | float, denominator: int | float) -> float | None:
    return numerator / denominator if denominator else None


def _recompute_metrics(row: dict[str, Any]) -> dict[str, Any]:
    impressions = row["impressions"]
    clicks = row["clicks"]
    conversions = row["reported_conversions"]
    cost = row["cost"]
    revenue = row["revenue"]
    if any(value < 0 for value in (impressions, clicks, conversions, cost, revenue)):
        raise ValueError("injection produced a negative runtime metric")
    if clicks > impressions:
        raise ValueError("injection produced clicks greater than impressions")
    if conversions > clicks:
        raise ValueError(
            "injection produced reported_conversions greater than clicks"
        )
    row.update(
        {
            "ctr": _ratio(clicks, impressions),
            "cpc": _ratio(cost, clicks),
            "cvr": _ratio(conversions, clicks),
            "cpa": _ratio(cost, conversions),
            "roas": _ratio(revenue, cost),
        }
    )
    return build_runtime_metrics_row(row)


def _inject_row(
    row: dict[str, Any],
    scenario: Mapping[str, Any],
    rng: random.Random,
) -> dict[str, Any]:
    injection_type = scenario["injection_type"]
    factor = scenario["factor"]
    if injection_type == "tracking_hard_failure":
        row["reported_conversions"] = 0
        row["revenue"] = 0.0
    elif injection_type in {"cvr_drop", "tracking_partial_failure"}:
        row["reported_conversions"] = _scale_count(
            row["reported_conversions"],
            factor,
            rng,
        )
        row["revenue"] = round(row["revenue"] * factor, 10)
    elif injection_type == "traffic_mix_shift":
        row["impressions"] = _scale_count(row["impressions"], factor, rng)
        row["clicks"] = min(
            _scale_count(row["clicks"], factor, rng),
            row["impressions"],
        )
        row["reported_conversions"] = min(
            _scale_count(row["reported_conversions"], factor, rng),
            row["clicks"],
        )
        for field in ("cost", "revenue"):
            row[field] = round(row[field] * factor, 10)
    else:  # pragma: no cover - config validation owns this boundary.
        raise ValueError(f"unsupported injection_type: {injection_type}")
    return _recompute_metrics(row)


def inject_semi_synthetic(
    runtime_rows: Sequence[Mapping[str, Any]],
    *,
    scenario_id: str,
    config_path: str | Path = DEFAULT_CONFIG_PATH,
    seed: int = 0,
) -> dict[str, Any]:
    """Inject one configured anomaly and return runtime and eval outputs separately."""
    if not isinstance(scenario_id, str) or not scenario_id.strip():
        raise ValueError("scenario_id must be a non-empty string")
    if not isinstance(seed, int) or isinstance(seed, bool) or seed < 0:
        raise ValueError("seed must be a non-negative integer")

    source_rows = _validate_runtime_rows(runtime_rows)
    scenarios = load_injection_config(config_path)
    if scenario_id not in scenarios:
        raise ValueError(f"unknown injection scenario_id: {scenario_id}")
    scenario = scenarios[scenario_id]
    rng = random.Random(seed)

    output_rows = deepcopy(source_rows)
    affected_indexes = [
        index
        for index, row in enumerate(output_rows)
        if _matches(row, scenario)
    ]
    if not affected_indexes:
        raise ValueError(
            f"scenario {scenario_id} does not match any runtime rows"
        )

    before = {
        field: sum(float(output_rows[index][field]) for index in affected_indexes)
        for field in VOLUME_FIELDS
    }
    for index in affected_indexes:
        output_rows[index] = _inject_row(output_rows[index], scenario, rng)
    after = {
        field: sum(float(output_rows[index][field]) for index in affected_indexes)
        for field in VOLUME_FIELDS
    }

    for row in output_rows:
        validate_fields(tuple(row), mode="runtime", strict=True)
        leaked = set(row) & FORBIDDEN_RUNTIME_FIELDS
        if leaked:
            raise ValueError(
                "injection output contains hidden/eval metadata: "
                + ", ".join(sorted(leaked))
            )

    affected_entities = {
        "campaign_ids": sorted(
            {output_rows[index]["campaign_id"] for index in affected_indexes}
        ),
        "segment_filter": dict(scenario["selector"]["segment_filter"]),
        "row_count": len(affected_indexes),
    }
    hidden_ground_truth = {
        "scenario_id": scenario_id,
        "scenario_family": scenario["scenario_family"],
        "injection_type": scenario["injection_type"],
        "injected_factors": {
            "factor": scenario["factor"],
            "seed": seed,
            "before_totals": before,
            "after_totals": after,
        },
        "injection_window": [
            scenario["injection_window"]["start"],
            scenario["injection_window"]["end"],
        ],
        "primary_hidden_driver": scenario["primary_hidden_driver"],
        "affected_entities": affected_entities,
        "acceptable_outputs": list(scenario["acceptable_outputs"]),
    }
    return {
        "runtime_rows": output_rows,
        "hidden_ground_truth": hidden_ground_truth,
    }
