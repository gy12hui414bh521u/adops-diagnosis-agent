"""Seasonality-aware baseline: select weekday-aligned baseline rows.

This module provides a supplementary baseline method that aligns baseline
rows by day-of-week (e.g., Monday to Monday). It does NOT replace the
existing blind trailing baseline, does NOT aggregate metrics, and does NOT
make production-level seasonality claims.

Risk boundaries:
  - Never reads injection_window, scenario_id, ground_truth,
    true_conversions, primary_hidden_driver, acceptable_outputs,
    or hidden_ground_truth from runtime rows.
  - Never uses future dates (dates after the current window).
  - Never computes CTR/CVR/CPA/ROAS or replaces metric_calculator.
  - Output with warning="insufficient_same_weekday_history" MUST NOT be
    treated as a usable baseline.
"""

from collections.abc import Mapping, Sequence
from datetime import date, datetime, timedelta
from typing import Any

_FORBIDDEN_FIELDS = frozenset({
    "true_conversions",
    "scenario_id",
    "injection_window",
    "hidden_ground_truth",
    "ground_truth",
    "acceptable_outputs",
    "primary_hidden_driver",
})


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


def _check_forbidden_fields(row: Mapping[str, Any]) -> None:
    for key in row:
        if key in _FORBIDDEN_FIELDS:
            raise ValueError(
                f"runtime row contains forbidden field: {key}"
            )


def select_seasonal_windows(
    runtime_rows: Sequence[Mapping[str, Any]],
    *,
    current_days: int = 1,
    seasonal_weeks: int = 4,
) -> dict[str, Any]:
    """Select weekday-aligned baseline rows from runtime daily metrics.

    For each date in the current window (the most recent ``current_days``
    unique dates), finds the same weekday in each of the preceding
    ``seasonal_weeks`` weeks and collects all runtime rows on those dates
    as the baseline.

    Parameters
    ----------
    runtime_rows :
        Sequence of row mappings.  Each row **must** contain a ``date``
        key with an ISO date string, ``date``, or ``datetime`` value.
        Rows **must not** contain hidden/eval metadata fields (see
        ``_FORBIDDEN_FIELDS``).
    current_days :
        Number of most recent unique dates to treat as the current window.
        Must be at least 1.
    seasonal_weeks :
        Number of preceding weeks to look back for same-weekday baseline
        dates.  Must be at least 1.

    Returns
    -------
    dict with keys:
        baseline_rows  – rows whose dates are same-weekday baseline dates
        current_rows   – rows whose dates are in the current window
        baseline_dates – sorted ISO date strings for baseline dates
        current_dates  – sorted ISO date strings for current dates
        weekday_alignments – mapping from each current ISO date string to
            the list of same-weekday baseline ISO date strings
        method         – always ``"seasonal_weekday"``
        warning        – ``None`` if enough history exists, otherwise
            ``"insufficient_same_weekday_history"``

    If ``warning`` is set, ``baseline_rows`` is empty and the result
    MUST NOT be treated as a usable baseline.
    """
    if current_days < 1:
        raise ValueError("current_days must be at least 1")
    if seasonal_weeks < 1:
        raise ValueError("seasonal_weeks must be at least 1")
    if not runtime_rows:
        raise ValueError("runtime_rows must not be empty")

    dated_rows: list[tuple[date, Mapping[str, Any]]] = []
    for row in runtime_rows:
        if "date" not in row:
            raise ValueError("every runtime row must include date")
        _check_forbidden_fields(row)
        dated_rows.append((_normalize_date(row["date"]), row))

    unique_dates = sorted({row_date for row_date, _ in dated_rows})
    if len(unique_dates) < current_days:
        raise ValueError(
            f"not enough unique dates for current window: "
            f"need {current_days}, got {len(unique_dates)}"
        )

    current_dates = unique_dates[-current_days:]
    latest_date = current_dates[-1]

    weekday_alignments: dict[str, list[str]] = {}
    baseline_date_set: set[date] = set()

    insufficient = False
    for cd in current_dates:
        same_weekday_offsets: list[str] = []
        for week_offset in range(1, seasonal_weeks + 1):
            candidate = cd - timedelta(weeks=week_offset)
            if candidate > latest_date:
                insufficient = True
                continue
            if candidate not in set(unique_dates):
                insufficient = True
                continue
            same_weekday_offsets.append(candidate.isoformat())
            baseline_date_set.add(candidate)
        weekday_alignments[cd.isoformat()] = same_weekday_offsets

    sorted_rows = sorted(dated_rows, key=lambda item: item[0])
    current_date_set = set(current_dates)

    current_rows_result = [
        dict(row) for row_date, row in sorted_rows
        if row_date in current_date_set
    ]

    baseline_dates_sorted = sorted(baseline_date_set)

    if insufficient:
        return {
            "baseline_rows": [],
            "current_rows": current_rows_result,
            "baseline_dates": [
                d.isoformat() for d in baseline_dates_sorted
            ],
            "current_dates": [
                d.isoformat() for d in current_dates
            ],
            "weekday_alignments": weekday_alignments,
            "method": "seasonal_weekday",
            "warning": "insufficient_same_weekday_history",
        }

    baseline_rows_result = [
        dict(row) for row_date, row in sorted_rows
        if row_date in baseline_date_set
    ]

    return {
        "baseline_rows": baseline_rows_result,
        "current_rows": current_rows_result,
        "baseline_dates": [
            d.isoformat() for d in baseline_dates_sorted
        ],
        "current_dates": [
            d.isoformat() for d in current_dates
        ],
        "weekday_alignments": weekday_alignments,
        "method": "seasonal_weekday",
        "warning": None,
    }