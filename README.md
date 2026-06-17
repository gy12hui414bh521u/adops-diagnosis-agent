# AdOps Diagnosis Agent

A rules-first, evidence-grounded prototype for diagnosing advertising performance anomalies without executing changes in a real ad account.

## Quick Examples

Start here before reading the full documentation:

```powershell
.\my-ad-optimizer\Scripts\python.exe examples\01_run_builtin_demo.py
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py
.\my-ad-optimizer\Scripts\python.exe examples\03_generate_html_preview.py --output review_preview.html
.\my-ad-optimizer\Scripts\python.exe examples\04_optional_llm_report.py
```

| Example | What it shows |
|---------|---------------|
| `01_run_builtin_demo.py` | All 3 golden cases with human-readable summary |
| `02_run_single_case_with_evidence.py` | One case with full evidence, claims, actions, and plain-language explanation |
| `03_generate_html_preview.py` | Static HTML review preview (no server needed) |
| `04_optional_llm_report.py` | LLM report boundary explanation (no real provider call) |

Walkthrough documents explain each case in plain language:

- [CPA Spike walkthrough](examples/sample_outputs/cpa_spike_walkthrough.md): metric-level evidence, CVR as driver
- [Tracking Risk walkthrough](examples/sample_outputs/tracking_risk_walkthrough.md): data quality blocked, budget change denied
- [Low Sample walkthrough](examples/sample_outputs/fallback_low_sample_walkthrough.md): insufficient data, safe degradation

No real API calls, no real LLM calls, no action execution. See [examples/README.md](examples/README.md) for details.

## Current Milestone

Completed:

- M0 Rules-only Core MVP (T001-T020)
- M1 Controlled LLM Report Writer (T021)
- M1.2 RG1-lite Rule Governance Foundation (T022-T023)
- M1.5 Diagnosis Q&A + Investigation Planner (T026-T030, A0 mainline, A1 controlled experiment)
- M1.7 NL Intent Parser (T031)
- M2 Semi-synthetic Data + Classifier + Ablation + Ambiguity Explainer (T032-T036)
- Track A Closeout (T037-T043)
- Track B Polish (T044-T047, T047.5)
- Track C Second-stage Implementation (T050-T055)

Track C additions (demo/productization candidates, not production systems):

- T051: Lightweight Diagnosis Log (JSONL persistence, allowlisted summary fields only)
- T053: Attribution Delay Checker Prototype (supplementary evidence tool, risk levels: unlikely/possible/not_assessed, never "likely" or "confirmed")
- T054: Seasonality-aware Baseline Prototype (weekday-aligned baseline row selection, standalone, not replacing existing baseline)
- T052: Static HTML Review Preview (read-only, no server, allowlisted display fields only)
- T055: More Realistic Public Dataset Samples (Criteo-style and Avazu-style synthetic local fixtures for ETL testing)

The M0 workflow processes runtime-visible daily metrics, selects a blind baseline, detects a CPA spike or data-quality risk, runs a fixed diagnostic runbook, produces grounded claims and allowlisted recommendations, verifies the report, and assigns final `evidence_status` through EvidenceGate.

LLM does not participate in runtime/mainline evidence_status / confidence / action decisions. The M1 LLM-style variant in T035 is used only for offline/mock ablation comparison and is not wired into the mainline workflow.

T047.5 verified that the real DeepSeek adapter can make one provider call and the result enters the T021 controlled path. The LLM did not change diagnosis, evidence, claims, actions, or evidence_status. This only proves transport/controlled-path correctness, not that LLM improves diagnosis quality or business outcomes.

RG2-full was not triggered. T024 Rule Registry / Rule Linter has not started. This is a conditional skip, not an omission.

See [M0-M2 milestone review](docs/MILESTONE_REVIEW_M0_M2.md) for the comprehensive review covering core design, ablation conclusions, and limitations. See [Post-Track-C project review](docs/POST_TRACK_C_PROJECT_REVIEW.md) for Track A/B/C completion summary.

## Recommended Demo Path

Windows PowerShell:

```powershell
cd E:\project4-ad-optimizer
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -c "import adops_agent; print('adops_agent import: OK')"
.\my-ad-optimizer\Scripts\python.exe -m pytest --version
```

Expected health-check output includes `True`, Python 3.10 or newer,
`adops_agent import: OK`, and a pytest version. The repository's existing
`my-ad-optimizer` environment is the primary demo path; an editable reinstall
is not required when these checks pass.

Run all tests:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Run the demo command:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo
```

For full evidence, claims, and workflow trace per case:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose
```

For optional controlled LLM report rendering (requires `DEEPSEEK_API_KEY`):

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

Without `DEEPSEEK_API_KEY`, `--llm-report` is silently ignored. The LLM cannot change diagnosis, evidence, claims, actions, or final `evidence_status`.

Expected milestone results are `839 passed, 6 skipped` and `3` of `3` golden cases passed.

To generate a read-only HTML review preview:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui
```

This creates `review_preview.html` from the deterministic demo summary. Use `--log path/to/diagnosis.jsonl` to display T051 diagnosis log records. No server needed — open the HTML file in any browser. The preview is read-only and does not execute actions.

The previous PowerShell one-liner still works:

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

## Optional Fresh Development Setup

Prepare this before a demo, not during screen sharing:

```powershell
cd E:\project4-ad-optimizer
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

The editable install uses isolated build dependencies and may require package
index access. If it stalls at `Installing build dependencies`, stop it, confirm
network/package-index access, install or upgrade `pip setuptools`, and retry
before the demo. Do not replace a known-working demo environment immediately
before presenting.

The project includes a CLI demo entrypoint (`python -m adops_agent.demo`) and a static HTML review preview (`python -m adops_agent.ui`). There is no web UI or Streamlit interface.

## Optional DeepSeek Adapter

The project includes an optional DeepSeek-compatible callable for T021's
Controlled LLM Report Writer. Default tests and the standard demo do not need
an API key and do not make real provider calls.

For an explicitly approved real call, configure environment variables in the
current PowerShell session:

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
$env:DEEPSEEK_BASE_URL = "https://api.deepseek.com"  # optional
$env:DEEPSEEK_MODEL = "deepseek-chat"                # optional
```

The adapter does not read `.env` files. Real calls may incur provider charges.
It is only a transport callable: returned content still passes through T021's
schema validation, Report Verifier, bounded retry, and deterministic fallback.
The LLM cannot change diagnosis, evidence, claims, actions, or final
`evidence_status`.

T047.5 verified the real DeepSeek adapter can make one provider call that
successfully enters the T021 controlled path. This proves transport/controlled-path
correctness only, not that LLM improves diagnosis quality or business outcomes.

## Diagnosis Log

The project includes a lightweight JSONL diagnosis log (`adops_agent.storage.diagnosis_log`) for persisting workflow diagnosis summaries. It saves allowlisted summary fields only (workflow_id, timestamp, selected_runbook, evidence_status, safe_action_ids, report_valid) and strips all hidden/eval metadata. It does not use any external database. It is not auto-wired into the workflow; save/load are called explicitly.

## Optional Real Provider Smoke Tests

The project includes optional smoke tests that verify the DeepSeek adapter can
make a real provider call and that the result enters the T021 controlled report
path. These tests are **skipped by default** and require dual opt-in:

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
$env:ADOPS_RUN_REAL_LLM_SMOKE = "1"
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v
```

Both environment variables must be set. If either is missing, all real-call
tests are skipped. The default full suite never makes real network calls.
Real calls may incur provider charges. This is a transport/controlled-path
check only, not ablation evidence.

## Track C Prototype Tools

The following tools were added in Track C as demo/productization candidates.
They are standalone prototypes, not wired into the M0 workflow, and do not
claim production-level accuracy or real business improvement:

- **Attribution Delay Checker** (T053): supplementary evidence tool. Outputs risk levels (unlikely/possible/not_assessed). "possible" is a hypothesis, never a confirmed diagnosis. Data quality priority: suspicious/blocked data returns "not_assessed".
- **Seasonality-aware Baseline** (T054): weekday-aligned baseline row selection. Does not aggregate metrics or replace the existing blind baseline.
- **Static HTML Review Preview** (T052): read-only HTML file generation. Displays allowlisted summary fields only. No server, no JavaScript, no actions.
- **Public Dataset Samples** (T055): Criteo-style and Avazu-style synthetic local CSV fixtures for ETL mapping testing. Not real data downloads. Not benchmarks.

## Documentation

- [Resume / Interview positioning](docs/RESUME_POSITIONING.md)
- [Post-Track-C project review](docs/POST_TRACK_C_PROJECT_REVIEW.md)
- [Ablation result report](docs/ABLATION_RESULT_REPORT.md)
- [M0-M2 milestone review](docs/MILESTONE_REVIEW_M0_M2.md)
- [M0-M1 milestone review](docs/MILESTONE_REVIEW_M0_M1.md)
- [Demo guide](docs/DEMO_GUIDE.md)
- [Architecture overview](docs/ARCHITECTURE_OVERVIEW.md)
- [Authoritative specification](SPEC.md)
- [Development roadmap](ROADMAP.md)

## Safety Principles

- Rules-first metric calculation and diagnosis
- Strict runtime/evaluation metadata separation
- Claims grounded in existing evidence IDs
- Recommendations restricted to a safe action allowlist
- LLM cannot change diagnosis, final status, claims, evidence, or actions
- No real advertising API calls or action execution
- All Track C tools are standalone prototypes, not production systems

## Scope

This repository demonstrates and evaluates a controlled diagnostic workflow and regression harness. It does not claim production readiness, real-world causal diagnosis, or real advertising performance improvement. Track C prototype tools (attribution delay checker, seasonal baseline, review UI, public dataset samples) are demo/productization candidates, not production systems.