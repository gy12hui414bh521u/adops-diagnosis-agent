"""Tests for deterministic global evidence reliability scoring."""

from pathlib import Path

from adops_agent.tools.reliability_scorer import score_reliability


FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "confidence",
    "claim",
    "claims",
    "action",
    "actions",
}


class RuntimeEvidence(dict):
    """Fail if scoring reads hidden metadata or T011 local reliability."""

    forbidden_keys = {
        "true_conversions",
        "ground_truth",
        "scenario_id",
        "injection_window",
        "primary_hidden_driver",
        "reliability",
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
    baseline_conversions=40,
    current_conversions=30,
):
    sample_size = {
        "baseline": {
            "impressions": 2000,
            "clicks": 400,
            "reported_conversions": baseline_conversions,
            "cost": 500,
        },
        "current": {
            "impressions": 2000,
            "clicks": 400,
            "reported_conversions": current_conversions,
            "cost": 500,
        },
    }
    return [
        RuntimeEvidence(
            evidence_id="ev_metric_cpa",
            source_tool="metric_calculator",
            metric="cpa",
            baseline_value=12.5,
            current_value=16.67,
            sample_size=sample_size,
        )
    ]


def _data_quality(status):
    return RuntimeEvidence(
        evidence_id=f"ev_data_quality_{status}",
        source_tool="data_quality_checker",
        data_quality_status=status,
    )


def _segment(status="LOCALIZED"):
    return RuntimeEvidence(
        evidence_id="ev_segment_device_mobile",
        source_tool="segment_analyzer",
        localization_status=status,
        top_contributor="mobile" if status == "LOCALIZED" else None,
    )


def test_sufficient_sample_and_normal_data_quality_is_high():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("normal"),
        _segment(),
    )

    assert result["reliability"] == "high"
    assert result["reason_codes"] == [
        "sample_sufficient",
        "data_quality_normal",
    ]


def test_low_sample_is_low():
    result = score_reliability(
        _metric_evidence(current_conversions=19),
        _data_quality("normal"),
    )

    assert result["reliability"] == "low"
    assert result["reason_codes"] == [
        "sample_insufficient",
        "data_quality_normal",
    ]


def test_insufficient_data_quality_signal_is_medium():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("insufficient_signal"),
    )

    assert result["reliability"] == "medium"
    assert "data_quality_insufficient" in result["reason_codes"]


def test_suspicious_data_quality_is_low():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("suspicious"),
    )

    assert result["reliability"] == "low"
    assert result["reason_codes"] == [
        "sample_sufficient",
        "data_quality_suspicious",
    ]


def test_tool_conflict_adds_reason_and_stays_low():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("suspicious"),
        _segment("LOCALIZED"),
    )

    assert result["reliability"] == "low"
    assert result["reason_codes"] == [
        "sample_sufficient",
        "data_quality_suspicious",
        "tool_conflict_segment_vs_data_quality",
    ]


def test_t011_local_reliability_is_not_read_or_inherited():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("normal"),
        _segment("LOCALIZED"),
    )

    assert result["reliability"] == "high"


def test_missing_or_malformed_evidence_safely_returns_low():
    missing_metric = score_reliability([], _data_quality("normal"))
    malformed_sample = score_reliability(
        [
            RuntimeEvidence(
                evidence_id="ev_metric_cpa",
                metric="cpa",
                sample_size=None,
            )
        ],
        _data_quality("normal"),
    )
    malformed_quality = score_reliability(
        _metric_evidence(),
        RuntimeEvidence(evidence_id="ev_data_quality_missing"),
    )

    for result in (missing_metric, malformed_sample, malformed_quality):
        assert result["reliability"] == "low"
        assert result["reason_codes"] == ["malformed_evidence"]


def test_output_is_structured_deterministic_and_not_policy():
    first = score_reliability(
        _metric_evidence(),
        _data_quality("normal"),
        _segment(),
    )
    second = score_reliability(
        _metric_evidence(),
        _data_quality("normal"),
        _segment(),
    )

    assert first == second
    assert set(first) == {
        "evidence_id",
        "source_tool",
        "reliability",
        "reason_codes",
        "supporting_evidence_ids",
    }
    assert first["evidence_id"] == "ev_reliability_high"
    assert first["source_tool"] == "reliability_scorer"
    assert first["supporting_evidence_ids"] == [
        "ev_metric_cpa",
        "ev_data_quality_normal",
        "ev_segment_device_mobile",
    ]
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(first)


def test_reliability_uses_simple_config_without_policy_engine_dependency():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root / "src" / "adops_agent" / "tools" / "reliability_scorer.py"
    ).read_text(encoding="utf-8").lower()

    assert (project_root / "configs" / "evidence_rules.yaml").is_file()
    assert "configs/rules" not in source
    assert "policy_engine" not in source
    assert "rule_loader" not in source
    assert "adops_agent.rules" not in source


def test_hidden_metadata_is_not_needed_or_read():
    result = score_reliability(
        _metric_evidence(),
        _data_quality("normal"),
        _segment(),
    )

    assert result["reliability"] == "high"
