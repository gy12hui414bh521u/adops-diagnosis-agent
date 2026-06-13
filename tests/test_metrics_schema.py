"""Tests for the daily_ad_metrics field contract."""

import pytest

from adops_agent.data.metrics_schema import (
    CANONICAL_FIELDS,
    EVAL_FIELDS,
    EVAL_ONLY_FIELDS,
    RUNTIME_FIELDS,
    validate_fields,
)


def test_runtime_required_fields_are_complete():
    validate_fields(RUNTIME_FIELDS, mode="runtime", strict=True)

    assert {
        "date",
        "campaign_id",
        "impressions",
        "clicks",
        "cost",
        "reported_conversions",
        "revenue",
    }.issubset(RUNTIME_FIELDS)


def test_missing_required_field_has_clear_error():
    incomplete_fields = tuple(
        field for field in RUNTIME_FIELDS if field != "campaign_id"
    )

    with pytest.raises(
        ValueError, match=r"missing required fields: campaign_id"
    ):
        validate_fields(incomplete_fields, mode="runtime")


def test_true_conversions_is_eval_only():
    assert EVAL_ONLY_FIELDS == ("true_conversions",)
    assert "true_conversions" not in RUNTIME_FIELDS
    assert "true_conversions" in EVAL_FIELDS
    assert "true_conversions" in CANONICAL_FIELDS


def test_runtime_rejects_eval_only_field():
    with pytest.raises(
        ValueError,
        match=r"runtime fields must not include eval-only fields: true_conversions",
    ):
        validate_fields(EVAL_FIELDS, mode="runtime")


def test_eval_fields_include_true_conversions():
    validate_fields(EVAL_FIELDS, mode="eval", strict=True)


def test_extra_fields_are_allowed_unless_strict():
    extended_fields = RUNTIME_FIELDS + ("platform_extension",)

    validate_fields(extended_fields, mode="runtime")

    with pytest.raises(ValueError, match=r"unknown fields: platform_extension"):
        validate_fields(extended_fields, mode="runtime", strict=True)
