"""Typed contracts for bounded Analyst-layer inputs and outputs."""

from typing import Any, Literal, TypedDict


Answerability = Literal[
    "answerable",
    "partially_answerable",
    "unanswerable",
]
DiagnosisIntent = Literal[
    "diagnose_cpa_spike",
    "diagnose_cvr_drop",
    "diagnose_ctr_drop",
    "diagnose_roas_drop",
    "diagnose_tracking_issue",
    "unsupported",
]
IntentMetric = Literal["CPA", "CVR", "CTR", "ROAS", "tracking"]
IntentTimeWindow = Literal[
    "last_1_day",
    "last_3_days",
    "last_7_days",
    "last_14_days",
    "unspecified",
]


class IntentParserInput(TypedDict):
    """Natural-language request supplied to the deterministic parser."""

    user_query: str


class IntentParserOutput(TypedDict):
    """Structured request that contains no diagnosis result or action."""

    intent: DiagnosisIntent
    metric: IntentMetric | None
    segment_filter: dict[str, str]
    time_window: IntentTimeWindow
    candidate_runbook: str | None
    confidence: float
    needs_clarification: bool
    unsupported_reason: str | None


class DiagnosisQAInput(TypedDict):
    """Runtime-visible context supplied to a Diagnosis Q&A implementation."""

    question: str
    evidence: list[dict[str, Any]]
    claims: list[dict[str, Any]]
    safe_actions: list[dict[str, Any]]
    runbook_trace: list[dict[str, Any]]
    evidence_status: str


class DiagnosisQAOutput(TypedDict):
    """Bounded answer contract; it cannot create diagnosis artifacts."""

    answer: str
    answerability: Answerability
    supporting_evidence_ids: list[str]
    related_action_ids: list[str]
    limitations: list[str]


class InvestigationPlanInput(TypedDict):
    """Runtime-visible context supplied to a future Planner implementation."""

    diagnosis_type: str
    evidence_status: str
    evidence: list[dict[str, Any]]
    claims: list[dict[str, Any]]
    safe_actions: list[dict[str, Any]]


class InvestigationPlanStep(TypedDict):
    """One human-facing check grounded in existing evidence and safe actions."""

    step: int
    title: str
    why: str
    risk_notes: str
    evidence_ids: list[str]
    action_id: str | None


class InvestigationPlanOutput(TypedDict):
    """Bounded investigation plan that suggests but never executes actions."""

    steps: list[InvestigationPlanStep]
    risk_notes: list[str]
    escalation: str | None
