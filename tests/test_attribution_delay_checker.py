"""Tests for the minimal deterministic attribution delay risk checker."""

from copy import deepcopy

import pytest

from adops_agent.tools.attribution_delay_checker import (
    RISK_LEVELS,
    SOURCE_TOOL,
    check_attribution_delay,
)


def _metric_evidence(
    *,
    cvr_current=0.05,
    cvr_baseline=0.08,
    cpa_current=20.0,
    cpa_baseline=12.5,
    baseline_impressions=1000,
    current_impressions=1000,
    baseline_clicks=100,
    current_clicks=100,
    extra_evidence=None,
):
    evidence = [
        {
            "evidence_id": "ev_metric_cvr",
            "source_tool": "metric_calculator",
            "metric": "cvr",
            "current_value": cvr_current,
            "baseline_value": cvr_baseline,
            "change_pct": (cvr_baseline - cvr_current) / cvr_baseline if cvr_baseline else 0,
            "reliability": "high",
            "sample_size": {
                "baseline": {
                    "impressions": baseline_impressions,
                    "clicks": baseline_clicks,
                    "reported_conversions": int(baseline_clicks * cvr_baseline),
                    "cost": baseline_clicks * 1.0,
                },
                "current": {
                    "impressions": current_impressions,
                    "clicks": current_clicks,
                    "reported_conversions": int(current_clicks * cvr_current),
                    "cost": current_clicks * 1.0,
                },
            },
        },
        {
            "evidence_id": "ev_metric_cpa",
            "source_tool": "metric_calculator",
            "metric": "cpa",
            "current_value": cpa_current,
            "baseline_value": cpa_baseline,
            "change_pct": (cpa_current - cpa_baseline) / cpa_baseline if cpa_baseline else 0,
            "reliability": "high",
            "sample_size": {
                "baseline": {"impressions": baseline_impressions},
                "current": {"impressions": current_impressions},
            },
        },
    ]
    if extra_evidence:
        evidence.extend(extra_evidence)
    return evidence


def _data_quality_evidence(status="normal", candidate_status=None):
    record = {
        "evidence_id": f"ev_data_quality_{status}",
        "source_tool": "data_quality_checker",
        "data_quality_status": status,
        "reason": f"data quality status: {status}",
    }
    if candidate_status is not None:
        record["candidate_status"] = candidate_status
    return [record]


class TestAttributionDelayRiskLevels:
    def test_normal_pattern_returns_unlikely(self):
        evidence = _metric_evidence(
            cvr_current=0.079,
            cvr_baseline=0.08,
            cpa_current=12.7,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "unlikely"
        assert result["delayed_reporting_pattern"] is False

    def test_cvr_drop_with_stable_traffic_returns_possible(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "possible"
        assert result["delayed_reporting_pattern"] is True

    def test_cvr_drop_without_cpa_evidence_returns_unlikely(self):
        evidence = [
            {
                "evidence_id": "ev_metric_cvr",
                "source_tool": "metric_calculator",
                "metric": "cvr",
                "current_value": 0.04,
                "baseline_value": 0.08,
                "change_pct": 0.5,
                "reliability": "high",
                "sample_size": {
                    "baseline": {"impressions": 1000},
                    "current": {"impressions": 1000},
                },
            }
        ]
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "unlikely"
        assert "inconclusive" in result["reason"].lower() or "absent" in result["reason"].lower()

    def test_never_outputs_likely(self):
        evidence = _metric_evidence(
            cvr_current=0.001,
            cvr_baseline=0.08,
            cpa_current=100.0,
            cpa_baseline=12.5,
            current_impressions=10000,
            baseline_impressions=10000,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] in ("possible", "unlikely", "not_assessed")
        assert result["attribution_delay_risk"] != "likely"


class TestDataQualityPriority:
    def test_suspicious_data_quality_returns_not_assessed(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        dq = _data_quality_evidence(status="suspicious")

        result = check_attribution_delay(
            evidence,
            data_quality_evidence=dq,
        )

        assert result["attribution_delay_risk"] == "not_assessed"
        assert "suspicious" in result["reason"].lower() or "data quality" in result["reason"].lower()

    def test_data_quality_blocked_returns_not_assessed(self):
        evidence = _metric_evidence(
            cvr_current=0.0,
            cvr_baseline=0.08,
        )
        dq = _data_quality_evidence(
            status="suspicious",
            candidate_status="data_quality_blocked",
        )

        result = check_attribution_delay(
            evidence,
            data_quality_evidence=dq,
        )

        assert result["attribution_delay_risk"] == "not_assessed"

    def test_normal_data_quality_allows_assessment(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        dq = _data_quality_evidence(status="normal")

        result = check_attribution_delay(
            evidence,
            data_quality_evidence=dq,
        )

        assert result["attribution_delay_risk"] == "possible"


class TestInsufficientData:
    def test_small_sample_returns_unlikely(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            baseline_impressions=10,
            current_impressions=10,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "unlikely"
        assert "sample" in result["reason"].lower()

    def test_no_metric_evidence_returns_not_assessed(self):
        result = check_attribution_delay([])

        assert result["attribution_delay_risk"] == "not_assessed"
        assert result["candidate_status"] is None

    def test_missing_cvr_returns_not_assessed(self):
        evidence = [
            {
                "evidence_id": "ev_metric_cpa",
                "source_tool": "metric_calculator",
                "metric": "cpa",
                "current_value": 20.0,
                "baseline_value": 12.5,
            }
        ]
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"

    def test_zero_baseline_cvr_returns_not_assessed(self):
        evidence = _metric_evidence(
            cvr_current=0.0,
            cvr_baseline=0.0,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"


class TestHiddenMetadataFirewall:
    def test_hidden_true_conversions_rejected(self):
        evidence = _metric_evidence()
        evidence.append({
            "evidence_id": "ev_hidden",
            "source_tool": "test",
            "true_conversions": [100, 200],
        })
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"
        assert "hidden" in result["reason"].lower() or "metadata" in result["reason"].lower()

    def test_scenario_id_rejected(self):
        evidence = _metric_evidence()
        evidence.append({
            "evidence_id": "ev_hidden",
            "source_tool": "test",
            "scenario_id": "cvr_drop_001",
        })
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"

    def test_injection_window_rejected(self):
        evidence = _metric_evidence()
        evidence.append({
            "evidence_id": "ev_hidden",
            "source_tool": "test",
            "injection_window": {"start": "2026-01-01", "end": "2026-01-07"},
        })
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"

    def test_output_does_not_contain_forbidden_fields(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        for forbidden in ("true_conversions", "scenario_id", "injection_window",
                          "acceptable_outputs", "primary_hidden_driver", "ground_truth"):
            assert forbidden not in result


class TestOutputContract:
    def test_evidence_id_is_deterministic(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        r1 = check_attribution_delay(evidence)
        r2 = check_attribution_delay(evidence)

        assert r1["evidence_id"] == r2["evidence_id"]

    def test_evidence_id_follows_convention(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["evidence_id"].startswith("ev_attribution_delay_")

    def test_different_risk_levels_produce_different_evidence_ids(self):
        normal_evidence = _metric_evidence(cvr_current=0.079, cvr_baseline=0.08)
        drop_evidence = _metric_evidence(
            cvr_current=0.04, cvr_baseline=0.08,
            cpa_current=25.0, cpa_baseline=12.5,
        )

        r_normal = check_attribution_delay(normal_evidence)
        r_drop = check_attribution_delay(drop_evidence)

        assert r_normal["evidence_id"] != r_drop["evidence_id"]

    def test_source_tool_is_correct(self):
        result = check_attribution_delay(_metric_evidence())

        assert result["source_tool"] == SOURCE_TOOL

    def test_candidate_status_is_none(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["candidate_status"] is None

    def test_does_not_output_confirmed_root_cause(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert "confirmed" not in result["reason"].lower()
        assert result["attribution_delay_risk"] != "confirmed"

    def test_possible_reason_states_hypothesis_not_diagnosis(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "possible"
        assert "hypothesis" in result["reason"].lower()
        assert "confirmed" not in result["reason"].lower()

    def test_supporting_evidence_ids_reference_input(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert "ev_metric_cvr" in result["supporting_evidence_ids"]
        assert "ev_metric_cpa" in result["supporting_evidence_ids"]


class TestEdgeCases:
    def test_negligible_cvr_drop_returns_unlikely(self):
        evidence = _metric_evidence(
            cvr_current=0.077,
            cvr_baseline=0.08,
            cpa_current=13.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "unlikely"

    def test_cvr_increase_returns_unlikely(self):
        evidence = _metric_evidence(
            cvr_current=0.10,
            cvr_baseline=0.08,
            cpa_current=10.0,
            cpa_baseline=12.5,
        )
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "unlikely"

    def test_non_numeric_cvr_returns_not_assessed(self):
        evidence = [
            {
                "evidence_id": "ev_metric_cvr",
                "source_tool": "metric_calculator",
                "metric": "cvr",
                "current_value": "not_a_number",
                "baseline_value": 0.08,
            }
        ]
        result = check_attribution_delay(evidence)

        assert result["attribution_delay_risk"] == "not_assessed"

    def test_input_not_modified(self):
        evidence = _metric_evidence(
            cvr_current=0.04,
            cvr_baseline=0.08,
            cpa_current=25.0,
            cpa_baseline=12.5,
        )
        original = deepcopy(evidence)
        check_attribution_delay(evidence)

        assert evidence == original


class TestNoExternalDependencies:
    def test_no_database_imports(self):
        from pathlib import Path

        source = (
            Path(__file__).resolve().parents[1]
            / "src"
            / "adops_agent"
            / "tools"
            / "attribution_delay_checker.py"
        ).read_text(encoding="utf-8").lower()

        for forbidden in ("sqlite3", "psycopg", "sqlalchemy", "pymongo"):
            assert forbidden not in source

    def test_no_network_imports(self):
        from pathlib import Path

        source = (
            Path(__file__).resolve().parents[1]
            / "src"
            / "adops_agent"
            / "tools"
            / "attribution_delay_checker.py"
        ).read_text(encoding="utf-8").lower()

        for forbidden in ("requests", "httpx", "urllib3", "socket", "aiohttp"):
            assert forbidden not in source

    def test_risk_levels_only_contain_unlikely_possible_not_assessed(self):
        assert "likely" not in RISK_LEVELS
        assert "confirmed" not in RISK_LEVELS
        assert RISK_LEVELS == frozenset({"unlikely", "possible", "not_assessed"})