"""CLI demo entrypoint for golden case and evaluation summary.

Usage:
    python -m adops_agent.demo
    python -m adops_agent.demo --verbose
    python -m adops_agent.demo --llm-report   (requires DEEPSEEK_API_KEY)
"""

from __future__ import annotations

import os
from argparse import ArgumentParser
from copy import deepcopy
import sys
from typing import Any, Callable

from adops_agent.agent.llm_report_writer import LLMClient, write_controlled_llm_report
from adops_agent.agent.providers.deepseek_adapter import DeepSeekAdapter, DeepSeekAdapterError
from adops_agent.evaluation.eval_workflow import (
    evaluate_golden_cases,
    load_golden_cases,
)
from adops_agent.workflow import run_m0_workflow


def _run_llm_report_for_first_case(
    *,
    llm_client: LLMClient,
    workflow_output: dict[str, Any],
) -> dict[str, Any]:
    """Run T021 controlled LLM report writing for the first golden case.

    Returns the write_controlled_llm_report result dict, which contains
    ``fallback_used``, ``retry_count``, ``verifier_errors``, and ``report``.
    The LLM cannot change diagnosis, evidence_status, evidence, claims,
    safe_actions, or workflow results.  The returned report is the LLM-rendered
    report if it passed verification, or the deterministic fallback report
    otherwise.
    """
    return write_controlled_llm_report(
        llm_client=llm_client,
        evidence=workflow_output["evidence"],
        claims=workflow_output["claims"],
        safe_actions=workflow_output["safe_actions"],
        runbook_trace=workflow_output.get("runbook_trace", []),
        evidence_status=workflow_output.get("evidence_status"),
        evidence_status_candidate=workflow_output.get(
            "evidence_gate", {}
        ).get("evidence_status_candidate"),
    )


def build_demo_summary(
    *,
    verbose: bool = False,
    llm_report: bool = False,
    llm_client_factory: Callable[[], LLMClient] | None = None,
) -> dict[str, Any]:
    """Return a structured demo summary combining per-case workflow output
    and the golden case evaluation pass/fail result.

    Parameters
    ----------
    verbose : bool
        When True, include full evidence, claims, report, and workflow_trace
        in each per-case detail.
    llm_report : bool
        When True, attempt a controlled LLM report render for the first case
        using the T021 safety chain.  Requires DEEPSEEK_API_KEY in the
        environment unless ``llm_client_factory`` is provided (for testing).
    llm_client_factory : callable or None
        Optional factory that returns an LLMClient callable.  Used for
        dependency injection in tests.  When None and ``llm_report`` is True,
        a DeepSeekAdapter is created from environment variables.

    Returns
    -------
    dict
        ``per_case``: list of per-case dicts with case_id and selected fields.
        ``evaluation``: the result of ``evaluate_golden_cases()``.
        ``llm_report_result``: present only when ``llm_report`` is True.
          Contains ``attempted``, ``fallback_used``, ``fallback_reason``,
          ``verifier_errors``, and optionally ``report``.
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

    result: dict[str, Any] = {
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

    if llm_report:
        first_case = cases[0]
        first_workflow_input = deepcopy(first_case["workflow_input"])
        first_runtime_rows = first_workflow_input.pop("runtime_rows")
        first_output = run_m0_workflow(first_runtime_rows, **first_workflow_input)

        llm_report_result: dict[str, Any] = {
            "attempted": True,
            "fallback_used": True,
            "fallback_reason": None,
            "verifier_errors": [],
        }

        try:
            if llm_client_factory is not None:
                client = llm_client_factory()
            else:
                client = DeepSeekAdapter()

            llm_result = _run_llm_report_for_first_case(
                llm_client=client,
                workflow_output=first_output,
            )
            llm_report_result["fallback_used"] = llm_result["fallback_used"]
            llm_report_result["verifier_errors"] = llm_result.get(
                "verifier_errors", []
            )
            if not llm_result["fallback_used"]:
                llm_report_result["report"] = llm_result["report"]
                llm_report_result["fallback_reason"] = None
            else:
                errors = llm_result.get("verifier_errors", [])
                if errors:
                    llm_report_result["fallback_reason"] = (
                        "LLM output did not pass verification; "
                        "deterministic fallback used. "
                        f"Errors: {errors}"
                    )
                else:
                    llm_report_result["fallback_reason"] = (
                        "LLM call failed or returned unusable output; "
                        "deterministic fallback used."
                    )
        except DeepSeekAdapterError as exc:
            llm_report_result["fallback_reason"] = (
                f"DeepSeek adapter error: {exc}"
            )
        except (TypeError, ValueError) as exc:
            llm_report_result["fallback_reason"] = (
                f"Configuration or input error: {exc}"
            )

        result["llm_report_result"] = llm_report_result

    return result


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

    if "llm_report_result" in summary:
        lr = summary["llm_report_result"]
        lines.append("-" * 60)
        lines.append("LLM Report Rendering (--llm-report):")
        lines.append(f"  Attempted       : {lr['attempted']}")
        lines.append(f"  Fallback used   : {lr['fallback_used']}")
        if lr.get("fallback_reason"):
            lines.append(f"  Fallback reason  : {lr['fallback_reason']}")
        if lr.get("verifier_errors"):
            lines.append(f"  Verifier errors  : {lr['verifier_errors']}")
        lines.append("")

    lines.append("=" * 60)
    if "llm_report_result" in summary and not summary["llm_report_result"]["fallback_used"]:
        lines.append(
            "LLM report rendered successfully through T021 safety chain.\n"
            "LLM did NOT change diagnosis, evidence_status, evidence,\n"
            "claims, safe_actions, or workflow results.\n"
            "May incur provider charges when DEEPSEEK_API_KEY is set."
        )
    elif "llm_report_result" in summary:
        lines.append(
            "LLM report fell back to deterministic template.\n"
            "LLM did NOT change diagnosis, evidence_status, evidence,\n"
            "claims, safe_actions, or workflow results."
        )
    else:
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
    parser.add_argument(
        "--llm-report",
        action="store_true",
        default=False,
        help=(
            "Attempt controlled LLM report rendering for the first golden "
            "case via DeepSeek. Requires DEEPSEEK_API_KEY. May incur "
            "provider charges. Falls back to deterministic report on failure."
        ),
    )
    args = parser.parse_args(argv)

    if args.llm_report and not os.getenv("DEEPSEEK_API_KEY"):
        print(
            "Note: --llm-report specified but DEEPSEEK_API_KEY is not set.\n"
            "Falling back to deterministic report. Set DEEPSEEK_API_KEY to "
            "enable real provider calls.\n",
            file=sys.stderr,
        )
        args.llm_report = False

    try:
        summary = build_demo_summary(
            verbose=args.verbose,
            llm_report=args.llm_report,
        )
    except Exception as exc:
        print(f"Error running demo: {exc}", file=sys.stderr)
        return 1

    print(format_demo_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())