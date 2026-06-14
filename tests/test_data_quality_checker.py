"""Tests for deterministic reported-conversion quality checks."""

import pytest

from adops_agent.tools.data_quality_checker import check_data_quality


FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "confirmed_cause",
    "root_cause",
    "claim",
    "claims",
    "action",
    "actions",
}


class RuntimeEvidence(dict):
    """Fail if the checker reads evaluation-only scenario metadata."""

    forbidden_keys = {
        "true_conversions",
        "ground_truth",
        "scenario_id",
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

    def get(self, key, default=None):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().get(key, default)


def _metric_evidence(
    *,
    baseline_impressions=1000,
    baseline_clicks=200,
    baseline_conversions=40,
    baseline_cost=400,
    current_impressions=1000,
    current_clicks=200,
    current_conversions=36,
    current_cost=400,
    baseline_cvr=0.20,
    current_cvr=0.18,
):
    sample_size = {
        "baseline": {
            "impressions": baseline_impressions,
            "clicks": baseline_clicks,
            "reported_conversions": baseline_conversions,
            "cost": baseline_cost,
        },
        "current": {
            "impressions": current_impressions,
            "clicks": current_clicks,
            "reported_conversions": current_conversions,
            "cost": current_cost,
        },
    }
    return [
        RuntimeEvidence(
            evidence_id="ev_metric_cvr",
            source_tool="metric_calculator",
            metric="cvr",
            baseline_value=baseline_cvr,
            current_value=current_cvr,
            sample_size=sample_size,
        ),
        RuntimeEvidence(
            evidence_id="ev_metric_cpa",
            source_tool="metric_calculator",
            metric="cpa",
            baseline_value=10,
            current_value=11,
            sample_size=sample_size,
        ),
    ]


def test_normal_case_returns_normal():
    result = check_data_quality(_metric_evidence())

    assert result["data_quality_status"] == "normal"
    assert result["candidate_status"] is None


def test_zero_conversions_with_active_traffic_is_suspicious():
    result = check_data_quality(
        _metric_evidence(
            current_conversions=0,
            current_cvr=0,
        )
    )

    assert result["data_quality_status"] == "suspicious"
    assert result["candidate_status"] == "data_quality_blocked"
    assert "zero" in result["reason"].lower()


def test_zero_conversions_without_active_traffic_is_insufficient():
    result = check_data_quality(
        _metric_evidence(
            current_impressions=0,
            current_clicks=0,
            current_conversions=0,
            current_cost=0,
            current_cvr=None,
        )
    )

    assert result["data_quality_status"] == "insufficient_signal"
    assert result["candidate_status"] is None
    assert "no active traffic or spend" in result["reason"].lower()


def test_partial_abnormal_decline_is_suspicious():
    result = check_data_quality(
        _metric_evidence(
            current_conversions=16,
            current_cvr=0.08,
        )
    )

    assert result["data_quality_status"] == "suspicious"
    assert result["candidate_status"] == "data_quality_blocked"
    assert "declined materially" in result["reason"]


@pytest.mark.parametrize(
    ("baseline_conversions", "baseline_clicks"),
    [
        (19, 200),
        (40, 99),
    ],
)
def test_insufficient_baseline_sample_returns_insufficient_signal(
    baseline_conversions,
    baseline_clicks,
):
    result = check_data_quality(
        _metric_evidence(
            baseline_conversions=baseline_conversions,
            baseline_clicks=baseline_clicks,
            current_conversions=5,
            current_cvr=0.05,
        )
    )

    assert result["data_quality_status"] == "insufficient_signal"
    assert result["candidate_status"] is None


@pytest.mark.parametrize(
    "evidence",
    [
        [],
        [RuntimeEvidence(metric="cvr", sample_size=None)],
        _metric_evidence(baseline_cvr=0, current_cvr=0.05),
        _metric_evidence(baseline_cvr=None, current_cvr=0.05),
    ],
)
def test_missing_none_or_zero_baseline_is_safe(evidence):
    result = check_data_quality(evidence)

    assert result["data_quality_status"] == "insufficient_signal"
    assert result["candidate_status"] is None


def test_output_is_structured_traceable_and_not_final_policy():
    evidence = _metric_evidence()

    first = check_data_quality(evidence)
    second = check_data_quality(evidence)

    assert first == second
    assert set(first) == {
        "evidence_id",
        "source_tool",
        "data_quality_status",
        "reason",
        "candidate_status",
        "supporting_evidence_ids",
        "sample_size",
    }
    assert first["evidence_id"] == "ev_data_quality_normal"
    assert first["source_tool"] == "data_quality_checker"
    assert first["supporting_evidence_ids"] == [
        "ev_metric_cvr",
        "ev_metric_cpa",
    ]
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(first)


def test_hidden_metadata_is_not_needed_or_read():
    result = check_data_quality(_metric_evidence())

    assert result["data_quality_status"] == "normal"
