"""CLI demo entrypoint for golden case and evaluation summary.

Usage:
    python -m adops_agent.demo
    python -m adops_agent.demo --verbose
"""

from __future__ import annotations

from argparse import ArgumentParser
from copy import deepcopy
import sys
from typing import Any

from adops_agent.evaluation.eval_workflow import (
    evaluate_golden_cases,
    load_golden_cases,
)
from adops_agent.workflow import run_m0_workflow


def build_demo_summary(*, verbose: bool = False) -> dict[str, Any]:
    """Return a structured demo summary combining per-case workflow output
    and the golden case evaluation pass/fail result.

    Parameters
    ----------
    verbose : bool
        When True, include full evidence, claims, report, and workflow_trace
        in each per-case detail.  When False, only include the fields most
        useful in a demo (selected_runbook, evidence_status, safe_action_ids,
        report_valid).

    Returns
    -------
    dict
        ``per_case``: list of per-case dicts with case_id and selected fields.
        ``evaluation``: the result of ``evaluate_golden_cases()``.
    """
    cases = load_golden_cases()
    per_case: list[dict[str, Any]] = []

    for case in cases:
        workflow_input = deepcopy(case["workflow_input"])
        runtime_rows = workflow_input.pop("runtime_rows")
        output = run_m0_workflow(runtime_rows, **workflow_input)

        if verbose:
            detail: dict[str, Any] = {
                "case_id": case["case_id"],
                "selected_runbook": output["selected_runbook"],
                "evidence_status": output["evidence_status"],
                "evidence": output["evidence"],
                "claims": output["claims"],
                "safe_actions": output["safe_actions"],
                "report_valid": output["report_verifier_result"]["valid"],
                "workflow_trace": output["workflow_trace"],
            }
        else:
            detail = {
                "case_id": case["case_id"],
                "selected_runbook": output["selected_runbook"],
                "evidence_status": output["evidence_status"],
                "safe_action_ids": [
                    a["action_id"] for a in output["safe_actions"]
                ],
                "report_valid": output["report_verifier_result"]["valid"],
            }

        per_case.append(detail)

    evaluation = evaluate_golden_cases()

    return {
        "per_case": per_case,
        "total_cases": evaluation["total_cases"],
        "passed_cases": evaluation["passed_cases"],
        "failed_cases": evaluation["failed_cases"],
        "evaluation": (
            evaluation
            if verbose
            else {
                "total_cases": evaluation["total_cases"],
                "passed_cases": evaluation["passed_cases"],
                "failed_cases": evaluation["failed_cases"],
            }
        ),
    }


def format_demo_summary(summary: dict[str, Any]) -> str:
    """Format a demo summary dict into a human-readable string."""
    lines: list[str] = []
    lines.append("=" * 60)
    lines.append("AdOps Diagnosis Agent — Demo Summary")
    lines.append("=" * 60)

    lines.append("")
    lines.append(
        f"Evaluation: {summary['passed_cases']}/{summary['total_cases']} golden cases passed"
    )
    if summary["failed_cases"]:
        lines.append(f"Failed cases: {summary['failed_cases']}")
    else:
        lines.append("All golden cases passed.")

    lines.append("")
    lines.append("-" * 60)
    for case in summary["per_case"]:
        lines.append(f"Case: {case['case_id']}")
        lines.append(f"  selected_runbook : {case['selected_runbook']}")
        lines.append(f"  evidence_status  : {case['evidence_status']}")
        if "safe_action_ids" in case:
            lines.append(f"  safe_action_ids  : {case['safe_action_ids']}")
        else:
            lines.append(
                f"  safe_actions      : {[a['action_id'] for a in case['safe_actions']]}"
            )
        lines.append(f"  report_valid      : {case['report_valid']}")

        if "evidence" in case:
            lines.append(f"  evidence         : {len(case['evidence'])} items")
            for ev in case["evidence"]:
                lines.append(
                    f"    - {ev.get('evidence_id', '?')} "
                    f"({ev.get('source_tool', '?')})"
                )

        if "claims" in case:
            lines.append(f"  claims           : {len(case['claims'])} items")
            for cl in case["claims"]:
                lines.append(
                    f"    - {cl.get('claim_id', '?')} "
                    f"({cl.get('claim_type', '?')})"
                )

        if "workflow_trace" in case:
            lines.append(f"  workflow_trace   :")
            for step in case["workflow_trace"]:
                lines.append(
                    f"    {step.get('step', '?')} -> {step.get('status', '?')}"
                )

        lines.append("")

    lines.append("=" * 60)
    lines.append(
        "No real API calls, no real LLM calls, no action execution."
    )
    lines.append("=" * 60)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, print the demo summary, and return an exit code."""
    parser = ArgumentParser(
        prog="adops_agent.demo",
        description="AdOps Diagnosis Agent — golden case demo summary",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Show full evidence, claims, report, and workflow trace per case",
    )
    args = parser.parse_args(argv)

    try:
        summary = build_demo_summary(verbose=args.verbose)
    except Exception as exc:
        print(f"Error running demo: {exc}", file=sys.stderr)
        return 1

    print(format_demo_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())