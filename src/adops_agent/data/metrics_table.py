"""Helpers for building validated runtime daily_ad_metrics rows."""

from collections.abc import Mapping
from typing import Any

from .metrics_schema import RUNTIME_FIELDS, validate_fields


def build_runtime_metrics_row(values: Mapping[str, Any]) -> dict[str, Any]:
    """Return a runtime row after strict schema validation."""
    row = dict(values)
    validate_fields(tuple(row), mode="runtime", strict=True)
    return row
