"""Basic device-level localization for reported-conversion shortfalls."""

from collections.abc import Mapping, Sequence
from typing import Any


MIN_BASELINE_CLICKS = 100
MIN_CURRENT_CLICKS = 100
MIN_BASELINE_REPORTED_CONVERSIONS = 20
MIN_TOP_CONTRIBUTION = 0.60
MIN_CONTRIBUTION_MARGIN = 0.15

REQUIRED_FIELDS = ("device", "clicks", "reported_conversions")


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _aggregate_by_device(
    rows: Sequence[Mapping[str, Any]],
) -> dict[str, dict[str, float]] | None:
    totals: dict[str, dict[str, float]] = {}
    for row in rows:
        values = {field: row.get(field) for field in REQUIRED_FIELDS}
        device = values["device"]
        clicks = values["clicks"]
        conversions = values["reported_conversions"]
        if (
            not isinstance(device, str)
            or not device
            or not _is_number(clicks)
            or not _is_number(conversions)
            or clicks < 0
            or conversions < 0
        ):
            return None

        device_totals = totals.setdefault(
            device,
            {"clicks": 0.0, "reported_conversions": 0.0},
        )
        device_totals["clicks"] += float(clicks)
        device_totals["reported_conversions"] += float(conversions)
    return totals


def _sample_size(
    baseline: Mapping[str, Mapping[str, float]],
    current: Mapping[str, Mapping[str, float]],
) -> dict[str, dict[str, dict[str, float]]]:
    devices = sorted(set(baseline) | set(current))
    return {
        device: {
            "baseline": dict(
                baseline.get(
                    device,
                    {"clicks": 0.0, "reported_conversions": 0.0},
                )
            ),
            "current": dict(
                current.get(
                    device,
                    {"clicks": 0.0, "reported_conversions": 0.0},
                )
            ),
        }
        for device in devices
    }


def _base_result(
    *,
    reason: str,
    sample_size: dict[str, dict[str, dict[str, float]]],
    contribution_by_device: dict[str, float] | None = None,
) -> dict[str, Any]:
    return {
        "evidence_id": "ev_segment_device_inconclusive",
        "source_tool": "segment_analyzer",
        "dimension": "device",
        "localization_status": "INCONCLUSIVE",
        "top_contributor": None,
        "contribution": None,
        "contribution_by_device": contribution_by_device or {},
        "sample_size": sample_size,
        "reliability": "low",
        "reason": reason,
    }


def analyze_device_segments(
    baseline_rows: Sequence[Mapping[str, Any]],
    current_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Localize a conversion shortfall by device without causal claims."""
    if not baseline_rows or not current_rows:
        return _base_result(
            reason="Baseline and current rows are both required.",
            sample_size={},
        )

    baseline = _aggregate_by_device(baseline_rows)
    current = _aggregate_by_device(current_rows)
    if baseline is None or current is None:
        return _base_result(
            reason=(
                "Every row must include a non-empty device and "
                "non-negative numeric clicks and reported_conversions."
            ),
            sample_size={},
        )

    sample_size = _sample_size(baseline, current)
    common_devices = sorted(set(baseline) & set(current))
    if not common_devices:
        return _base_result(
            reason="No device appears in both baseline and current rows.",
            sample_size=sample_size,
        )

    shortfall_by_device = {}
    for device in common_devices:
        baseline_values = baseline[device]
        current_values = current[device]
        baseline_clicks = baseline_values["clicks"]
        if baseline_clicks == 0 or current_values["clicks"] == 0:
            return _base_result(
                reason=(
                    "Device CVR cannot be compared when baseline or "
                    "current clicks are zero."
                ),
                sample_size=sample_size,
            )

        baseline_cvr = (
            baseline_values["reported_conversions"] / baseline_clicks
        )
        expected_current_conversions = (
            current_values["clicks"] * baseline_cvr
        )
        shortfall_by_device[device] = max(
            expected_current_conversions
            - current_values["reported_conversions"],
            0.0,
        )

    total_shortfall = sum(shortfall_by_device.values())
    if total_shortfall == 0:
        return _base_result(
            reason="No measurable device-level conversion shortfall exists.",
            sample_size=sample_size,
        )

    contribution_by_device = {
        device: shortfall / total_shortfall
        for device, shortfall in sorted(shortfall_by_device.items())
    }
    ranked = sorted(
        contribution_by_device.items(),
        key=lambda item: (-item[1], item[0]),
    )
    top_device, top_contribution = ranked[0]
    second_contribution = ranked[1][1] if len(ranked) > 1 else 0.0
    top_sample = sample_size[top_device]
    sample_sufficient = (
        top_sample["baseline"]["clicks"] >= MIN_BASELINE_CLICKS
        and top_sample["current"]["clicks"] >= MIN_CURRENT_CLICKS
        and top_sample["baseline"]["reported_conversions"]
        >= MIN_BASELINE_REPORTED_CONVERSIONS
    )

    if not sample_sufficient:
        return _base_result(
            reason=(
                "The leading device does not meet the local sample "
                "requirements for strong localization."
            ),
            sample_size=sample_size,
            contribution_by_device=contribution_by_device,
        )

    if (
        top_contribution < MIN_TOP_CONTRIBUTION
        or top_contribution - second_contribution
        < MIN_CONTRIBUTION_MARGIN
    ):
        return _base_result(
            reason=(
                "Device contributions are too close for strong "
                "localization."
            ),
            sample_size=sample_size,
            contribution_by_device=contribution_by_device,
        )

    return {
        "evidence_id": f"ev_segment_device_{top_device}",
        "source_tool": "segment_analyzer",
        "dimension": "device",
        "localization_status": "LOCALIZED",
        "top_contributor": top_device,
        "contribution": top_contribution,
        "contribution_by_device": contribution_by_device,
        "sample_size": sample_size,
        "reliability": "medium",
        "reason": (
            "This device has the largest sufficiently sampled share of "
            "the measured conversion shortfall."
        ),
    }
