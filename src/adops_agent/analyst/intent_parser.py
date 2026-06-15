"""Deterministic natural-language parser for bounded diagnosis requests."""

import re
from typing import Any

from adops_agent.analyst.analyst_schemas import IntentParserOutput


OUTPUT_FIELDS = frozenset(
    {
        "intent",
        "metric",
        "segment_filter",
        "time_window",
        "candidate_runbook",
        "confidence",
        "needs_clarification",
        "unsupported_reason",
    }
)

_INTENT_DEFINITIONS = (
    {
        "intent": "diagnose_cpa_spike",
        "metric": "CPA",
        "candidate_runbook": "cpa_spike",
        "metric_terms": (
            "cpa",
            "cost per acquisition",
            "cost per conversion",
            "获客成本",
            "转化成本",
            "单次转化成本",
        ),
        "direction_terms": (
            "spike",
            "increase",
            "increased",
            "increasing",
            "high",
            "higher",
            "rising",
            "rose",
            "上涨",
            "上升",
            "升高",
            "变高",
            "飙升",
            "异常高",
        ),
    },
    {
        "intent": "diagnose_cvr_drop",
        "metric": "CVR",
        "candidate_runbook": "cvr_drop",
        "metric_terms": (
            "cvr",
            "conversion rate",
            "转化率",
        ),
        "direction_terms": (
            "drop",
            "dropped",
            "decrease",
            "decreased",
            "decline",
            "declined",
            "low",
            "lower",
            "falling",
            "下降",
            "下跌",
            "降低",
            "变低",
            "变差",
            "异常低",
        ),
    },
    {
        "intent": "diagnose_ctr_drop",
        "metric": "CTR",
        "candidate_runbook": "ctr_drop",
        "metric_terms": (
            "ctr",
            "click through rate",
            "click-through rate",
            "点击率",
        ),
        "direction_terms": (
            "drop",
            "dropped",
            "decrease",
            "decreased",
            "decline",
            "declined",
            "low",
            "lower",
            "falling",
            "下降",
            "下跌",
            "降低",
            "变低",
            "变差",
            "异常低",
        ),
    },
    {
        "intent": "diagnose_roas_drop",
        "metric": "ROAS",
        "candidate_runbook": "roas_drop",
        "metric_terms": (
            "roas",
            "return on ad spend",
            "广告支出回报",
            "广告回报",
            "投产比",
        ),
        "direction_terms": (
            "drop",
            "dropped",
            "decrease",
            "decreased",
            "decline",
            "declined",
            "low",
            "lower",
            "falling",
            "下降",
            "下跌",
            "降低",
            "变低",
            "变差",
            "异常低",
        ),
    },
    {
        "intent": "diagnose_tracking_issue",
        "metric": "tracking",
        "candidate_runbook": "tracking_health",
        "metric_terms": (
            "tracking issue",
            "tracking problem",
            "conversion tracking",
            "tracking setup",
            "conversion mapping",
            "pixel issue",
            "pixel problem",
            "tracking",
            "pixel",
            "追踪",
            "跟踪",
            "埋点",
            "回传",
            "转化映射",
            "转化记录",
        ),
        "direction_terms": (),
    },
)

_FORBIDDEN_REQUEST_PATTERNS = (
    (
        re.compile(
            r"\b(pause|stop|turn off)\b.{0,24}\b(campaign|ad|ads)\b"
            r"|\b(campaign|ad|ads)\b.{0,24}\b(pause|stop|turn off)\b",
            re.IGNORECASE,
        ),
        "Campaign or ad execution requests are outside diagnosis scope.",
    ),
    (
        re.compile(
            r"\b(increase|decrease|raise|lower|change|adjust)\b"
            r".{0,24}\b(budget|bid|bidding)\b"
            r"|\b(budget|bid|bidding)\b.{0,24}"
            r"\b(increase|decrease|raise|lower|change|adjust)\b",
            re.IGNORECASE,
        ),
        "Budget and bid change requests are outside diagnosis scope.",
    ),
    (
        re.compile(
            r"\b(create|generate|write|design)\b.{0,24}"
            r"\b(creative|copy|headline|image|video|ad)\b"
            r"|生成.{0,12}(创意|文案|图片|视频|广告)"
            r"|(创意|文案|图片|视频).{0,12}(生成|制作|设计)",
            re.IGNORECASE,
        ),
        "Creative generation requests are outside diagnosis scope.",
    ),
    (
        re.compile(
            r"(暂停|关闭|停掉).{0,12}(广告|广告系列|campaign)"
            r"|(广告|广告系列|campaign).{0,12}(暂停|关闭|停掉)"
        ),
        "Campaign or ad execution requests are outside diagnosis scope.",
    ),
    (
        re.compile(
            r"(增加|提高|降低|减少|调整|修改).{0,12}(预算|出价)"
            r"|(预算|出价).{0,12}(增加|提高|降低|减少|调整|修改)"
        ),
        "Budget and bid change requests are outside diagnosis scope.",
    ),
)

_MOBILE_TERMS = ("mobile", "smartphone", "phone", "移动端", "手机端")
_DESKTOP_TERMS = ("desktop", "pc", "桌面端", "电脑端")
_CAMPAIGN_PATTERNS = (
    re.compile(
        r"\bcampaign[_\s-]*id\s*[:=]\s*([a-z0-9_-]+)\b",
        re.IGNORECASE,
    ),
    re.compile(r"广告系列\s*[:=：]?\s*([a-zA-Z0-9_-]+)"),
)
_TIME_PATTERN = re.compile(
    r"(?:last|past|最近|过去)\s*(\d+)\s*(?:day|days|天)",
    re.IGNORECASE,
)
_ALLOWED_DAYS = {1, 3, 7, 14}


def _contains(text: str, terms: tuple[str, ...]) -> bool:
    for term in terms:
        if term.isascii():
            pattern = (
                r"(?<![a-z0-9_])"
                + re.escape(term)
                + r"(?![a-z0-9_])"
            )
            if re.search(pattern, text, re.IGNORECASE):
                return True
        elif term in text:
            return True
    return False


def _unsupported(
    reason: str,
    *,
    needs_clarification: bool,
    segment_filter: dict[str, str] | None = None,
    time_window: str = "unspecified",
) -> IntentParserOutput:
    return {
        "intent": "unsupported",
        "metric": None,
        "segment_filter": dict(segment_filter or {}),
        "time_window": time_window,
        "candidate_runbook": None,
        "confidence": 0.0,
        "needs_clarification": needs_clarification,
        "unsupported_reason": reason,
    }


def _parse_segment(text: str) -> tuple[dict[str, str], str | None]:
    mobile = _contains(text, _MOBILE_TERMS)
    desktop = _contains(text, _DESKTOP_TERMS)
    if mobile and desktop:
        return {}, "Multiple device segments were requested."

    segment_filter = {}
    if mobile:
        segment_filter["device"] = "mobile"
    elif desktop:
        segment_filter["device"] = "desktop"

    campaign_values = []
    for pattern in _CAMPAIGN_PATTERNS:
        match = pattern.search(text)
        if match:
            campaign_values.append(match.group(1))
    campaign_values = list(dict.fromkeys(campaign_values))
    if len(campaign_values) > 1:
        return segment_filter, "Multiple campaign IDs were requested."
    if campaign_values:
        segment_filter["campaign_id"] = campaign_values[0]
    return segment_filter, None


def _parse_time_window(text: str) -> tuple[str, str | None]:
    if "today" in text or "今天" in text:
        return "last_1_day", None

    matches = [int(value) for value in _TIME_PATTERN.findall(text)]
    matches = list(dict.fromkeys(matches))
    if len(matches) > 1:
        return "unspecified", "Multiple time windows were requested."
    if not matches:
        return "unspecified", None
    days = matches[0]
    if days not in _ALLOWED_DAYS:
        return (
            "unspecified",
            "Supported time windows are 1, 3, 7, or 14 days.",
        )
    suffix = "day" if days == 1 else "days"
    return f"last_{days}_{suffix}", None


def _matched_definitions(text: str) -> list[dict[str, Any]]:
    matches = []
    for definition in _INTENT_DEFINITIONS:
        if _contains(text, definition["metric_terms"]):
            matches.append(definition)
    return matches


def parse_intent(user_query: str) -> IntentParserOutput:
    """Translate one user query into a bounded structured request."""
    if not isinstance(user_query, str):
        raise TypeError("user_query must be a string")
    normalized = " ".join(user_query.strip().lower().split())
    if not normalized:
        return _unsupported(
            "The request is empty.",
            needs_clarification=True,
        )

    segment_filter, segment_issue = _parse_segment(normalized)
    time_window, time_issue = _parse_time_window(normalized)

    for pattern, reason in _FORBIDDEN_REQUEST_PATTERNS:
        if pattern.search(normalized):
            return _unsupported(
                reason,
                needs_clarification=False,
                segment_filter=segment_filter,
                time_window=time_window,
            )

    matches = _matched_definitions(normalized)
    if len(matches) > 1:
        return _unsupported(
            "Multiple diagnosis metrics were requested; choose one metric.",
            needs_clarification=True,
            segment_filter=segment_filter,
            time_window=time_window,
        )
    if not matches:
        return _unsupported(
            "No supported CPA, CVR, CTR, ROAS, or tracking intent was found.",
            needs_clarification=True,
            segment_filter=segment_filter,
            time_window=time_window,
        )

    definition = matches[0]
    issues = [issue for issue in (segment_issue, time_issue) if issue]
    direction_terms = definition["direction_terms"]
    if direction_terms and not _contains(normalized, direction_terms):
        issues.append(
            f"The request mentions {definition['metric']} but does not "
            "state the supported change direction."
        )

    if issues:
        return _unsupported(
            " ".join(issues),
            needs_clarification=True,
            segment_filter=segment_filter,
            time_window=time_window,
        )

    result: IntentParserOutput = {
        "intent": definition["intent"],
        "metric": definition["metric"],
        "segment_filter": segment_filter,
        "time_window": time_window,
        "candidate_runbook": definition["candidate_runbook"],
        "confidence": 1.0,
        "needs_clarification": False,
        "unsupported_reason": None,
    }
    if set(result) != OUTPUT_FIELDS:
        raise RuntimeError("intent parser output contract is incomplete")
    return result
