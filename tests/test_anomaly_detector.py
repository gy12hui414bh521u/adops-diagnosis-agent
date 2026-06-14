"""Tests for deterministic CPA alert detection."""

import pytest

from adops_agent.tools.anomaly_detector import detect_cpa_spike


FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "claim",
    "claims",
    "action",
    "actions",
    "p_value",
    "z_score",
    "statistical_significance",
}


class EvidenceOnlyRecord(dict):
    """Fail if the detector reads hidden scenario metadata."""

    forbidden_keys = {
        "scenario_id",
        "ground_truth",
        "injection_window",
        "primary_hidden_driver",
    }

    def __contains__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not inspect {key}")
        return super().__contains__(key)

    def __getitem__(self, key):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().__getitem__(key)


def _cpa_evidence(
    *,
    current_value,
    baseline_value,
    current_conversions=30,
    baseline_conversions=30,
):
    return EvidenceOnlyRecord(
        evidence_id="ev_metric_cpa",
        source_tool="metric_calculator",
        metric="cpa",
        current_value=current_value,
        baseline_value=baseline_value,
        sample_size={
            "baseline": {
                "impressions": 1000,
                "clicks": 100,
                "reported_conversions": baseline_conversions,
                "cost": 300,
            },
            "current": {
                "impressions": 1000,
                "clicks": 100,
                "reported_conversions": current_conversions,
                "cost": 300,
            },
        },
    )


def test_cpa_spike_triggers_with_correct_change_and_runbook_string():
    result = detect_cpa_spike(
        [_cpa_evidence(current_value=15, baseline_value=10)]
    )

    assert result == {
        "alert_type": "CPA_SPIKE",
        "metric": "cpa",
        "current_value": 15,
        "baseline_value": 10,
        "change_pct": pytest.approx(0.5),
        "severity": "high",
        "recommended_runbook": "cpa_spike",
        "sample_size_status": "sufficient",
    }
    assert isinstance(result["recommended_runbook"], str)
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(result)


def test_normal_change_does_not_trigger():
    result = detect_cpa_spike(
        [_cpa_evidence(current_value=11, baseline_value=10)]
    )

    assert result["alert_type"] is None
    assert result["change_pct"] == pytest.approx(0.1)
    assert result["severity"] is None
    assert result["recommended_runbook"] is None
    assert result["sample_size_status"] == "sufficient"


def test_low_sample_suppresses_alert():
    result = detect_cpa_spike(
        [
            _cpa_evidence(
                current_value=20,
                baseline_value=10,
                current_conversions=19,
            )
        ]
    )

    assert result["alert_type"] is None
    assert result["change_pct"] is None
    assert result["severity"] is None
    assert result["recommended_runbook"] is None
    assert result["sample_size_status"] == "low"


@pytest.mark.parametrize(
    ("current_value", "baseline_value"),
    [
        (None, 10),
        (10, None),
        (10, 0),
    ],
)
def test_uncomputable_values_are_handled_safely(
    current_value,
    baseline_value,
):
    result = detect_cpa_spike(
        [
            _cpa_evidence(
                current_value=current_value,
                baseline_value=baseline_value,
            )
        ]
    )

    assert result["alert_type"] is None
    assert result["change_pct"] is None
    assert result["severity"] is None
    assert result["recommended_runbook"] is None


@pytest.mark.parametrize(
    ("current_value", "expected_severity"),
    [
        (12.5, "medium"),
        (14.9, "medium"),
        (15.0, "high"),
        (20.0, "high"),
    ],
)
def test_severity_follows_change_thresholds(
    current_value,
    expected_severity,
):
    result = detect_cpa_spike(
        [
            _cpa_evidence(
                current_value=current_value,
                baseline_value=10,
            )
        ]
    )

    assert result["alert_type"] == "CPA_SPIKE"
    assert result["severity"] == expected_severity


def test_hidden_metadata_is_not_needed_or_read():
    record = _cpa_evidence(current_value=15, baseline_value=10)

    result = detect_cpa_spike([record])

    assert result["alert_type"] == "CPA_SPIKE"


def test_missing_cpa_evidence_returns_safe_no_alert():
    non_cpa_record = EvidenceOnlyRecord(
        metric="ctr",
        current_value=0.1,
        baseline_value=0.1,
        sample_size={},
    )

    result = detect_cpa_spike([non_cpa_record])

    assert result["alert_type"] is None
    assert result["metric"] == "cpa"
    assert result["change_pct"] is None
    assert result["sample_size_status"] == "unavailable"
