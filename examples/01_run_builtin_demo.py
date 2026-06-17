"""
Example 01: Run the built-in 3 golden cases.

This script runs the deterministic demo (no API keys, no network calls)
and prints a human-readable summary of each case's diagnosis.

Usage:
    python examples/01_run_builtin_demo.py
"""

from adops_agent.demo import build_demo_summary, format_demo_summary


def main():
    print("=" * 60)
    print("AdOps Diagnosis Agent — Built-in Demo")
    print("=" * 60)
    print()
    print("Running 3 golden cases (no real API calls, no action execution)...")
    print()

    summary = build_demo_summary()

    for case in summary["per_case"]:
        case_id = case["case_id"]
        runbook = case["selected_runbook"]
        status = case["evidence_status"]
        actions = case.get("safe_action_ids", [])
        report = case.get("report_valid", "N/A")

        print(f"--- {case_id} ---")
        print(f"  Runbook:         {runbook}")
        print(f"  Evidence status: {status}")
        print(f"  Safe actions:    {actions if actions else '(none — no action recommended)'}")
        print(f"  Report valid:    {report}")
        print()

    total = summary["total_cases"]
    passed = summary["passed_cases"]
    print(f"Result: {passed}/{total} cases passed")
    print()
    print("This is a rules-first, evidence-grounded diagnostic workflow.")
    print("It does not claim production readiness or real business improvement.")
    print("No real API calls, no real LLM calls, no action execution.")


if __name__ == "__main__":
    main()