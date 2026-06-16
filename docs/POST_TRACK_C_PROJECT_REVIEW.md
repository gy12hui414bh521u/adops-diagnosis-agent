# Post-Track-C Project Review — AdOps Diagnosis Agent

> This document summarizes the project state after Track A closeout, Track B polish, and Track C second-stage implementation are complete.

---

## 1. Project Summary

The AdOps Diagnosis Agent is a rules-first, evidence-grounded prototype for diagnosing advertising performance anomalies. It does not execute actions in real ad accounts. It demonstrates that structured tools, safe actions, and ablation-tested LLM boundaries can produce reliable diagnostic conclusions — and honestly evaluates whether LLM adds value beyond rules and small classifiers.

---

## 2. Completed Tracks

### Track A — MVP Core (T001-T020)

M0 rules-only deterministic pipeline: metric calculation, anomaly detection, data quality checking, runbook routing, claim generation, safe action selection, report writing, report verification, and EvidenceGate.

### Track B — MVP Polish / Low-risk Improvements (T044-T047, T047.5)

- T044: Ambiguity Explainer integration with shared AnalystVerifier
- T045: M2 regression boundary expansion
- T046: Ablation Result Report (ADR-016: keep A0 mainline)
- T047: Optional DeepSeek smoke test (dual opt-in, skipped by default)
- T047.5: Real DeepSeek controlled smoke verification (9/9 passed, LLM did not change diagnosis)

### Track C — Second-stage Prototypes (T050-T055)

- T050: Second-stage scope planning
- T051: Lightweight Diagnosis Log (JSONL persistence, allowlisted summary fields, hidden-metadata stripping)
- T053: Attribution Delay Checker Prototype (risk levels: unlikely/possible/not_assessed, never "likely" or "confirmed", data quality priority)
- T054: Seasonality-aware Baseline Prototype (weekday-aligned row selection, standalone, not replacing existing baseline)
- T052: Static HTML Review Preview (read-only, allowlisted display fields, no server, no JavaScript)
- T055: More Realistic Public Dataset Samples (Criteo-style and Avazu-style synthetic local fixtures for ETL mapping testing)

---

## 3. Current Test Baseline

```
839 passed, 6 skipped
3/3 golden cases passed
```

The 6 skipped tests are dual-opt-in real-provider smoke tests (T047).

---

## 4. Current Capabilities

| Capability | Status | Notes |
|---|---|---|
| Deterministic M0 workflow | Complete | Rules-first, no LLM in mainline |
| Evidence-grounded claims | Complete | Every claim cites evidence_id |
| Safe action allowlist | Complete | 5 safe actions, 7 forbidden actions |
| EvidenceGate | Complete | Policy-based final status assignment |
| Report verification | Complete | Schema, source-consistency, claim-grounding checks |
| Runtime/eval separation | Complete | Recursive hidden-metadata rejection |
| Ablation framework | Complete | Three-way: rules-only, small classifier, LLM-style (A0 mainline) |
| RG1-lite rule governance | Complete | YAML-based rules with rule_id, priority, policy_trace |
| Controlled LLM report writer | Complete | T021 safety chain, deterministic fallback |
| Diagnosis Log | Complete | JSONL persistence, allowlisted fields only |
| Attribution Delay Checker | Complete | Standalone supplementary evidence, never "likely" or "confirmed" |
| Seasonality-aware Baseline | Complete | Standalone weekday-aligned prototype, not wired into M0 |
| Static HTML Review Preview | Complete | Read-only, allowlisted display fields, no server |
| Public Dataset ETL Fixtures | Complete | Criteo-style and Avazu-style synthetic samples |
| Real DeepSeek smoke | Verified (T047.5) | 9/9 passed, transport/controlled-path only |

---

## 5. Current Demo Paths

```powershell
# Test suite
.\my-ad-optimizer\Scripts\python.exe -m pytest

# Deterministic demo (no API key needed)
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo

# Verbose demo
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose

# Static HTML review preview
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui

# Optional controlled LLM report (requires DEEPSEEK_API_KEY)
$env:DEEPSEEK_API_KEY = "<your-key>"
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

---

## 6. Key Design Decisions

| Decision | Reference |
|---|---|
| Rules-first MVP, LLM not in mainline | ADR-006 |
| LLM Analyst Layer does not enter diagnostic kernel | ADR-012 |
| Keep A0 (template) as Analyst mainline after T030 ablation | ADR-016 |
| Continue RG1-lite; RG2-full conditionally skipped | ADR-015 |

---

## 7. Limitations and Caveats

This section duplicates and reinforces content from FINAL_ACCEPTANCE_PACKET.md Section 5.

1. **Not production-ready.** Prototype evaluated on synthetic and semi-synthetic data only.
2. **No real advertising API integration.** No Google Ads, Meta Ads, or TikTok Ads API.
3. **No action execution.** Safe actions are recommendations only.
4. **LLM is a rendering layer, not a diagnostic engine.** Cannot change diagnosis, evidence_status, evidence, claims, actions, or workflow results.
5. **T047.5 proves transport/controlled-path only.** Does not prove LLM improves diagnosis quality or business outcomes.
6. **Track C tools are standalone prototypes.** Attribution delay checker, seasonal baseline, review UI, and public dataset fixtures are not wired into M0 and do not claim production-level accuracy.
7. **Attribution delay checker outputs risk hypotheses.** "Possible" is a hypothesis, not a confirmed diagnosis.
8. **Seasonal baseline does not replace existing baseline.** It is a standalone weekday-aligned comparison prototype.
9. **Review UI is read-only preview.** No actions, no server, no API connections.
10. **Public dataset fixtures are synthetic.** Not real data downloads, not benchmarks.
11. **Golden cases are not statistical evaluation.** They verify regression, not real-world accuracy.
12. **RG2-full not triggered.** Project remains on RG1-lite governance.

---

## 8. What Not to Claim

- Production readiness
- Real advertising account integration
- Real budget optimization or action execution
- Confirmed tracking failure or confirmed business root cause
- Statistical significance or real-world diagnostic accuracy
- Real ROAS or CPA improvement
- That three golden cases constitute statistical evaluation
- That LLM has been proven to improve diagnosis quality or business outcomes
- That Track C prototype tools are production systems
- That attribution delay checker confirms real attribution delay
- That seasonal baseline replaces the existing workflow baseline
- That public dataset fixtures are real data or benchmarks

---

## 9. Pre-T056 HEAD

```
0a2d712 gitignore: add .env and .codex/ to prevent secret leakage
```

The final T056 commit hash is recorded in the Review Packet.