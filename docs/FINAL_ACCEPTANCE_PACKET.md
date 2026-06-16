# Final Acceptance Packet — AdOps Diagnosis Agent

> This document records the final repo state at post-Track-C closeout (T056).
> The pre-T056 HEAD commit is `0a2d712`.
> The final T056 commit hash is recorded in the Review Packet, not here,
> to avoid self-referential commit hashes.

---

## 1. Verification Commands and Results

### 1.1 Full Test Suite

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest --tb=no -q
```

Result: **839 passed, 6 skipped in 4.57s**

The 6 skipped tests are dual-opt-in real-provider smoke tests (T047).

### 1.2 Default Demo

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo
```

Result:

```text
Evaluation: 3/3 golden cases passed

Case: cpa_spike_clean
  selected_runbook : cpa_spike
  evidence_status  : sufficient
  safe_action_ids  : []
  report_valid      : True

Case: tracking_risk
  selected_runbook : tracking_health
  evidence_status  : data_quality_blocked
  safe_action_ids  : ['check_tracking_setup', 'check_conversion_mapping', 'do_not_execute_budget_change']
  report_valid      : True

Case: fallback_low_sample
  selected_runbook : fallback
  evidence_status  : insufficient_data
  safe_action_ids  : ['extend_observation_window']
  report_valid      : True

No real API calls, no real LLM calls, no action execution.
```

### 1.3 Static HTML Review Preview

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --output <temp_path>
```

Result: Review preview HTML generated successfully. Contains disclaimer "Read-only preview. No actions executed. Not production." Only allowlisted display fields shown.

### 1.4 LLM Report Demo (No API Key)

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

Result:

```text
Note: --llm-report specified but DEEPSEEK_API_KEY is not set.
Falling back to deterministic report.

Evaluation: 3/3 golden cases passed
(same per-case output as default)

No real API calls, no real LLM calls, no action execution.
```

### 1.5 Real DeepSeek Controlled Smoke (T047.5, one-time execution)

```powershell
$env:DEEPSEEK_API_KEY = "<key>"
$env:ADOPS_RUN_REAL_LLM_SMOKE = "1"
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v
```

Result: **9 passed in 70.34s** (6 real-call + 3 default-skip behavior).
Demo `--llm-report`: 3/3 golden cases passed, `Fallback used: False`.
LLM did NOT change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results.
API key was cleared after testing. No key was committed or logged.

### 1.6 Git Status

```powershell
git status --short
```

Result: No tracked file modifications. No uncommitted source or test changes. `.codex/` and `.env` files are gitignored.

---

## 2. Pre-T056 HEAD Commit

```text
0a2d712 gitignore: add .env and .codex/ to prevent secret leakage
```

The final T056 commit hash is recorded in the Review Packet, not here.

---

## 3. Demo Paths

```powershell
# Default demo (no API key, no network, no LLM)
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo

# Verbose demo
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose

# Static HTML review preview (no server, no API key)
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui

# Optional controlled LLM report (requires DEEPSEEK_API_KEY)
$env:DEEPSEEK_API_KEY = "<your-key>"
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

---

## 4. Completed Milestones and Tasks

| Milestone | Tasks | Status |
|---|---|---|
| M0 Rules-only Core MVP | T001-T020 | Completed |
| M1 Controlled LLM Report Writer | T021 | Completed |
| M1.2 RG1-lite Rule Governance | T022-T023 | Completed |
| M1.5 Diagnosis Q&A / Planner | T026-T030 | Completed |
| M1.7 NL Intent Parser | T031 | Completed |
| M2 Semi-synthetic / Ablation / Ambiguity | T032-T036 | Completed |
| Track A Closeout | T037-T043 | Completed |
| Track B Polish | T044-T047 | Completed |
| T047.5 Real DeepSeek Controlled Smoke | T047.5 | Completed |
| Track C Second-stage | T050-T055 | Completed |

Conditionally skipped:

- T024 Rule Registry + Rule Linter: RG2-full trigger not met (ADR-015)
- T025 Rule Diff Report: RG2-full trigger not met (ADR-015)

Track C additions (standalone prototypes, not production systems):

- T051: Lightweight Diagnosis Log (JSONL, allowlisted fields, hidden-metadata stripping)
- T053: Attribution Delay Checker Prototype (risk levels: unlikely/possible/not_assessed, never "likely" or "confirmed")
- T054: Seasonality-aware Baseline Prototype (weekday-aligned row selection, not replacing existing baseline)
- T052: Static HTML Review Preview (read-only, allowlisted display fields, no server)
- T055: More Realistic Public Dataset Samples (Criteo-style and Avazu-style synthetic fixtures for ETL testing)

---

## 5. Known Limitations

1. **Not production-ready.** This project demonstrates and evaluates a controlled diagnostic workflow and regression harness. It does not claim production readiness, real-world causal diagnosis, or real advertising performance improvement.

2. **No real advertising API integration.** No real ad platform connections, no real campaign data, no real budget modification.

3. **No action execution.** Safe actions are recommendations only. The system does not pause campaigns, change bids, or modify budgets.

4. **Golden cases are not statistical evaluation.** Three golden cases verify regression; they do not constitute a statistical benchmark.

5. **Semi-synthetic data is not real-world data.** Public dataset ETL and semi-synthetic injection produce controlled test inputs, not real business metrics. Criteo-style and Avazu-style fixtures are synthetic, not real data downloads.

6. **LLM is a rendering layer, not a diagnostic engine.** The LLM report writer and LLM-assisted Analyst are constrained outputs; they cannot change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results.

7. **A1 LLM Analyst is not in mainline.** ADR-016 preserves A0 template as the mainline Analyst. A1 is available for comparison but does not replace A0.

8. **T047.5 real DeepSeek smoke proves transport/controlled-path only.** It does not prove that LLM improves diagnosis quality or business outcomes.

9. **RG2-full not triggered.** With 4 active rules, fewer than 3 weekly changes, and no safety test failures, the project remains on RG1-lite governance.

10. **No confirmed business root cause.** All diagnostic outputs use hedge language (metric driver, suspected, insufficient data). No output claims a confirmed real-world root cause.

11. **Track C tools are standalone prototypes.** Attribution delay checker, seasonal baseline, review UI, and public dataset fixtures are not wired into the M0 workflow and do not claim production-level accuracy.

12. **Attribution delay checker is a risk hypothesis tool.** "Possible" attribution delay risk is a hypothesis requiring further investigation, not a confirmed diagnosis.

13. **Seasonal baseline does not replace the existing baseline.** It is a standalone prototype for weekday-aligned comparison, not integrated into the M0 workflow.

14. **Review UI is read-only preview only.** It does not execute actions, connect to APIs, or modify any system state.

---

## 6. Deferred Items

### 6.1 Conditional Skips

- **T024 Rule Registry + Rule Linter**: Conditionally skipped per ADR-015.
- **T025 Rule Diff Report**: Conditionally skipped per ADR-015.

### 6.2 Track D — Third-stage / Deferred / Not Now

- Real Google/Meta/TikTok Ads API
- Real budget modification or action execution
- Postgres, ClickHouse, Grafana, Metabase
- LangGraph orchestration
- RAG / vector database / graph memory
- Creative generation / refresh brief
- Action log / action review
- Statistical significance testing
- More runbooks (after T053/T054 provide foundation)

---

## 7. Key Design Decisions

| ID | Decision | Task |
|---|---|---|
| ADR-015 | Continue RG1-lite; T024/T025 conditionally skipped | T023 |
| ADR-016 | Keep A0 template as mainline Analyst; A1 not in mainline | T030 |

---

## 8. Documentation Index

- [Authoritative Specification](SPEC.md)
- [Development Roadmap](ROADMAP.md)
- [Progress Log](PROGRESS.md)
- [Design Decisions](DECISIONS.md)
- [Glossary](GLOSSARY.md)
- [M0-M2 Milestone Review](docs/MILESTONE_REVIEW_M0_M2.md)
- [Post-Track-C Project Review](docs/POST_TRACK_C_PROJECT_REVIEW.md)
- [Resume / Interview Positioning](docs/RESUME_POSITIONING.md)
- [Demo Guide](docs/DEMO_GUIDE.md)
- [Architecture Overview](docs/ARCHITECTURE_OVERVIEW.md)
- [Public Dataset Notes](docs/PUBLIC_DATASET_NOTES.md)
- [SPEC Gap Audit](docs/SPEC_GAP_AUDIT_POST_T036.md)

---

## 9. What This Project Does Not Claim

- Production readiness or real advertising account integration
- Real budget optimization or action execution
- Confirmed tracking failure or confirmed business root cause
- Statistical significance or real-world diagnostic accuracy
- Real ROAS or CPA improvement
- That three golden cases constitute statistical evaluation
- That the LLM has been proven to improve diagnosis quality or business outcomes
- That Track C prototype tools are production systems
- That attribution delay checker confirms real attribution delay
- That seasonal baseline replaces the existing workflow baseline
- That public dataset fixtures are real data or benchmarks
- That the Policy Engine Lite owns the M0 final status

Accurate phrasing:

> This project demonstrates a deterministic, evidence-grounded diagnostic workflow with safety checks, regression cases, and standalone second-stage prototypes (attribution delay checker, seasonal baseline, review UI, public dataset fixtures). Real-world validation and execution are outside the current milestone.