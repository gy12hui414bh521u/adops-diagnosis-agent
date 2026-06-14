"""Tests for the in-memory runtime-visible Evidence Store."""

import pytest

from adops_agent.evidence.evidence_store import EvidenceStore


def _evidence(evidence_id="ev_metric_cpa", source_tool="metric_calculator"):
    return {
        "evidence_id": evidence_id,
        "source_tool": source_tool,
        "metric": "cpa",
        "current_value": 15,
        "baseline_value": 10,
        "sample_size": {
            "baseline": {"reported_conversions": 30},
            "current": {"reported_conversions": 25},
        },
    }


def test_add_and_get_legal_evidence():
    store = EvidenceStore()
    evidence = _evidence()

    store.add(evidence)

    assert len(store) == 1
    assert store.get("ev_metric_cpa") == evidence


def test_add_many_preserves_insertion_order():
    store = EvidenceStore()
    records = [
        _evidence("ev_metric_cpa", "metric_calculator"),
        {
            "evidence_id": "ev_alert_cpa_spike",
            "source_tool": "anomaly_detector",
            "alert_type": "CPA_SPIKE",
            "change_pct": 0.5,
        },
        {
            "evidence_id": "ev_data_quality_normal",
            "source_tool": "data_quality_checker",
            "data_quality_status": "normal",
        },
    ]

    store.add_many(records)

    assert [
        record["evidence_id"] for record in store.list_all()
    ] == [
        "ev_metric_cpa",
        "ev_alert_cpa_spike",
        "ev_data_quality_normal",
    ]


def test_missing_evidence_has_clear_error():
    store = EvidenceStore()

    with pytest.raises(
        KeyError,
        match="evidence_id not found: ev_missing",
    ):
        store.get("ev_missing")


def test_duplicate_id_is_rejected_even_for_identical_content():
    store = EvidenceStore()
    evidence = _evidence()
    store.add(evidence)

    with pytest.raises(
        ValueError,
        match="duplicate evidence_id: ev_metric_cpa",
    ):
        store.add(dict(evidence))


def test_add_many_is_atomic_when_batch_contains_duplicate():
    store = EvidenceStore()
    store.add(_evidence("ev_existing"))

    with pytest.raises(ValueError, match="duplicate evidence_id"):
        store.add_many(
            [
                _evidence("ev_new"),
                _evidence("ev_existing"),
            ]
        )

    assert [
        record["evidence_id"] for record in store.list_all()
    ] == ["ev_existing"]


@pytest.mark.parametrize(
    ("evidence", "error_type", "message"),
    [
        ([], TypeError, "evidence must be a dict"),
        (
            {"source_tool": "metric_calculator"},
            ValueError,
            "evidence_id must be a non-empty string",
        ),
        (
            {"evidence_id": "   ", "source_tool": "metric_calculator"},
            ValueError,
            "evidence_id must be a non-empty string",
        ),
        (
            {"evidence_id": "ev_1"},
            ValueError,
            "source_tool must be a non-empty string",
        ),
        (
            {"evidence_id": "ev_1", "source_tool": ""},
            ValueError,
            "source_tool must be a non-empty string",
        ),
    ],
)
def test_minimal_structure_validation(evidence, error_type, message):
    store = EvidenceStore()

    with pytest.raises(error_type, match=message):
        store.add(evidence)


def test_original_evidence_mutation_does_not_change_store():
    store = EvidenceStore()
    evidence = _evidence()
    store.add(evidence)

    evidence["metric"] = "changed"
    evidence["sample_size"]["current"]["reported_conversions"] = -1

    stored = store.get("ev_metric_cpa")
    assert stored["metric"] == "cpa"
    assert stored["sample_size"]["current"]["reported_conversions"] == 25


def test_returned_evidence_mutation_does_not_change_store():
    store = EvidenceStore()
    store.add(_evidence())

    returned = store.get("ev_metric_cpa")
    returned["metric"] = "changed"
    returned["sample_size"]["baseline"]["reported_conversions"] = -1

    stored = store.get("ev_metric_cpa")
    assert stored["metric"] == "cpa"
    assert stored["sample_size"]["baseline"]["reported_conversions"] == 30


@pytest.mark.parametrize(
    "hidden_field",
    [
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "scenario_family",
        "injection_window",
        "injected_factors",
        "primary_hidden_driver",
        "secondary_hidden_driver",
        "acceptable_outputs",
        "data_tier",
        "backbone_dataset",
    ],
)
def test_hidden_and_eval_metadata_is_rejected_recursively(hidden_field):
    store = EvidenceStore()
    evidence = _evidence()
    evidence["nested"] = {
        "items": [
            {
                "deeper": {
                    hidden_field: "forbidden",
                }
            }
        ]
    }

    with pytest.raises(
        ValueError,
        match=f"hidden or eval-only field: {hidden_field}",
    ):
        store.add(evidence)


def test_accepts_different_runtime_evidence_shapes():
    records = [
        _evidence(),
        {
            "evidence_id": "ev_alert_cpa_spike",
            "source_tool": "anomaly_detector",
            "alert_type": "CPA_SPIKE",
            "severity": "high",
        },
        {
            "evidence_id": "ev_data_quality_normal",
            "source_tool": "data_quality_checker",
            "data_quality_status": "normal",
            "candidate_status": None,
        },
        {
            "evidence_id": "ev_segment_device_mobile",
            "source_tool": "segment_analyzer",
            "dimension": "device",
            "top_contributor": "mobile",
            "contribution": 0.8,
        },
        {
            "evidence_id": "ev_reliability_high",
            "source_tool": "reliability_scorer",
            "reliability": "high",
            "reason_codes": ["sample_sufficient"],
        },
    ]
    store = EvidenceStore()

    store.add_many(records)

    assert store.list_all() == records
    for record in store.list_all():
        assert "claim" not in record
        assert "action" not in record
        assert "evidence_status" not in record
