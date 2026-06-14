"""Tests for basic device-level segment localization."""

import pytest

from adops_agent.tools.segment_analyzer import analyze_device_segments


FORBIDDEN_OUTPUT_FIELDS = {
    "root_cause",
    "confirmed_cause",
    "evidence_status",
    "claim",
    "claims",
    "action",
    "actions",
}


class RuntimeRow(dict):
    """Fail if device analysis reads hidden or unsupported dimensions."""

    forbidden_keys = {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
        "creative_id",
        "audience_segment",
        "campaign_id",
        "geo",
    }

    def __contains__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not inspect {key}")
        return super().__contains__(key)

    def __getitem__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().__getitem__(key)

    def get(self, key, default=None):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().get(key, default)


def _row(device, clicks, conversions):
    return RuntimeRow(
        device=device,
        clicks=clicks,
        reported_conversions=conversions,
    )


def test_dominant_device_is_localized_as_top_contributor():
    baseline = [
        _row("mobile", 200, 40),
        _row("desktop", 200, 40),
    ]
    current = [
        _row("mobile", 200, 10),
        _row("desktop", 200, 35),
    ]

    result = analyze_device_segments(baseline, current)

    assert result["localization_status"] == "LOCALIZED"
    assert result["top_contributor"] == "mobile"
    assert result["contribution"] == pytest.approx(30 / 35)
    assert result["contribution_by_device"] == {
        "desktop": pytest.approx(5 / 35),
        "mobile": pytest.approx(30 / 35),
    }
    assert result["reliability"] == "medium"


def test_low_sample_does_not_output_strong_localization():
    baseline = [
        _row("mobile", 50, 10),
        _row("desktop", 200, 40),
    ]
    current = [
        _row("mobile", 50, 1),
        _row("desktop", 200, 38),
    ]

    result = analyze_device_segments(baseline, current)

    assert result["localization_status"] == "INCONCLUSIVE"
    assert result["top_contributor"] is None
    assert result["contribution"] is None
    assert result["reliability"] == "low"


def test_close_contributors_return_inconclusive():
    baseline = [
        _row("mobile", 200, 40),
        _row("desktop", 200, 40),
    ]
    current = [
        _row("mobile", 200, 20),
        _row("desktop", 200, 22),
    ]

    result = analyze_device_segments(baseline, current)

    assert result["localization_status"] == "INCONCLUSIVE"
    assert result["top_contributor"] is None
    assert result["contribution"] is None
    assert result["contribution_by_device"]["mobile"] == pytest.approx(
        20 / 38
    )
    assert result["contribution_by_device"]["desktop"] == pytest.approx(
        18 / 38
    )


@pytest.mark.parametrize(
    ("baseline", "current"),
    [
        ([_row("mobile", 200, 40)], [RuntimeRow(device="mobile")]),
        ([_row("mobile", 0, 0)], [_row("mobile", 200, 10)]),
        ([_row("mobile", 200, 40)], [_row("mobile", 0, 0)]),
        ([], [_row("mobile", 200, 10)]),
    ],
)
def test_missing_fields_zero_denominators_and_empty_rows_are_safe(
    baseline,
    current,
):
    result = analyze_device_segments(baseline, current)

    assert result["localization_status"] == "INCONCLUSIVE"
    assert result["top_contributor"] is None
    assert result["reliability"] == "low"


def test_output_is_structured_noncausal_and_deterministic():
    baseline = [
        _row("mobile", 200, 40),
        _row("desktop", 200, 40),
    ]
    current = [
        _row("mobile", 200, 10),
        _row("desktop", 200, 35),
    ]

    first = analyze_device_segments(baseline, current)
    second = analyze_device_segments(baseline, current)

    assert first == second
    assert set(first) == {
        "evidence_id",
        "source_tool",
        "dimension",
        "localization_status",
        "top_contributor",
        "contribution",
        "contribution_by_device",
        "sample_size",
        "reliability",
        "reason",
    }
    assert first["source_tool"] == "segment_analyzer"
    assert first["dimension"] == "device"
    assert first["sample_size"]["mobile"] == {
        "baseline": {
            "clicks": 200.0,
            "reported_conversions": 40.0,
        },
        "current": {
            "clicks": 200.0,
            "reported_conversions": 10.0,
        },
    }
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(first)


def test_hidden_metadata_and_other_dimensions_are_not_read():
    result = analyze_device_segments(
        [_row("mobile", 200, 40), _row("desktop", 200, 40)],
        [_row("mobile", 200, 10), _row("desktop", 200, 35)],
    )

    assert result["top_contributor"] == "mobile"
