"""Blind time-window selection for runtime daily metrics."""

from collections.abc import Mapping, Sequence
from datetime import date, datetime
from typing import Any


def _normalize_date(value: object) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as error:
            raise ValueError(f"invalid ISO date: {value}") from error
    raise ValueError("row date must be an ISO date string or date object")


def select_blind_windows(
    runtime_rows: Sequence[Mapping[str, Any]],
    *,
    current_days: int = 1,
    baseline_days: int = 7,
) -> dict[str, list[Any]]:
    """Split rows using only their most recent unique dates."""
    if current_days < 1:
        raise ValueError("current_days must be at least 1")
    if baseline_days < 1:
        raise ValueError("baseline_days must be at least 1")
    if not runtime_rows:
        raise ValueError("runtime_rows must not be empty")

    dated_rows: list[tuple[date, Mapping[str, Any]]] = []
    for row in runtime_rows:
        if "date" not in row:
            raise ValueError("every runtime row must include date")
        dated_rows.append((_normalize_date(row["date"]), row))

    unique_dates = sorted({row_date for row_date, _ in dated_rows})
    required_dates = current_days + baseline_days
    if len(unique_dates) < required_dates:
        raise ValueError(
            "not enough unique dates: "
            f"need {required_dates}, got {len(unique_dates)}"
        )

    current_dates = unique_dates[-current_days:]
    baseline_dates = unique_dates[
        -(current_days + baseline_days) : -current_days
    ]
    baseline_date_set = set(baseline_dates)
    current_date_set = set(current_dates)
    sorted_rows = sorted(dated_rows, key=lambda item: item[0])

    return {
        "baseline_rows": [
            row
            for row_date, row in sorted_rows
            if row_date in baseline_date_set
        ],
        "current_rows": [
            row
            for row_date, row in sorted_rows
            if row_date in current_date_set
        ],
        "baseline_dates": [
            selected_date.isoformat() for selected_date in baseline_dates
        ],
        "current_dates": [
            selected_date.isoformat() for selected_date in current_dates
        ],
    }
