"""
Example 02: Run a single case with full evidence walkthrough.

This script picks the CPA spike golden case, runs the M0 workflow,
and prints the input data, selected runbook, evidence items, claims,
safe actions, and a plain-language explanation — without any API keys.

Usage:
    python examples/02_run_single_case_with_evidence.py
"""

import argparse

from adops_agent.demo import build_demo_summary


def print_input_summary(per_case):
    print("  Input summary (built-in golden case, not real data):")
    for ev in per_case.get("evidence", []):
        eid = ev.get("evidence_id", "?")
        tool = ev.get("source_tool", "?")
        if "metric" in eid and "current_value" in ev and "baseline_value" in ev:
            metric = ev.get("metric", "?")
            cur = ev["current_value"]
            base = ev["baseline_value"]
            print(f"    {eid}: {metric} baseline={base} current={cur}")


def print_key_evidence(per_case):
    print("  Key evidence:")
    for ev in per_case.get("evidence", []):
        eid = ev.get("evidence_id", "?")
        tool = ev.get("source_tool", "?")
        if "alert" in eid:
            metric = ev.get("metric", "?")
            change = ev.get("change_pct", "?")
            severity = ev.get("severity", "?")
            print(f"    {eid}: {metric} spike +{change}%, severity={severity}")
        elif "driver" in eid:
            driver = ev.get("metric_driver", "?")
            reason = ev.get("driver_reason", "")
            print(f"    {eid}: driver={driver}")
            print(f"      Reason: {reason}")
        elif "data_quality" in eid:
            dq_status = ev.get("data_quality_status", "?")
            reason = ev.get("reason", "")
            print(f"    {eid}: status={dq_status}")
            print(f"      Reason: {reason}")
        elif "reliability" in eid:
            reliability = ev.get("reliability", "?")
            reasons = ev.get("reason_codes", [])
            print(f"    {eid}: reliability={reliability}, reasons={reasons}")


def print_claims(per_case):
    print("  Claims:")
    for claim in per_case.get("claims", []):
        cid = claim.get("claim_id", "?")
        ctype = claim.get("claim_type", "?")
        stmt = claim.get("statement", "")
        print(f"    {cid} ({ctype}): {stmt}")


def print_safe_actions(per_case):
    actions = per_case.get("safe_actions", [])
    if not actions:
        print("  Safe actions: (none — no action recommended)")
    else:
        print("  Safe actions:")
        for action in actions:
            aid = action.get("action_id", "?")
            atype = action.get("action_type", "?")
            desc = action.get("description", "")
            risk = action.get("risk", "?")
            print(f"    {aid} ({atype}, risk={risk}): {desc}")


def print_explanation(case_id, runbook, status, actions):
    explanations = {
        "cpa_spike_clean": (
            "\n  Plain-language explanation:\n"
            "  The system detected a CPA spike with sufficient evidence.\n"
            "  CVR dropped 40% while CPC stayed stable, which means the\n"
            "  CPA increase is driven by the CVR decline at the metric level.\n"
            "  This is a metric-level observation, not a confirmed root cause.\n"
            "  No budget action is recommended — the runbook produces claims\n"
            "  and evidence only."
        ),
        "tracking_risk": (
            "\n  Plain-language explanation:\n"
            "  The system observed that reported conversions dropped to near-zero\n"
            "  while traffic and spend continued. This flags a data quality risk,\n"
            "  not a confirmed tracking failure. The system blocks budget changes\n"
            "  and recommends checking tracking setup before taking any action."
        ),
        "fallback_low_sample": (
            "\n  Plain-language explanation:\n"
            "  The system received too few data points to support any reliable\n"
            "  diagnosis. Instead of guessing, it safely recommends extending\n"
            "  the observation window. No budget or campaign action is taken."
        ),
    }
    print(explanations.get(case_id, ""))


def main():
    parser = argparse.ArgumentParser(
        description="Walk through a single golden case with full evidence"
    )
    parser.add_argument(
        "--case",
        type=int,
        default=0,
        choices=[0, 1, 2],
        help="Case index: 0=cpa_spike_clean, 1=tracking_risk, 2=fallback_low_sample",
    )
    args = parser.parse_args()

    case_names = {
        0: "cpa_spike_clean",
        1: "tracking_risk",
        2: "fallback_low_sample",
    }

    print("=" * 60)
    print("AdOps Diagnosis Agent — Single Case Evidence Walkthrough")
    print("=" * 60)
    print()
    print(f"Selected case: {case_names[args.case]} (index {args.case})")
    print("No real API calls, no action execution.")
    print()

    summary = build_demo_summary(verbose=True)
    per_case = summary["per_case"][args.case]

    print(f"--- {per_case['case_id']} ---")
    print(f"  Runbook:         {per_case['selected_runbook']}")
    print(f"  Evidence status: {per_case['evidence_status']}")
    print(f"  Report valid:    {per_case.get('report_valid', 'N/A')}")
    print()

    print_input_summary(per_case)
    print_key_evidence(per_case)
    print_claims(per_case)
    print_safe_actions(per_case)
    print_explanation(
        per_case["case_id"],
        per_case["selected_runbook"],
        per_case["evidence_status"],
        per_case.get("safe_actions", []),
    )

    print()
    print("This uses built-in synthetic data, not real advertising metrics.")
    print("It does not claim production readiness or confirmed root cause.")


if __name__ == "__main__":
    main()