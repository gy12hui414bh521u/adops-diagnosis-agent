"""Provider-neutral prompt contract for controlled report rendering."""

from copy import deepcopy
from typing import Any

from adops_agent.agent.schemas import REPORT_FIELDS, REPORT_ID, REPORT_TYPE


SYSTEM_CONTRACT = (
    "Render a structured report from supplied runtime artifacts. "
    "Do not create or modify evidence, claims, actions, metrics, values, "
    "directions, causes, diagnoses, or evidence status. Use only supplied "
    "IDs and exact reportable claim statements. Return JSON only."
)


def build_report_prompt(
    *,
    evidence: list[dict[str, Any]],
    claims: list[dict[str, Any]],
    safe_actions: list[dict[str, Any]],
    runbook_trace: list[dict[str, Any]],
    evidence_status: str | None,
    evidence_status_candidate: str | None,
    deterministic_report: dict[str, Any],
    repair_errors: list[str] | None = None,
) -> dict[str, Any]:
    """Build a data-only prompt payload for an injectable client."""
    return {
        "system_contract": SYSTEM_CONTRACT,
        "output_contract": {
            "required_fields": sorted(REPORT_FIELDS),
            "report_id": REPORT_ID,
            "report_type": REPORT_TYPE,
            "summary_rule": (
                "Use exactly one supplied reportable claim statement or "
                "the deterministic fallback summary."
            ),
            "artifact_rule": (
                "claim_sections, action_sections, evidence_references, "
                "runbook_trace, evidence_status_candidate, and boundary_note "
                "must exactly match deterministic_report."
            ),
            "final_status_rule": (
                "evidence_status is context only and must not appear in output."
            ),
        },
        "runtime_artifacts": {
            "evidence": deepcopy(evidence),
            "claims": deepcopy(claims),
            "safe_actions": deepcopy(safe_actions),
            "runbook_trace": deepcopy(runbook_trace),
            "evidence_status": evidence_status,
            "evidence_status_candidate": evidence_status_candidate,
        },
        "deterministic_report": deepcopy(deterministic_report),
        "repair_errors": list(repair_errors or []),
    }
