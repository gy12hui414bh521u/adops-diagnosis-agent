"""Tests for the deterministic M1.7 natural-language intent parser."""

from copy import deepcopy
from pathlib import Path

import pytest

from adops_agent.analyst.analyst_schemas import (
    IntentParserInput,
    IntentParserOutput,
)
from adops_agent.analyst.intent_parser import OUTPUT_FIELDS, parse_intent


@pytest.mark.parametrize(
    ("query", "intent", "metric", "runbook"),
    [
        (
            "Why did CPA spike?",
            "diagnose_cpa_spike",
            "CPA",
            "cpa_spike",
        ),
        (
            "CPA increased over the last 7 days",
            "diagnose_cpa_spike",
            "CPA",
            "cpa_spike",
        ),
        (
            "最近获客成本上涨了",
            "diagnose_cpa_spike",
            "CPA",
            "cpa_spike",
        ),
        (
            "Conversion rate dropped",
            "diagnose_cvr_drop",
            "CVR",
            "cvr_drop",
        ),
        (
            "最近转化率下降",
            "diagnose_cvr_drop",
            "CVR",
            "cvr_drop",
        ),
        (
            "CTR is falling",
            "diagnose_ctr_drop",
            "CTR",
            "ctr_drop",
        ),
        (
            "点击率变低了",
            "diagnose_ctr_drop",
            "CTR",
            "ctr_drop",
        ),
        (
            "ROAS declined",
            "diagnose_roas_drop",
            "ROAS",
            "roas_drop",
        ),
        (
            "投产比下降",
            "diagnose_roas_drop",
            "ROAS",
            "roas_drop",
        ),
        (
            "Check the conversion tracking issue",
            "diagnose_tracking_issue",
            "tracking",
            "tracking_health",
        ),
        (
            "转化回传好像有问题",
            "diagnose_tracking_issue",
            "tracking",
            "tracking_health",
        ),
    ],
)
def test_supported_intents_parse_to_bounded_requests(
    query,
    intent,
    metric,
    runbook,
):
    output = parse_intent(query)

    assert output["intent"] == intent
    assert output["metric"] == metric
    assert output["candidate_runbook"] == runbook
    assert output["confidence"] == 1.0
    assert output["needs_clarification"] is False
    assert output["unsupported_reason"] is None


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("mobile CTR dropped", {"device": "mobile"}),
        ("手机端转化率下降", {"device": "mobile"}),
        ("desktop ROAS declined", {"device": "desktop"}),
        ("电脑端 CPA 上升", {"device": "desktop"}),
        (
            "campaign_id=summer_2026 CPA increased",
            {"campaign_id": "summer_2026"},
        ),
        (
            "广告系列：brand_search 点击率下降",
            {"campaign_id": "brand_search"},
        ),
    ],
)
def test_segment_filter_is_parsed(query, expected):
    assert parse_intent(query)["segment_filter"] == expected


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("CPA increased today", "last_1_day"),
        ("CPA increased last 1 day", "last_1_day"),
        ("CVR dropped in the last 3 days", "last_3_days"),
        ("CTR dropped over the last 7 days", "last_7_days"),
        ("最近 7 天点击率下降", "last_7_days"),
        ("过去14天 ROAS 下降", "last_14_days"),
        ("tracking issue", "unspecified"),
    ],
)
def test_supported_time_windows_are_parsed(query, expected):
    assert parse_intent(query)["time_window"] == expected


@pytest.mark.parametrize(
    ("query", "reason_text"),
    [
        ("CPA and CVR both look bad", "Multiple diagnosis metrics"),
        ("CPA looks odd", "does not state"),
        ("mobile and desktop CTR dropped", "Multiple device"),
        ("CPA increased in the last 30 days", "Supported time windows"),
        ("Something is wrong with performance", "No supported"),
        ("", "empty"),
    ],
)
def test_ambiguous_requests_require_clarification(query, reason_text):
    output = parse_intent(query)

    assert output["intent"] == "unsupported"
    assert output["needs_clarification"] is True
    assert reason_text in output["unsupported_reason"]
    assert output["candidate_runbook"] is None


@pytest.mark.parametrize(
    "query",
    [
        "Increase budget because CPA is high",
        "decrease the bid for low ROAS",
        "pause campaign because CVR dropped",
        "turn off ads with low CTR",
        "Generate creative for mobile ads",
        "帮我提高预算，CPA 太高了",
        "暂停广告系列，点击率下降了",
        "生成一个广告文案",
        "Write a poem about advertising",
    ],
)
def test_execution_creative_and_non_diagnosis_requests_are_rejected(query):
    output = parse_intent(query)

    assert output["intent"] == "unsupported"
    assert output["needs_clarification"] in {False, True}
    assert output["unsupported_reason"]
    assert output["candidate_runbook"] is None


def test_short_keywords_do_not_match_inside_other_metric_names():
    output = parse_intent("CPC increased")

    assert output["intent"] == "unsupported"
    assert output["segment_filter"] == {}


def test_output_schema_contains_only_parser_fields():
    output = parse_intent("mobile CPA increased in the last 7 days")

    assert set(output) == OUTPUT_FIELDS
    assert set(output).isdisjoint(
        {
            "root_cause",
            "confirmed_cause",
            "evidence_status",
            "action_ids",
            "claims",
            "evidence",
            "safe_actions",
        }
    )


def test_confidence_is_parser_clarity_not_diagnosis_confidence():
    supported = parse_intent("CPA increased")
    ambiguous = parse_intent("CPA looks odd")

    assert supported["confidence"] == 1.0
    assert ambiguous["confidence"] == 0.0
    assert "diagnosis_confidence" not in supported


def test_input_and_output_typed_contracts_are_available():
    parser_input: IntentParserInput = {"user_query": "CTR dropped"}
    parser_output: IntentParserOutput = parse_intent(
        parser_input["user_query"]
    )

    assert parser_output["intent"] == "diagnose_ctr_drop"


def test_parser_rejects_non_string_objects_before_reading_metadata():
    hidden_context = {
        "user_query": "CPA increased",
        "ground_truth": {"scenario_id": "hidden"},
    }
    original = deepcopy(hidden_context)

    with pytest.raises(TypeError, match="must be a string"):
        parse_intent(hidden_context)

    assert hidden_context == original


def test_results_are_deterministic_and_input_is_not_modified():
    query = "mobile CPA increased in the last 7 days"
    first = parse_intent(query)
    second = parse_intent(query)

    assert first == second
    assert query == "mobile CPA increased in the last 7 days"


def test_parser_has_no_llm_provider_workflow_or_action_dependencies():
    project_root = Path(__file__).resolve().parents[1]
    source = (
        project_root
        / "src"
        / "adops_agent"
        / "analyst"
        / "intent_parser.py"
    ).read_text(encoding="utf-8").lower()

    for forbidden in (
        "deepseek",
        "llm",
        "api_key",
        "dotenv",
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import urllib",
        "from urllib",
        "import socket",
        "from socket",
        "adops_agent.agent.providers",
        "adops_agent.workflow",
        "evidence_gate",
        "policy_engine",
        "runbook(",
        "action_selector",
    ):
        assert forbidden not in source


class TestM2RegressionBoundaryCases:
    """Additional boundary regression cases covering T031-T036 edge cases."""

    def test_mixed_language_unsupported_budget_request(self):
        output = parse_intent("increase budget because CPA 太高了")
        assert output["intent"] == "unsupported"
        assert output["unsupported_reason"] is not None

    def test_direction_only_without_metric_is_unsupported(self):
        output = parse_intent("it dropped")
        assert output["intent"] == "unsupported"

    def test_ambiguous_dual_metric_with_time_window(self):
        output = parse_intent("CPA and CVR both dropped last 7 days")
        assert output["needs_clarification"] is True
        assert output["intent"] == "unsupported"

    def test_metric_with_diagnosis_keyword_but_no_direction(self):
        output = parse_intent("CPA check please")
        assert output["intent"] in {"unsupported", "diagnose_cpa_spike"}
        if output["intent"] == "unsupported":
            assert output["needs_clarification"] is True or output["unsupported_reason"] is not None
