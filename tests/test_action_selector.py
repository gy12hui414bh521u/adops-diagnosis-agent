"""Tests for the closed safe-action catalog and recommendation selector."""

from pathlib import Path

import pytest
import yaml

from adops_agent.evidence.action_catalog import (
    APPROVED_ACTION_IDS,
    FORBIDDEN_ACTION_IDS,
    load_action_catalog,
)
from adops_agent.evidence.action_selector import select_safe_actions


EXPECTED_SAFE_ACTIONS = {
    "check_tracking_setup",
    "check_conversion_mapping",
    "do_not_execute_budget_change",
    "extend_observation_window",
    "escalate_to_human_review",
}
FORBIDDEN_OUTPUT_FIELDS = {
    "evidence_status",
    "policy_decision",
    "allowed_actions",
    "blocked_actions",
    "claim",
    "claims",
}


class RuntimeRecord(dict):
    """Fail if selection reads evaluation-only metadata."""

    forbidden_keys = {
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


def _data_quality_claim():
    return RuntimeRecord(
        claim_id="clm_reported_conversion_data_quality_risk",
        claim_type="data_quality_risk",
        statement="Reported conversions show a data-quality risk.",
        supporting_evidence_ids=["ev_data_quality_suspicious"],
        template_id="reported_conversion_data_quality_risk",
        allowed_in_report=True,
    )


def _unsupported_claim():
    return RuntimeRecord(
        claim_id="clm_unsupported_pattern",
        claim_type="unsupported_pattern",
        statement="No supported claim can be generated from the evidence.",
        supporting_evidence_ids=[],
        template_id=None,
        allowed_in_report=False,
        unsupported_reason="no claim template matched",
    )


def test_catalog_contains_only_the_closed_safe_allowlist():
    catalog = load_action_catalog()

    assert set(catalog) == EXPECTED_SAFE_ACTIONS
    assert set(catalog) == APPROVED_ACTION_IDS
    assert set(catalog).isdisjoint(FORBIDDEN_ACTION_IDS)
    assert all(
        action["action_type"] in {"investigation", "safety_guard"}
        for action in catalog.values()
    )
    assert all(
        action["risk"] in {"low", "safety_guard"}
        for action in catalog.values()
    )


@pytest.mark.parametrize(
    "forbidden_action",
    sorted(FORBIDDEN_ACTION_IDS),
)
def test_loader_rejects_forbidden_or_non_allowlisted_actions(
    tmp_path,
    forbidden_action,
):
    path = tmp_path / "unsafe_catalog.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "version": 1,
                "safe_actions": {
                    forbidden_action: {
                        "action_type": "execution",
                        "risk": "high",
                        "requires_human_execution": True,
                        "description": "Unsafe action.",
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="not allowlisted|forbidden"):
        load_action_catalog(path)


def test_loader_rejects_unknown_action_even_if_marked_low_risk(tmp_path):
    path = tmp_path / "unknown_catalog.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "version": 1,
                "safe_actions": {
                    "invented_safe_action": {
                        "action_type": "investigation",
                        "risk": "low",
                        "requires_human_execution": False,
                        "description": "Not part of the approved allowlist.",
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="not allowlisted"):
        load_action_catalog(path)


def test_data_quality_risk_selects_tracking_checks_and_budget_guard():
    actions = select_safe_actions([_data_quality_claim()])

    assert [action["action_id"] for action in actions] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert all(
        action["supporting_claim_ids"]
        == ["clm_reported_conversion_data_quality_risk"]
        for action in actions
    )
    assert all(
        action["supporting_evidence_ids"]
        == ["ev_data_quality_suspicious"]
        for action in actions
    )


def test_runtime_data_quality_signal_can_select_same_safe_actions():
    evidence = RuntimeRecord(
        evidence_id="ev_data_quality_suspicious",
        source_tool="data_quality_checker",
        data_quality_status="suspicious",
        candidate_status="data_quality_blocked",
    )

    actions = select_safe_actions([], [evidence])

    assert [action["action_id"] for action in actions] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]
    assert all(
        action["supporting_claim_ids"] == []
        for action in actions
    )
    assert all(
        action["supporting_evidence_ids"]
        == ["ev_data_quality_suspicious"]
        for action in actions
    )


def test_unsupported_pattern_selects_observation_window_extension():
    actions = select_safe_actions([_unsupported_claim()])

    assert [action["action_id"] for action in actions] == [
        "extend_observation_window"
    ]
    assert actions[0]["supporting_claim_ids"] == [
        "clm_unsupported_pattern"
    ]
    assert actions[0]["supporting_evidence_ids"] == []


def test_insufficient_runtime_signal_selects_observation_window_extension():
    evidence = RuntimeRecord(
        evidence_id="ev_data_quality_insufficient_signal",
        source_tool="data_quality_checker",
        data_quality_status="insufficient_signal",
        candidate_status=None,
    )

    actions = select_safe_actions([], [evidence])

    assert [action["action_id"] for action in actions] == [
        "extend_observation_window"
    ]


def test_supported_non_risk_claim_does_not_invent_an_action():
    claim = RuntimeRecord(
        claim_id="clm_cpa_driver_cvr_drop",
        claim_type="metric_driver",
        statement="CPA increase can be explained by CVR decrease.",
        supporting_evidence_ids=["ev_metric_driver_cvr_drop"],
        template_id="cpa_driver_cvr_drop",
        allowed_in_report=True,
    )

    assert select_safe_actions([claim]) == []


def test_selector_outputs_only_catalog_actions_and_no_policy_fields():
    catalog = load_action_catalog()
    actions = [
        *select_safe_actions([_data_quality_claim()]),
        *select_safe_actions([_unsupported_claim()]),
    ]

    assert actions
    for action in actions:
        assert action["action_id"] in catalog
        assert action["action_id"] not in FORBIDDEN_ACTION_IDS
        assert FORBIDDEN_OUTPUT_FIELDS.isdisjoint(action)
        assert set(action) == {
            "action_id",
            "action_type",
            "risk",
            "requires_human_execution",
            "description",
            "supporting_claim_ids",
            "supporting_evidence_ids",
        }


def test_action_ids_and_output_are_deterministic():
    first = select_safe_actions([_data_quality_claim()])
    second = select_safe_actions([_data_quality_claim()])

    assert first == second
    assert [action["action_id"] for action in first] == [
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
    ]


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
    claim = dict(_data_quality_claim())
    claim["nested"] = {"items": [{forbidden_field: "hidden"}]}

    with pytest.raises(ValueError, match=forbidden_field):
        select_safe_actions([claim])


def test_selector_is_recommendation_only_and_has_no_external_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "evidence"
        / "action_selector.py"
    ).read_text(encoding="utf-8").lower()

    assert "requests" not in source
    assert "http" not in source
    assert "execute(" not in source
    assert "llm" not in source
    assert "analyst" not in source
