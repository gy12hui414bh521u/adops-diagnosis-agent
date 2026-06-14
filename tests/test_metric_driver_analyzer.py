"""Tests for deterministic CPA metric-driver analysis."""

import pytest

from adops_agent.tools.metric_driver_analyzer import analyze_metric_driver


FORBIDDEN_OUTPUT_FIELDS = {
    "confirmed_cause",
    "possible_cause",
    "severity",
    "reliability",
    "evidence_status",
    "claim",
    "claims",
    "action",
    "actions",
}


class RuntimeEvidence(dict):
    """Fail if driver analysis reads hidden scenario metadata."""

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

    def get(self, key, default=None):
        if key in self.forbidden_keys:
            raise AssertionError(f"must not read {key}")
        return super().get(key, default)


def _metric(metric, baseline_value, current_value):
    return RuntimeEvidence(
        evidence_id=f"ev_metric_{metric}",
        source_tool="metric_calculator",
        metric=metric,
        baseline_value=baseline_value,
        current_value=current_value,
        sample_size={},
    )


def _evidence(*, cpa, cpc, cvr):
    return [
        _metric("cpa", *cpa),
        _metric("cpc", *cpc),
        _metric("cvr", *cvr),
    ]


def _cpa_spike_alert():
    return RuntimeEvidence(
        alert_type="CPA_SPIKE",
        metric="cpa",
    )


def test_cvr_drop_with_stable_cpc_is_metric_driver():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 15),
            cpc=(2, 2.1),
            cvr=(0.20, 0.12),
        ),
        _cpa_spike_alert(),
    )

    assert result["metric_driver"] == "CVR_DROP"
    assert result["cpa_change_pct"] == pytest.approx(0.50)
    assert result["cpc_change_pct"] == pytest.approx(0.05)
    assert result["cvr_change_pct"] == pytest.approx(-0.40)


def test_cpc_increase_is_metric_driver():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 14),
            cpc=(2, 2.6),
            cvr=(0.20, 0.19),
        ),
        _cpa_spike_alert(),
    )

    assert result["metric_driver"] == "CPC_INCREASE"
    assert result["cpc_change_pct"] == pytest.approx(0.30)


def test_material_cpc_and_cvr_changes_return_mixed_driver():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 18),
            cpc=(2, 2.5),
            cvr=(0.20, 0.14),
        ),
        _cpa_spike_alert(),
    )

    assert result["metric_driver"] == "MIXED_DRIVER"


def test_no_clear_driver_returns_inconclusive():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 13),
            cpc=(2, 2.3),
            cvr=(0.20, 0.18),
        ),
        _cpa_spike_alert(),
    )

    assert result["metric_driver"] == "INCONCLUSIVE"


@pytest.mark.parametrize(
    "evidence",
    [
        [
            RuntimeEvidence(metric="cpa"),
            _metric("cpc", 2, 2),
            _metric("cvr", 0.20, 0.10),
        ],
        [
            _metric("cpa", 10, 15),
            _metric("cpc", 2, 2),
        ],
        _evidence(
            cpa=(10, None),
            cpc=(2, 2),
            cvr=(0.20, 0.10),
        ),
        _evidence(
            cpa=(0, 10),
            cpc=(2, 2),
            cvr=(0.20, 0.10),
        ),
    ],
)
def test_missing_or_uncomputable_input_returns_inconclusive(evidence):
    result = analyze_metric_driver(evidence, _cpa_spike_alert())

    assert result["metric_driver"] == "INCONCLUSIVE"


def test_non_spike_alert_context_returns_inconclusive():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 15),
            cpc=(2, 2),
            cvr=(0.20, 0.10),
        ),
        RuntimeEvidence(alert_type=None),
    )

    assert result["metric_driver"] == "INCONCLUSIVE"


def test_output_is_traceable_without_evidence_store_or_causal_fields():
    evidence = _evidence(
        cpa=(10, 15),
        cpc=(2, 2),
        cvr=(0.20, 0.10),
    )

    first = analyze_metric_driver(evidence, _cpa_spike_alert())
    second = analyze_metric_driver(evidence, _cpa_spike_alert())

    assert first == second
    assert set(first) == {
        "evidence_id",
        "source_tool",
        "metric_driver",
        "driver_reason",
        "cpa_change_pct",
        "cpc_change_pct",
        "cvr_change_pct",
        "supporting_evidence_ids",
    }
    assert first["evidence_id"] == "ev_metric_driver_cvr_drop"
    assert first["source_tool"] == "metric_driver_analyzer"
    assert first["supporting_evidence_ids"] == [
        "ev_metric_cpa",
        "ev_metric_cpc",
        "ev_metric_cvr",
    ]
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(first)


def test_hidden_metadata_is_not_needed_or_read():
    result = analyze_metric_driver(
        _evidence(
            cpa=(10, 15),
            cpc=(2, 2),
            cvr=(0.20, 0.10),
        ),
        _cpa_spike_alert(),
    )

    assert result["metric_driver"] == "CVR_DROP"
