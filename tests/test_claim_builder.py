"""Tests for deterministic, template-backed claim generation."""

from pathlib import Path

import pytest

from adops_agent.evidence.claim_builder import build_claim
from adops_agent.evidence.claim_templates import load_claim_templates


FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "confidence",
    "action",
    "actions",
    "action_id",
    "root_cause",
    "confirmed_cause",
}


class RuntimeEvidence(dict):
    """Fail if claim generation reads evaluation-only metadata."""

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

    def items(self):
        for key, value in super().items():
            if key in self.forbidden_keys:
                raise AssertionError(f"must not inspect {key}")
            yield key, value


def _cvr_driver(**overrides):
    evidence = RuntimeEvidence(
        evidence_id="ev_metric_driver_cvr_drop",
        source_tool="metric_driver_analyzer",
        metric_driver="CVR_DROP",
        cpa_change_pct=0.50,
        cpc_change_pct=0.05,
        cvr_change_pct=-0.40,
        supporting_evidence_ids=[
            "ev_metric_cpa",
            "ev_metric_cpc",
            "ev_metric_cvr",
        ],
    )
    evidence.update(overrides)
    return evidence


def _data_quality(**overrides):
    evidence = RuntimeEvidence(
        evidence_id="ev_data_quality_suspicious",
        source_tool="data_quality_checker",
        data_quality_status="suspicious",
        candidate_status="data_quality_blocked",
        reason="Current reported conversions are zero while traffic is active.",
        supporting_evidence_ids=["ev_metric_cvr", "ev_metric_cpa"],
    )
    evidence.update(overrides)
    return evidence


def test_cvr_driver_claim_uses_template_values_and_metric_level_wording():
    result = build_claim([_cvr_driver()])

    assert result == {
        "claim_id": "clm_cpa_driver_cvr_drop",
        "claim_type": "metric_driver",
        "statement": (
            "CPA increased by 50.0%, while CVR decreased by 40.0%. "
            "At the metric level, the CPA increase can be explained by "
            "the CVR decrease."
        ),
        "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
        "template_id": "cpa_driver_cvr_drop",
        "allowed_in_report": True,
    }
    assert "root cause" not in result["statement"].lower()


def test_tracking_risk_claim_is_conservative_and_not_final_status():
    result = build_claim([_data_quality()])

    assert result["claim_type"] == "data_quality_risk"
    assert result["template_id"] == "reported_conversion_data_quality_risk"
    assert result["supporting_evidence_ids"] == [
        "ev_data_quality_suspicious"
    ]
    assert "data-quality risk" in result["statement"]
    assert "should not be used alone" in result["statement"]
    assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(result)


def test_unknown_pattern_returns_unsupported_claim():
    result = build_claim(
        [
            RuntimeEvidence(
                evidence_id="ev_metric_driver_cpc_increase",
                source_tool="metric_driver_analyzer",
                metric_driver="CPC_INCREASE",
                cpa_change_pct=0.40,
                cpc_change_pct=0.30,
                cvr_change_pct=-0.05,
            )
        ]
    )

    assert result["claim_type"] == "unsupported_pattern"
    assert result["allowed_in_report"] is False
    assert result["supporting_evidence_ids"] == []
    assert "no claim template matched" in result["unsupported_reason"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"cpa_change_pct": None},
        {"cvr_change_pct": None},
        {"cpa_change_pct": -0.50},
        {"cvr_change_pct": 0.40},
    ],
)
def test_missing_or_wrong_direction_values_are_unsupported(overrides):
    result = build_claim([_cvr_driver(**overrides)])

    assert result["claim_type"] == "unsupported_pattern"
    assert result["allowed_in_report"] is False


def test_claim_only_cites_an_existing_input_evidence_id():
    evidence = _cvr_driver(
        supporting_evidence_ids=["ev_missing_metric_evidence"]
    )

    result = build_claim([evidence])

    assert result["supporting_evidence_ids"] == [evidence["evidence_id"]]
    assert set(result["supporting_evidence_ids"]) <= {
        record["evidence_id"] for record in [evidence]
    }


def test_duplicate_or_invalid_evidence_is_unsupported():
    duplicate = _cvr_driver()

    duplicate_result = build_claim([duplicate, duplicate])
    invalid_result = build_claim(
        [RuntimeEvidence(source_tool="metric_driver_analyzer")]
    )

    assert duplicate_result["claim_type"] == "unsupported_pattern"
    assert "duplicate evidence_id" in duplicate_result["unsupported_reason"]
    assert invalid_result["claim_type"] == "unsupported_pattern"
    assert "non-empty evidence_id" in invalid_result["unsupported_reason"]


@pytest.mark.parametrize(
    "forbidden_field",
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
def test_hidden_or_eval_metadata_is_rejected_recursively(forbidden_field):
    evidence = dict(_cvr_driver())
    evidence["nested"] = {"items": [{forbidden_field: "hidden"}]}

    result = build_claim([evidence])

    assert result["claim_type"] == "unsupported_pattern"
    assert result["allowed_in_report"] is False
    assert forbidden_field in result["unsupported_reason"]


def test_output_contains_no_action_policy_or_causal_fields():
    results = [build_claim([_cvr_driver()]), build_claim([_data_quality()])]

    for result in results:
        assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(result)
        statement = result["statement"].lower()
        assert "confirmed" not in statement
        assert "root cause" not in statement
        assert "landing page" not in statement
        assert "audience issue" not in statement
        assert "creative fatigue" not in statement
        assert "tracking broken" not in statement


def test_templates_are_configured_and_no_llm_dependency_is_used():
    project_root = Path(__file__).resolve().parents[1]
    templates = load_claim_templates()
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "evidence"
        / "claim_builder.py"
    ).read_text(encoding="utf-8").lower()

    assert set(templates) == {
        "cpa_driver_cvr_drop",
        "reported_conversion_data_quality_risk",
    }
    assert "llm" not in source
