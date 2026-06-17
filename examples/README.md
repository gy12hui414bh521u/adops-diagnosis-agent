# Examples

Runnable scripts that demonstrate the AdOps Diagnosis Agent without any API keys or network calls.

**Start here before reading the full documentation.**

## Quick Start

```powershell
# From the repository root directory:
.\my-ad-optimizer\Scripts\python.exe examples\01_run_builtin_demo.py
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py
.\my-ad-optimizer\Scripts\python.exe examples\03_generate_html_preview.py --output review_preview.html
.\my-ad-optimizer\Scripts\python.exe examples\04_optional_llm_report.py
```

## Examples

| # | Script | What it shows |
|---|--------|---------------|
| 01 | `01_run_builtin_demo.py` | Runs all 3 golden cases and prints a human-readable summary |
| 02 | `02_run_single_case_with_evidence.py` | Walks through one case with input, evidence, claims, actions, and diagnosis |
| 03 | `03_generate_html_preview.py` | Generates a static HTML review preview (no server needed) |
| 04 | `04_optional_llm_report.py` | Explains the LLM report boundary — no real provider call by default |

## Sample Output Walkthroughs

These documents explain what each golden case does and why, in plain language:

| Case | File | Diagnosis |
|------|------|-----------|
| CPA Spike | `sample_outputs/cpa_spike_walkthrough.md` | CPA spike detected, CVR identified as driver |
| Tracking Risk | `sample_outputs/tracking_risk_walkthrough.md` | Data quality blocked, tracking check recommended |
| Low Sample | `sample_outputs/fallback_low_sample_walkthrough.md` | Insufficient data, observation extension recommended |

## Important Caveats

- All examples use built-in synthetic golden cases, not real advertising data.
- No real API calls, no real LLM calls, no action execution.
- The project does not claim production readiness, real business improvement, or confirmed root cause.
- `04_optional_llm_report.py` defaults to deterministic mode and does not call DeepSeek.