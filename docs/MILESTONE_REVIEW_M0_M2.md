# Milestone Review: M0, M1, M1.2, M1.5, M1.7, M2

## Current Status

As of June 2026, the project has completed T001-T036 on the current ROADMAP mainline:

- M0 Rules-only Core MVP
- M1 Controlled LLM Report Writer
- M1.2 RG1-lite Rule Governance Foundation
- M1.5 Diagnosis Q&A + Investigation Planner (A0 template baseline, A1 LLM-assisted as controlled experiment)
- M1.7 NL Intent Parser
- M2 Semi-synthetic Data + Classifier + Three-way Ablation + Ambiguity Explainer

The repository is at a deliberate feature-development pause after Track A audit (T037). This document is the comprehensive milestone review for owner, interviewer, and reviewer audiences.

---

## 1. Project Positioning

AdOps Diagnosis Agent is a **rules-first, evidence-grounded** advertising anomaly diagnosis system.

It uses three data tiers (pure synthetic, semi-synthetic on real public data, and future real read-only) to construct controllable test scenarios, then runs deterministic tools through fixed runbooks to produce structured evidence, claims, and safe actions. A report verifier enforces that no forbidden language, no ungrounded references, and no dangerous actions appear in the output.

The project does **not** optimize real ad campaigns, does not execute real budget changes, and does not claim to improve real advertising performance.

---

## 2. M0 — Rules-only Core MVP (T001-T020)

### What was built

A complete, testable, rules-only diagnostic loop:

1. **Data layer** (T003-T006): Synthetic environment with latent variables, blind baseline calculation, scenario generation
2. **Tools layer** (T007-T012): metric_calculator, anomaly_detector, metric_driver_analyzer, data_quality_checker, segment_analyzer, reliability_scorer
3. **Evidence/Claim/Action layer** (T013-T015): EvidenceStore with hidden-metadata rejection, Claim Templates from YAML, Safe Action Allowlist with forbidden-action enforcement
4. **Runbook/Workflow/Evaluation layer** (T016-T020): CPA Spike Runbook, Tracking Health + Fallback Runbooks, Report Template + Verifier, M0 Workflow Runner with EvidenceGate, M0 Evaluation Harness with 3 golden cases and leakage/safety/grounding checks

### Core design principles

- **Rules-first**: Every diagnostic conclusion comes from deterministic rules. No LLM is in the diagnostic loop.
- **Evidence-grounded**: Every claim references evidence_id. Every action references evidence_id. The report verifier rejects ungrounded references.
- **Safe action only**: The action allowlist contains 5 low-risk investigation/safety actions. 7 forbidden actions (pause, budget increase/decrease, bid changes, audience exclusion, turn off ads) are hard-blocked.
- **Blind baseline**: Current window vs trailing baseline, never using injection window or ground truth.
- **No leakage**: Runtime cannot access true_conversions, scenario_id, injection_window, primary_hidden_driver, or acceptable_outputs. The evaluation harness uses separate golden cases with runtime-only inputs.

### Evaluation

- 3 golden cases (CPA spike clean, tracking hard failure, low sample fallback)
- Evaluation checks: tracking-first routing, action safety, claim grounding, leakage firewall
- All 638 tests pass

---

## 3. M1 — Controlled LLM Report Writer (T021)

### What was built

A constrained LLM report writer that:

- Takes claims, evidence, safe actions, and runbook trace as input
- Produces a 9-field report conforming to a strict schema
- Uses bounded retry (0-2 retries) with deterministic template fallback
- Source consistency checking: claim statements, action IDs, and evidence references must match the deterministic report
- The report verifier rejects any new facts, causal language, or dangerous actions
- A provider-neutral `LLMClient` callable contract allows optional DeepSeek or other provider injection, but the default demo uses a FakeClient — no real LLM, no API key, no network call

### Key design

- LLM is responsible for **report phrasing only**, not diagnosis, not evidence_status, not action selection, not metric calculation
- If schema validation or verifier fails, the system falls back to the deterministic template report
- The optional DeepSeek adapter (T023.8) is a separate provider boundary; it is not wired into the diagnostic workflow

---

## 4. M1.2 — RG1-lite Rule Governance (T022-T023)

### What was built

- **Rule Catalog Lite** (T022): Two YAML rule catalogs (evidence_status_rules.yaml, action_relevance_rules.yaml), each rule with rule_id / owner / version / priority / required_tests. A strict loader rejects duplicates, missing fields, and non-allowlisted action IDs.
- **Policy Engine Lite** (T022): Central decision entry point for evidence_status, allowed_actions, and blocked_actions. Outputs matched_rule_ids and policy_trace.
- **Governance Trigger Check** (T023): Checks whether the project needs to move to RG2-full. Current snapshot: 4 active rules, 1 weekly change, 0 safety failures, owner not choosing showcase. Result: **continue RG1-lite**.

### Conditionally skipped

- T024 Rule Registry + Rule Linter: **Conditionally skipped**. The RG2-full trigger conditions (active rules > 20, weekly changes >= 3, safety failures, owner showcase choice) are not met. This is recorded in DECISIONS ADR-015. This is not an omission.
- T025 Rule Diff Report: Same conditional skip as T024.

---

## 5. M1.5 — Analyst Layer: Q&A + Planner (T026-T030)

### What was built

- **Analyst Schemas + Verifier** (T026): TypedDict contracts for Q&A and Planner input/output. AnalysistVerifier checks evidence_id references, action_id references, forbidden causal language, forbidden actions, and hidden/eval metadata.
- **A0 Template Q&A** (T027): Deterministic question answering using existing evidence, claims, and safe actions. Returns answerable, partially_answerable, or unanswerable responses. No LLM.
- **A0 Template Investigation Planner** (T028): Deterministic plan generation using fixed plan skeletons for tracking, fallback/low-sample, and CPA spike cases. Each step binds to existing evidence_id and safe action_id. No LLM.
- **A1 LLM-assisted Q&A + Planner** (T029): Provider-neutral wrappers that allow an LLM to modify answer wording or plan step text, but enforce strict boundaries via AnalystVerifier. Bounded retry with A0 fallback.
- **Analyst Template-vs-LLM Eval** (T030): Deterministic mock evaluation comparing A0 and A1. Results: A0 9/9, A1 final 9/9, A1 fallback 5/9, A1 mock accepted coverage 4/9. Safety and grounding: 0 regressions in both.

### Ablation conclusion

**In the current deterministic/mock/offline evaluation, A1 does not have sufficient reason to replace A0. The T030 recommendation is keep_A0. The current Analyst mainline continues using A0 template.**

This conclusion does not mean that a real LLM provider under genuine human evaluation would never have value. It means: with deterministic mock outputs and bounded safety checks, A1's accepted coverage was limited, its main safety came from verifiers and fallback rather than genuine LLM understanding, and no clear quality/coverage/usefulness gain was demonstrated. This is recorded in DECISIONS ADR-016.

**A1 remains available as a controlled experiment component** and can be re-evaluated with a real provider and human usefulness review later.

---

## 6. M1.7 — NL Intent Parser (T031)

### What was built

A deterministic natural language parser that:

- Supports 5 diagnosis intents: CPA spike, CVR drop, CTR drop, ROAS drop, tracking issue
- Extracts metric, segment_filter, time_window, candidate_runbook, confidence, and needs_clarification
- Rejects budget/bid changes, campaign pause, creative generation, and other non-diagnosis requests
- Outputs strictly no root_cause, no evidence_status, no action_ids
- 46 focused tests covering Chinese and English expressions, ambiguity, and unsupported requests

The parser does not use LLM, DeepSeek, or any network call.

---

## 7. M2 — Semi-synthetic + Classifier + Ablation + Ambiguity Explainer (T032-T036)

### T032 — Public Dataset ETL

- Loads local CSV samples via configurable field mapping
- Aggregates campaign x day to daily_ad_metrics
- Validates against strict runtime schema (no true_conversions, no hidden metadata)
- Does not auto-download large datasets

### T033 — Semi-synthetic Injection

- Injects controlled anomalies (CVR drop, tracking hard/partial failure, traffic mix shift) onto real-distribution base data
- Separates runtime_rows from hidden_ground_truth
- Runtime rows contain no injection_window, scenario_id, true_conversions, or other eval metadata
- Supports deterministic seeded rounding

### T034 — Small Classifier Baseline

- Deterministic classifier using evidence features (data quality, low sample, metric driver, alert severity, reliability, change magnitude)
- Predicts evidence_status and confidence bucket
- Train/test split by case_family with no family leakage
- Runtime prediction rejects hidden/eval metadata
- Not integrated into the workflow; exists only as an ablation comparator

### T035 — Three-way Ablation Runner

- Runs the same runtime-visible case inputs through M0 rules-only, M0.5 classifier, and M1 LLM-style (offline mock) variants
- Compares driver match, status agreement, calibration, and tail-risk
- M1 LLM-style variant uses an injectable/mockable slot; the default is a conservative offline fake that does not call any real LLM, DeepSeek, or API
- Reports negative/neutral/positive results honestly

**LLM does not participate in runtime/mainline evidence_status / confidence / action decisions. The M1 LLM-style variant in T035 is used only for offline/mock ablation comparison and is not wired into the mainline workflow.**

### T036 — Ambiguity Explainer

- Generates multi-hypothesis explanations under conflicting, multi-factor, or weak-signal evidence
- Four conflict patterns: tracking_vs_segment, driver_vs_data_quality, multi_driver, weak_signal
- Each hypothesis has possible_cause, supporting_evidence_ids, counter_evidence_ids, confidence, and next_check
- No confirmed root cause; high-risk conflicts recommend needs_human_review; weak signals output insufficient_data
- All next_check values come from the safe action allowlist
- Verification uses shared analyst_verifier constants (forbidden language, forbidden actions, hidden metadata)
- Deterministic; no LLM

### M2 ablation results

The three-way ablation (M0 / M0.5 / M1 mock) is designed to answer the core question:

> Does the LLM control layer provide measurable marginal value over rules-only and a small classifier on structured advertising diagnosis tasks?

The current M1 variant is a deterministic offline mock, not a real LLM. The ablation framework is complete and ready for real provider comparison when desired. The key design principle is: **negative and neutral results are valid conclusions.**

---

## 8. Safety Boundaries

### Data leakage firewall

Runtime code never accesses: true_conversions, scenario_id, injection_window, primary_hidden_driver, secondary_hidden_driver, scenario_family, acceptable_outputs, data_tier, backbone_dataset, ground truth. Every module that processes case data has recursive hidden-metadata rejection tests.

### Action safety

Only 5 safe investigation actions are allowed: check_tracking_setup, check_conversion_mapping, extend_observation_window, do_not_execute_budget_change, escalate_to_human_review. The 7 dangerous actions (pause_campaign, increase_budget, decrease_budget, change_bid, change_bid_strategy, exclude_audience, turn_off_ads) are blocked at multiple levels.

### Causal language prohibition

The report verifier, claim templates, and analyst verifier all reject phrases like "confirmed root cause", "confirmed cause", "tracking confirmed broken", "device caused decline". The Ambiguity Explainer explicitly labels hypotheses as "possible_cause", never as confirmed.

### LLM boundary

LLM is allowed only for report phrasing (M1) and as a controlled experimental variant (A1 in M1.5, M1 mock in M2). It does not decide evidence_status, confidence, action selection, or metric calculation at any point in the runtime/mainline workflow.

---

## 9. What This Project Does NOT Claim

1. **Not production-ready.** This is a prototype with synthetic and semi-synthetic evaluation only.
2. **No real business improvement claims.** We do not claim that this system improves real ad performance, real ROAS, or real conversion rates.
3. **No real ad API connection.** No real Google Ads, Meta Ads, or TikTok Ads API is connected.
4. **No real action execution.** The system recommends safe actions; it never pauses campaigns, changes budgets, or modifies bids in real accounts.
5. **Synthetic/semi-synthetic evaluation is not a real-world benchmark.** Controlled scenarios can prove that rules/classifiers work correctly on designed inputs; they cannot prove that LLM is necessary or unnecessary on real distribution tails.
6. **Current project is not equivalent to all long-term SPEC completion.** Review UI, action_log, persistence, attribution delay, seasonal baseline, more public datasets, and other second/third stage items remain future work.
7. **A1 LLM-assisted Analyst is not in the mainline.** It is available as a controlled experiment. The A0 template remains the default.
8. **The DeepSeek adapter is an optional provider.** It is not wired into the diagnostic workflow and requires explicit API key configuration.

---

## 10. Key Architecture Decisions

| Decision | Reference | Rationale |
|----------|-----------|-----------|
| MVP rules-first, no LLM in diagnostic loop | ADR-006 | LLM must earn its place through ablation, not by assumption |
| LLM must earn its place | ADR-012 (merged ADR-011) | A1 must beat A0 to enter mainline; negative result is valid |
| Rule Governance defaults to RG1-lite | ADR-015 | RG2-full only when rules > 20, frequent changes, safety failures, or owner showcase |
| A1 not in Analyst mainline | ADR-016 | T030 mock pilot showed no sufficient gain; keep_A0 |
| One-task-one-commit + owner verification | ADR-003, ADR-005 | Prevents scope creep; ensures owner understanding |
| Evidence-grounded claims only | SPEC §19 | Claim templates fill values from evidence; LLM cannot invent values |
| Blind baseline, no injection window | SPEC §13.4 | Baseline must not use ground truth or injection boundaries |
| Three-way ablation | SPEC §22 | Compare rules / classifier / LLM fairly |

---

## 11. Test Coverage

| Category | Count | Notes |
|----------|-------|-------|
| M0 core (schema, env, baseline, tools, evidence, claim, action, runbook, report, workflow, eval) | ~300+ | All deterministic, no LLM |
| M1 LLM report writer | 11 | Schema, retry, fallback, verifier |
| M1.2 rule catalog + policy engine + governance trigger | 29+ | Loader, policy engine, trigger check |
| M1.5 analyst schemas + verifier + Q&A + planner + LLM wrappers + eval | 90+ | A0, A1 wrappers, verifier, ablation |
| M1.7 intent parser | 46 | Deterministic, no LLM |
| M2 ETL + injection + classifier + ablation + ambiguity | 100+ | Synthetic, semi-synthetic, classifier, ablation, ambiguity |
| **Total** | **638** | All passing, deterministic, no network calls |

Test command:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

---

## 12. Conditionally Skipped Items

| Item | Status | Reason |
|------|--------|--------|
| T024 Rule Registry + Rule Linter | Conditionally skipped | RG2-full trigger not met (4 active rules, 1 weekly change, 0 safety failures, no owner showcase). ADR-015. |
| T025 Rule Diff Report | Conditionally skipped | Same as T024. |

These are not omissions. If trigger conditions change (e.g., active rules exceed 20, or weekly changes >= 3, or safety failures occur, or owner chooses the showcase route), T024/T025 should be re-evaluated.

---

## 13. Future Work (Not in Current Scope)

For detailed categorization, see `docs/SPEC_GAP_AUDIT_POST_T036.md`.

**Track A — Closeout/Demo Polish (recommended next):**
- T038 Final Milestone Review (this document)
- T039 Resume/Interview Positioning
- T040 CLI Demo Entrypoint
- T041 Final Acceptance Packet

**Track B — MVP Polish:**
- T042 Integrate Ambiguity Explainer with shared AnalystVerifier
- T043 Expand Golden/Eval Cases for M2
- T044 Ablation Result Report
- T045 Optional DeepSeek Smoke Test

**Track C — Second-stage Planning:**
- T050 Second-stage Scope Planning
- T051 Lightweight Diagnosis Log
- T052 Minimal Review UI
- T053 Attribution Delay Checker Prototype
- T054 Seasonality-aware Baseline Prototype
- T055 More Realistic Public Dataset Samples

**Track D — Not recommended now:**
- Real ad API, real execution, Postgres, ClickHouse, LangGraph, RAG, creative refresh, case memory

---

## 14. Summary

This project demonstrates a **rules-first, evidence-grounded, ablation-tested** approach to advertising anomaly diagnosis. The core contribution is not "we used LLM to diagnose ads" but rather:

1. **Structured diagnosis**: Every conclusion traces back to evidence with explicit rules.
2. **Safety by design**: Forbidden actions are blocked at multiple levels; confirmed root cause language is prohibited.
3. **Honest ablation**: LLM variants are compared against rules-only and small-classifier baselines. When LLM does not demonstrate clear gain, that finding is reported honestly.
4. **Leakage firewall**: Runtime code never accesses ground truth, injection windows, or eval metadata.
5. **Progressive governance**: Rules are managed with tracked metadata and policy traces, but full Rule Governance (RG2) is conditionally triggered, not assumed.
6. **Owner-controllable**: Every design decision is recorded in DECISIONS.md with rationale. Every task has a session review explaining what, why, and how to verify it.

The project is ready for a stable demo/resume version. дальнейшие enhancements (review UI, persistence, more datasets, attribution delay, etc.) are documented and prioritized but not yet implemented.