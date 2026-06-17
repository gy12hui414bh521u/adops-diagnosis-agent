"""
Example 04: Optional LLM Report boundary explanation.

This script explains the controlled LLM report boundary — what the LLM
can and cannot do — without making any real provider call.

No real API calls. No DEEPSEEK_API_KEY required. No action execution.

The --real-provider flag exists for completeness but is disabled by
default. Even if enabled, it requires DEEPSEEK_API_KEY and may incur
provider charges. Do not use --real-provider unless explicitly approved.

Usage:
    python examples/04_optional_llm_report.py
"""

import argparse
import os
import sys


BOUNDARY_EXPLANATION = """
The LLM report system has strict boundaries:

1. WHAT IT DOES:
   - When --llm-report is passed with DEEPSEEK_API_KEY set, the system
     sends the existing controlled prompt to DeepSeek.
   - The returned text goes through T021's full safety chain:
     strict schema validation, Report Verifier, source-consistency
     checks, bounded retry, and deterministic fallback on failure.
   - If any check fails, the system falls back to the deterministic report.

2. WHAT IT CANNOT DO:
   - The LLM cannot change diagnosis, evidence_status, evidence, claims,
     safe_actions, or any workflow result.
   - The LLM is a rendering layer, not a diagnostic layer.
   - The LLM cannot execute actions or make real API calls to ad platforms.

3. DEFAULT BEHAVIOR (no API key):
   - Without DEEPSEEK_API_KEY, --llm-report prints a warning and uses
     the deterministic report.
   - This example runs in that default mode.
   - No network calls, no provider charges.

4. CONTROLLED PATH SAFETY:
   - Provider content must pass strict report schema validation.
   - Report Verifier checks source consistency.
   - Bounded retry prevents infinite loops.
   - Deterministic fallback always available as safety net.

This example does NOT call DeepSeek.
It only prints the boundary explanation above.
"""


def main():
    parser = argparse.ArgumentParser(
        description="Explain the LLM report boundary (no real provider call by default)"
    )
    parser.add_argument(
        "--real-provider",
        action="store_true",
        default=False,
        help="NOT RECOMMENDED: attempt a real DeepSeek call if DEEPSEEK_API_KEY is set. "
             "This may incur provider charges. Do not use unless explicitly approved.",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("AdOps Diagnosis Agent — LLM Report Boundary Explanation")
    print("=" * 60)
    print()
    print("Mode: deterministic (no real provider call)")
    print("DEEPSEEK_API_KEY present:", "yes" if os.getenv("DEEPSEEK_API_KEY") else "no")
    print()

    if args.real_provider and os.getenv("DEEPSEEK_API_KEY"):
        print("WARNING: --real-provider and DEEPSEEK_API_KEY are both set.")
        print("This example does NOT execute a real provider call regardless.")
        print("To run an actual LLM report, use:")
        print("    python -m adops_agent.demo --llm-report")
        print()
        print("This may incur provider charges. Do not run unless explicitly approved.")
        print()

    print(BOUNDARY_EXPLANATION)

    print("=" * 60)
    print("Summary: The LLM is a constrained rendering layer only.")
    print("It cannot change the diagnosis, evidence, claims, or actions.")
    print("This example made no network calls and no provider charges.")
    print("=" * 60)


if __name__ == "__main__":
    main()