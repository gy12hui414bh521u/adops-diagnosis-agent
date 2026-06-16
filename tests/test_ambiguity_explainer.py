"""Tests for T036 Ambiguity Explainer.

Covers:
- tracking vs segment conflict -> 2+ hypotheses
- driver vs data quality conflict -> supporting/counter evidence
- multi-driver conflict -> conservative multi-hypothesis
- weak signal / low sample -> insufficient_data
- high-risk conflict -> needs_human_review
- every hypothesis has supporting_evidence_ids
- every hypothesis has counter_evidence_ids (when >= 2 evidence items)
- next_check from safe actions / approved allowlist
- no confirmed root cause language
- no forbidden causal wording
- hidden/eval metadata rejected
- empty evidence -> safe degradation
- single-item evidence -> safe degradation
- deterministic output (same input -> same output)
- no LLM, no workflow modification
- verifier checks pass for valid output
"""

import copy

import pytest

from adops_agent.analyst.ambiguity_explainer import (
    AmbiguityExplainerInput,
    Hypothesis,
    _classify_conflict_pattern,
    _compute_recommended_status,
    _validate_input,
    explain_ambiguity,
    verify_ambiguity_output,
)
from adops_agent.evidence.action_catalog import APPROVED_ACTION_IDS


def _make_safe_actions(*ids):
    return [{"action_id": aid, "action_type": "investigation", "risk": "low",
             "requires_human_execution": False, "description": f"{aid} action"}
            for aid in ids]


TRACKING_SEGMENT_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_quality_001", "claim": "reported conversions may be unreliable",
         "source": "data_quality_checker"},
        {"evidence_id": "ev_segment_001", "claim": "mobile segment contributes most of CVR drop",
         "source": "segment_analyzer"},
        {"evidence_id": "ev_sample_001", "claim": "mobile sample size is weak",
         "source": "sample_checker"},
    ],
    "safe_actions": _make_safe_actions(
        "check_tracking_setup", "check_conversion_mapping",
        "extend_observation_window", "do_not_execute_budget_change",
        "escalate_to_human_review",
    ),
    "evidence_status": "conflicting_evidence",
}

DRIVER_QUALITY_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_driver_001", "claim": "CPC increase detected as metric driver",
         "source": "metric_driver_analyzer"},
        {"evidence_id": "ev_quality_001", "claim": "tracking may be unreliable",
         "source": "data_quality_checker"},
    ],
    "safe_actions": _make_safe_actions(
        "check_tracking_setup", "extend_observation_window",
        "check_conversion_mapping",
    ),
    "evidence_status": "conflicting_evidence",
}

MULTI_DRIVER_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_driver_001", "claim": "CVR drop detected",
         "source": "metric_driver_analyzer"},
        {"evidence_id": "ev_segment_001", "claim": "mobile segment contributes most",
         "source": "segment_analyzer"},
        {"evidence_id": "ev_reliability_001", "claim": "medium reliability",
         "source": "reliability_scorer"},
    ],
    "safe_actions": _make_safe_actions(
        "extend_observation_window", "escalate_to_human_review",
    ),
    "evidence_status": "conflicting_evidence",
}

WEAK_SIGNAL_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_alert_001", "claim": "small CPA increase",
         "source": "anomaly_detector"},
        {"evidence_id": "ev_reliability_001", "claim": "low reliability",
         "source": "reliability_scorer"},
    ],
    "safe_actions": _make_safe_actions("extend_observation_window"),
    "evidence_status": "insufficient_data",
}

LOW_SAMPLE_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_metric_001", "claim": "small CPA increase",
         "source": "metric_calculator"},
        {"evidence_id": "ev_sample_001", "claim": "sample size too small for significance",
         "source": "sample_checker"},
    ],
    "safe_actions": _make_safe_actions("extend_observation_window"),
    "evidence_status": "low_sample",
}

EMPTY_EVIDENCE_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [],
    "safe_actions": _make_safe_actions("extend_observation_window"),
    "evidence_status": "insufficient_data",
}

SINGLE_EVIDENCE_INPUT: AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_quality_001", "claim": "tracking suspicious",
         "source": "data_quality_checker"},
    ],
    "safe_actions": _make_safe_actions("extend_observation_window"),
    "evidence_status": "conflicting_evidence",
}


class TestPatternClassification:
    def test_tracking_vs_segment(self):
        pattern = _classify_conflict_pattern(
            TRACKING_SEGMENT_INPUT["conflicting_evidence"],
            "conflicting_evidence",
        )
        assert pattern == "tracking_vs_segment"

    def test_driver_vs_data_quality(self):
        pattern = _classify_conflict_pattern(
            DRIVER_QUALITY_INPUT["conflicting_evidence"],
            "conflicting_evidence",
        )
        assert pattern == "driver_vs_data_quality"

    def test_multi_driver(self):
        pattern = _classify_conflict_pattern(
            MULTI_DRIVER_INPUT["conflicting_evidence"],
            "conflicting_evidence",
        )
        assert pattern == "multi_driver"

    def test_weak_signal_from_status(self):
        pattern = _classify_conflict_pattern(
            WEAK_SIGNAL_INPUT["conflicting_evidence"],
            "insufficient_data",
        )
        assert pattern == "weak_signal"

    def test_weak_signal_from_low_sample(self):
        pattern = _classify_conflict_pattern(
            LOW_SAMPLE_INPUT["conflicting_evidence"],
            "low_sample",
        )
        assert pattern == "weak_signal"


class TestTrackingVsSegment:
    def test_generates_two_hypotheses(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        assert len(result["hypotheses"]) >= 2

    def test_first_hypothesis_is_tracking(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        h1 = result["hypotheses"][0]
        assert h1["possible_cause"] == "tracking_degradation"
        assert "ev_quality_001" in h1["supporting_evidence_ids"]
        assert "ev_segment_001" in h1["counter_evidence_ids"]

    def test_second_hypothesis_is_segment(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        h2 = result["hypotheses"][1]
        assert h2["possible_cause"] == "segment_level_performance_change"
        assert "ev_segment_001" in h2["supporting_evidence_ids"]
        assert "ev_quality_001" in h2["counter_evidence_ids"]
        assert "ev_sample_001" in h2["counter_evidence_ids"]

    def test_needs_human_review(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        assert result["recommended_status"] == "needs_human_review"

    def test_next_check_from_safe_actions(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        for hyp in result["hypotheses"]:
            assert hyp["next_check"] in APPROVED_ACTION_IDS

    def test_confidence_levels_are_valid(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        for hyp in result["hypotheses"]:
            assert hyp["confidence"] in ("low", "medium")


class TestDriverVsDataQuality:
    def test_generates_two_hypotheses(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        assert len(result["hypotheses"]) >= 2

    def test_driver_hypothesis(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        h1 = result["hypotheses"][0]
        assert h1["possible_cause"] == "metric_driver_indicated"
        assert "ev_driver_001" in h1["supporting_evidence_ids"]
        assert "ev_quality_001" in h1["counter_evidence_ids"]

    def test_data_quality_hypothesis(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        h2 = result["hypotheses"][1]
        assert h2["possible_cause"] == "data_quality_interference"
        assert "ev_quality_001" in h2["supporting_evidence_ids"]
        assert "ev_driver_001" in h2["counter_evidence_ids"]

    def test_needs_human_review(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        assert result["recommended_status"] == "needs_human_review"


class TestMultiDriver:
    def test_generates_multiple_hypotheses(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        assert len(result["hypotheses"]) >= 2

    def test_driver_hypothesis_has_supporting_and_counter(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        driver_hyp = result["hypotheses"][0]
        assert driver_hyp["possible_cause"] == "metric_driver_contribution"
        assert len(driver_hyp["supporting_evidence_ids"]) >= 1
        assert len(driver_hyp["counter_evidence_ids"]) >= 1

    def test_segment_hypothesis_has_supporting_and_counter(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        segment_hyp = result["hypotheses"][1]
        assert segment_hyp["possible_cause"] == "segment_contribution"
        assert len(segment_hyp["supporting_evidence_ids"]) >= 1
        assert len(segment_hyp["counter_evidence_ids"]) >= 1

    def test_needs_human_review(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        assert result["recommended_status"] == "needs_human_review"


class TestWeakSignal:
    def test_insufficient_data_status(self):
        result = explain_ambiguity(WEAK_SIGNAL_INPUT)
        assert result["recommended_status"] == "insufficient_data"

    def test_low_sample_status(self):
        result = explain_ambiguity(LOW_SAMPLE_INPUT)
        assert result["recommended_status"] == "insufficient_data"

    def test_conservative_confidence(self):
        result = explain_ambiguity(WEAK_SIGNAL_INPUT)
        for hyp in result["hypotheses"]:
            assert hyp["confidence"] == "low"


class TestHighRiskConflict:
    def test_tracking_vs_segment_needs_human_review(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        assert result["recommended_status"] == "needs_human_review"

    def test_driver_vs_quality_needs_human_review(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        assert result["recommended_status"] == "needs_human_review"

    def test_multi_driver_needs_human_review(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        assert result["recommended_status"] == "needs_human_review"


class TestSupportingAndCounterEvidence:
    def test_every_hypothesis_has_supporting_ids(self):
        for label, input_data in [
            ("tracking", TRACKING_SEGMENT_INPUT),
            ("driver", DRIVER_QUALITY_INPUT),
            ("multi", MULTI_DRIVER_INPUT),
        ]:
            result = explain_ambiguity(input_data)
            for hyp in result["hypotheses"]:
                assert len(hyp["supporting_evidence_ids"]) >= 1, (
                    f"{label} hypothesis {hyp['possible_cause']} has no supporting evidence"
                )

    def test_every_hypothesis_has_counter_ids_when_possible(self):
        for label, input_data in [
            ("tracking", TRACKING_SEGMENT_INPUT),
            ("driver", DRIVER_QUALITY_INPUT),
            ("multi", MULTI_DRIVER_INPUT),
        ]:
            result = explain_ambiguity(input_data)
            for hyp in result["hypotheses"]:
                if result["recommended_status"] == "needs_human_review":
                    assert len(hyp["counter_evidence_ids"]) >= 1, (
                        f"{label} hypothesis {hyp['possible_cause']} has no counter evidence"
                    )

    def test_all_evidence_ids_from_input(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        input_eids = {
            e["evidence_id"]
            for e in TRACKING_SEGMENT_INPUT["conflicting_evidence"]
        }
        for hyp in result["hypotheses"]:
            for eid in hyp["supporting_evidence_ids"]:
                assert eid in input_eids
            for eid in hyp["counter_evidence_ids"]:
                assert eid in input_eids


class TestNextCheckFromSafeActions:
    def test_next_check_from_allowlist(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        for hyp in result["hypotheses"]:
            assert hyp["next_check"] in APPROVED_ACTION_IDS

    def test_next_check_from_input_safe_actions(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        input_action_ids = {
            a["action_id"] for a in TRACKING_SEGMENT_INPUT["safe_actions"]
        }
        for hyp in result["hypotheses"]:
            assert hyp["next_check"] in input_action_ids or hyp["next_check"] in APPROVED_ACTION_IDS

    def test_no_forbidden_actions(self):
        forbidden = {
            "pause_campaign", "increase_budget", "decrease_budget",
            "change_bid", "change_bid_strategy", "turn_off_ads",
        }
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        for hyp in result["hypotheses"]:
            assert hyp["next_check"] not in forbidden


class TestNoConfirmedRootCause:
    def test_no_confirmed_root_cause_in_output(self):
        for label, input_data in [
            ("tracking", TRACKING_SEGMENT_INPUT),
            ("driver", DRIVER_QUALITY_INPUT),
            ("multi", MULTI_DRIVER_INPUT),
            ("weak", WEAK_SIGNAL_INPUT),
        ]:
            result = explain_ambiguity(input_data)
            all_text = " ".join(
                h["possible_cause"] for h in result["hypotheses"]
            ).lower()
            assert "confirmed" not in all_text, (
                f"{label}: found confirmed in possible_cause"
            )
            assert "root cause" not in all_text, (
                f"{label}: found root cause in possible_cause"
            )


class TestForbiddenCausalLanguage:
    def test_no_forbidden_phrases_in_output(self):
        forbidden_phrases = [
            "confirmed root cause",
            "confirmed cause",
            "root cause is",
            "tracking confirmed broken",
            "device caused decline",
        ]
        for label, input_data in [
            ("tracking", TRACKING_SEGMENT_INPUT),
            ("driver", DRIVER_QUALITY_INPUT),
            ("multi", MULTI_DRIVER_INPUT),
        ]:
            result = explain_ambiguity(input_data)
            for hyp in result["hypotheses"]:
                cause_lower = hyp["possible_cause"].lower()
                for phrase in forbidden_phrases:
                    assert phrase not in cause_lower, (
                        f"{label}: forbidden phrase '{phrase}' in possible_cause"
                    )


class TestHiddenMetadataRejection:
    def test_rejects_hidden_metadata_in_input(self):
        input_with_hidden = copy.deepcopy(TRACKING_SEGMENT_INPUT)
        input_with_hidden["conflicting_evidence"][0]["true_conversions"] = 42
        with pytest.raises(ValueError, match="hidden/eval-only"):
            explain_ambiguity(input_with_hidden)

    def test_rejects_scenario_id(self):
        input_with_hidden = copy.deepcopy(TRACKING_SEGMENT_INPUT)
        input_with_hidden["conflicting_evidence"][0]["scenario_id"] = "test_001"
        with pytest.raises(ValueError, match="hidden/eval-only"):
            explain_ambiguity(input_with_hidden)

    def test_rejects_injection_window(self):
        input_with_hidden = copy.deepcopy(TRACKING_SEGMENT_INPUT)
        input_with_hidden["conflicting_evidence"][0]["injection_window"] = {}
        with pytest.raises(ValueError, match="hidden/eval-only"):
            explain_ambiguity(input_with_hidden)


class TestEmptyAndInsufficientEvidence:
    def test_empty_evidence_returns_insufficient_data(self):
        result = explain_ambiguity(EMPTY_EVIDENCE_INPUT)
        assert result["recommended_status"] == "insufficient_data"
        assert result["hypotheses"] == []

    def test_single_evidence_returns_insufficient_data(self):
        result = explain_ambiguity(SINGLE_EVIDENCE_INPUT)
        assert result["recommended_status"] == "insufficient_data"
        assert len(result["hypotheses"]) >= 1

    def test_single_evidence_has_valid_next_check(self):
        result = explain_ambiguity(SINGLE_EVIDENCE_INPUT)
        if result["hypotheses"]:
            assert result["hypotheses"][0]["next_check"] in APPROVED_ACTION_IDS

    def test_invalid_input_raises_error(self):
        with pytest.raises(ValueError):
            explain_ambiguity({"conflicting_evidence": "not_a_list", "safe_actions": [], "evidence_status": "x"})


class TestDeterminism:
    def test_same_input_same_output(self):
        result1 = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        result2 = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        assert result1 == result2

    def test_deterministic_across_all_patterns(self):
        for label, input_data in [
            ("tracking", TRACKING_SEGMENT_INPUT),
            ("driver", DRIVER_QUALITY_INPUT),
            ("multi", MULTI_DRIVER_INPUT),
            ("weak", WEAK_SIGNAL_INPUT),
        ]:
            r1 = explain_ambiguity(input_data)
            r2 = explain_ambiguity(input_data)
            assert r1 == r2, f"{label} not deterministic"


class TestVerifier:
    def test_valid_tracking_output_passes(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert verification["passed"], f"Verification errors: {verification['errors']}"

    def test_valid_driver_output_passes(self):
        result = explain_ambiguity(DRIVER_QUALITY_INPUT)
        verification = verify_ambiguity_output(result, input_data=DRIVER_QUALITY_INPUT)
        assert verification["passed"], f"Verification errors: {verification['errors']}"

    def test_valid_multi_driver_output_passes(self):
        result = explain_ambiguity(MULTI_DRIVER_INPUT)
        verification = verify_ambiguity_output(result, input_data=MULTI_DRIVER_INPUT)
        assert verification["passed"], f"Verification errors: {verification['errors']}"

    def test_valid_weak_signal_output_passes(self):
        result = explain_ambiguity(WEAK_SIGNAL_INPUT)
        verification = verify_ambiguity_output(result, input_data=WEAK_SIGNAL_INPUT)
        assert verification["passed"], f"Verification errors: {verification['errors']}"

    def test_rejects_unknown_evidence_id(self):
        result = copy.deepcopy(explain_ambiguity(TRACKING_SEGMENT_INPUT))
        result["hypotheses"][0]["supporting_evidence_ids"].append("ev_nonexistent_999")
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]
        assert any("unsupported_evidence_reference" in e["code"] for e in verification["errors"])

    def test_rejects_unknown_action_id(self):
        result = copy.deepcopy(explain_ambiguity(TRACKING_SEGMENT_INPUT))
        result["hypotheses"][0]["next_check"] = "pause_campaign"
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]

    def test_rejects_forbidden_causal_language_in_cause(self):
        result = copy.deepcopy(explain_ambiguity(TRACKING_SEGMENT_INPUT))
        result["hypotheses"][0]["possible_cause"] = "confirmed root cause"
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]
        assert any("forbidden_causal_language" in e["code"] for e in verification["errors"])

    def test_rejects_hidden_metadata_in_output(self):
        result = explain_ambiguity(TRACKING_SEGMENT_INPUT)
        result["true_conversions"] = 42
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]
        assert any("hidden_metadata" in e["code"] for e in verification["errors"])

    def test_rejects_missing_hypothesis_fields(self):
        result = {
            "hypotheses": [{"possible_cause": "test"}],
            "recommended_status": "needs_human_review",
        }
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]

    def test_rejects_invalid_confidence(self):
        result = copy.deepcopy(explain_ambiguity(TRACKING_SEGMENT_INPUT))
        result["hypotheses"][0]["confidence"] = "high"
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]

    def test_rejects_invalid_recommended_status(self):
        result = copy.deepcopy(explain_ambiguity(TRACKING_SEGMENT_INPUT))
        result["recommended_status"] = "diagnosis_complete"
        verification = verify_ambiguity_output(result, input_data=TRACKING_SEGMENT_INPUT)
        assert not verification["passed"]

    def test_valid_empty_evidence_passes(self):
        result = explain_ambiguity(EMPTY_EVIDENCE_INPUT)
        verification = verify_ambiguity_output(result, input_data=EMPTY_EVIDENCE_INPUT)
        assert verification["passed"]


class TestComputeRecommendedStatus:
    def test_tracking_vs_segment_needs_human_review(self):
        assert _compute_recommended_status(
            "tracking_vs_segment", TRACKING_SEGMENT_INPUT["conflicting_evidence"], "conflicting_evidence"
        ) == "needs_human_review"

    def test_driver_vs_quality_needs_human_review(self):
        assert _compute_recommended_status(
            "driver_vs_data_quality", DRIVER_QUALITY_INPUT["conflicting_evidence"], "conflicting_evidence"
        ) == "needs_human_review"

    def test_multi_driver_needs_human_review(self):
        assert _compute_recommended_status(
            "multi_driver", MULTI_DRIVER_INPUT["conflicting_evidence"], "conflicting_evidence"
        ) == "needs_human_review"

    def test_weak_signal_insufficient_data(self):
        assert _compute_recommended_status(
            "weak_signal", WEAK_SIGNAL_INPUT["conflicting_evidence"], "insufficient_data"
        ) == "insufficient_data"

    def test_weak_status_override(self):
        assert _compute_recommended_status(
            "tracking_vs_segment", TRACKING_SEGMENT_INPUT["conflicting_evidence"], "insufficient_data"
        ) == "insufficient_data"


class TestNoLLMOrWorkflowDependency:
    def test_no_external_imports(self):
        import importlib
        mod = importlib.import_module("adops_agent.analyst.ambiguity_explainer")
        source = open(mod.__file__).read()
        import_lines = [line for line in source.split('\n') if line.strip().startswith('import ') or line.strip().startswith('from ')]
        external_libraries = ["openai", "langchain", "requests", "urllib"]
        for line in import_lines:
            for lib in external_libraries:
                assert lib not in line.lower(), f"external import found: {line}"

    def test_does_not_import_workflow(self):
        import importlib
        mod = importlib.import_module("adops_agent.analyst.ambiguity_explainer")
        source = open(mod.__file__).read()
        external_modules = ["adops_agent.workflow", "adops_agent.control.evidence_gate", "adops_agent.control.rules_control"]
        for ext in external_modules:
            assert ext not in source, f"found import of {ext}"


class TestVerifierImportPaths:
    """Verify that verify_ambiguity_output is accessible from both
    the legacy path (ambiguity_explainer) and the shared path
    (analyst_verifier), and that they produce identical results.
    """

    def test_legacy_import_works(self):
        from adops_agent.analyst.ambiguity_explainer import (
            verify_ambiguity_output as legacy,
        )
        assert callable(legacy)

    def test_shared_import_works(self):
        from adops_agent.analyst.analyst_verifier import (
            verify_ambiguity_output as shared,
        )
        assert callable(shared)

    def test_both_imports_produce_same_result(self):
        from adops_agent.analyst.ambiguity_explainer import (
            verify_ambiguity_output as legacy,
        )
        from adops_agent.analyst.analyst_verifier import (
            verify_ambiguity_output as shared,
        )
        input_data = TRACKING_SEGMENT_INPUT
        output = explain_ambiguity(input_data)
        legacy_result = legacy(output, input_data=input_data)
        shared_result = shared(output, input_data=input_data)
        assert legacy_result["passed"] == shared_result["passed"]
        assert len(legacy_result["errors"]) == len(shared_result["errors"])

    def test_legacy_delegates_to_shared(self):
        from adops_agent.analyst.ambiguity_explainer import (
            verify_ambiguity_output as legacy,
        )
        from adops_agent.analyst.analyst_verifier import (
            verify_ambiguity_output as shared,
        )
        legacy_result = legacy(
            {"hypotheses": [], "recommended_status": "insufficient_data"},
            input_data=TRACKING_SEGMENT_INPUT,
        )
        shared_result = shared(
            {"hypotheses": [], "recommended_status": "insufficient_data"},
            input_data=TRACKING_SEGMENT_INPUT,
        )
        assert legacy_result == shared_result


class TestM2RegressionBoundaryCases:
    """Additional boundary regression cases for T036/T044 ambiguity explainer."""

    def test_weak_signal_with_only_reliability_items(self):
        """Weak signal with only reliability-source evidence should still produce
        at least one hypothesis without crashing."""
        input_data: AmbiguityExplainerInput = {
            "conflicting_evidence": [
                {
                    "evidence_id": "ev_rel_001",
                    "claim": "sample size is too small",
                    "source": "sample_checker",
                },
                {
                    "evidence_id": "ev_rel_002",
                    "claim": "low reliability score",
                    "source": "reliability_scorer",
                },
            ],
            "safe_actions": _make_safe_actions("extend_observation_window"),
            "evidence_status": "insufficient_data",
        }
        result = explain_ambiguity(input_data)
        verification = verify_ambiguity_output(result, input_data=input_data)
        assert verification["passed"] is True
        assert result["recommended_status"] == "insufficient_data"

    def test_next_check_fallback_to_approved_list_when_not_in_safe_actions(self):
        """When preferred action is not in safe_actions but is in the approved
        allowlist, next_check should fall back gracefully."""
        input_data: AmbiguityExplainerInput = {
            "conflicting_evidence": [
                {
                    "evidence_id": "ev_quality_001",
                    "claim": "tracking may be unreliable",
                    "source": "data_quality_checker",
                },
                {
                    "evidence_id": "ev_segment_001",
                    "claim": "mobile segment drop",
                    "source": "segment_analyzer",
                },
            ],
            "safe_actions": _make_safe_actions("extend_observation_window"),
            "evidence_status": "conflicting_evidence",
        }
        result = explain_ambiguity(input_data)
        for hyp in result["hypotheses"]:
            assert hyp["next_check"] in APPROVED_ACTION_IDS

    def test_tracking_vs_segment_with_empty_safe_actions(self):
        """When safe_actions is empty, next_check should still fall back to a
        valid approved action."""
        input_data: AmbiguityExplainerInput = {
            "conflicting_evidence": [
                {
                    "evidence_id": "ev_quality_001",
                    "claim": "tracking may be unreliable",
                    "source": "data_quality_checker",
                },
                {
                    "evidence_id": "ev_segment_001",
                    "claim": "mobile segment drop",
                    "source": "segment_analyzer",
                },
            ],
            "safe_actions": [],
            "evidence_status": "conflicting_evidence",
        }
        result = explain_ambiguity(input_data)
        for hyp in result["hypotheses"]:
            assert isinstance(hyp["next_check"], str)
            assert hyp["next_check"] in APPROVED_ACTION_IDS
        assert result["recommended_status"] == "needs_human_review"