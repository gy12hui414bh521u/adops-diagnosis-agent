# Resume / Interview Positioning — AdOps Diagnosis Agent

> This document is intended for job applications, portfolio presentations, and interview preparation.
> Every claim here must be honest. When in doubt, refer to the "What not to claim" section.

---

## 1. One-Line Positioning

A rules-first, evidence-grounded advertising anomaly diagnosis system that demonstrates how structured tools, safe actions, and ablation-tested LLM boundaries can produce reliable diagnostic conclusions — and honestly evaluates whether LLM adds value beyond rules and small classifiers.

---

## 2. Resume Bullet Drafts

### Bullet 1 — Rules-first Architecture

Designed and implemented a rules-first diagnostic pipeline where every metric calculation, evidence status, claim, and safe action is produced by deterministic tools and configurable rules — no LLM decides what is wrong or what to do.

### Bullet 2 — Evidence Grounding and Safe Actions

Built an evidence-grounded system where every claim must cite a traceable evidence_id, every action must come from a closed 5-item allowlist, and forbidden actions (pause campaign, budget changes, bid changes) are hard-blocked at multiple levels. The evaluation harness verifies that runtime code never accesses ground truth, injection windows, or acceptable outputs.

### Bullet 3 — Ablation Methodology

Designed a three-way ablation framework (rules-only / small classifier / LLM-style) with held-out confuser cases, calibration by confidence bucket, and tail-risk gating. The mock evaluation showed the template Analyst (A0) matches or outperforms the LLM-assisted variant (A1) on safety and grounding, leading to an honest keep_A0 recommendation. Negative and neutral results are treated as valid conclusions, not failures.

### Bullet 4 — Runtime/Evaluation Separation

Enforced strict separation between runtime-visible data and evaluation-only metadata. Synthetic and semi-synthetic cases carry hidden ground truth and injection windows that the diagnostic runtime never reads. Every module processing case data has recursive hidden-metadata rejection tests. This separation is what makes ablation evaluation meaningful.

### Bullet 5 — Data Strategy

Implemented a three-tier data strategy: pure synthetic (fully controllable, ground truth available), semi-synthetic (real public ad dataset as backbone with controlled anomaly injection, ground truth available for evaluation only), and future real read-only (no ground truth, for distribution validation only). The semi-synthetic tier uses minimal local CSV fixtures including Criteo-style and Avazu-style column shapes — no large dataset downloads, no real advertiser data.

### Bullet 6 — Progressive Governance

Implemented Rule Governance Lite (RG1-lite): a small set of YAML-based rules with rule_id, priority, and policy_trace. The RG2-full trigger check (rule count > 20, frequent changes, safety failures, owner showcase) was not met, so Rule Registry and Rule Diff were conditionally skipped. This is documented as a deliberate decision, not an omission.

### Bullet 7 — Track C Second-stage Prototypes

Built standalone prototype tools extending the diagnostic and demo foundation: a lightweight JSONL diagnosis log (T051) with allowlisted fields and hidden-metadata stripping; an attribution delay risk checker (T053) outputting only unlikely/possible/not_assessed risk levels; a seasonality-aware baseline (T054) selecting weekday-aligned rows without replacing the existing blind baseline; a static HTML review preview (T052) rendering allowlisted summary fields read-only in any browser; and public dataset ETL fixtures (T055) extending column-name mapping coverage. All standalone, not wired into the M0 workflow, and not claiming production-level accuracy.

### Bullet 8 — Controlled LLM Boundary with Real Provider Verification

Designed and verified a controlled LLM boundary where the DeepSeek adapter is only a rendering transport. T047.5 verified that one real provider call succeeds and the result enters T021's controlled path (schema validation, Report Verifier, bounded retry, deterministic fallback). The LLM did not change diagnosis, evidence_status, evidence, claims, actions, or workflow results. This proves transport/controlled-path correctness only, not that LLM improves diagnosis quality or business outcomes.

---

## 3. Interview Narrative (3-Minute Version)

**Problem:** When advertising metrics go wrong, operators need to know whether it is a data quality issue, a real performance shift, or just noise — and they need to know what is safe to do about it. Giving an LLM free rein to diagnose and act on real ad campaigns is dangerous.

**Approach:** I built a diagnosis system that starts from rules, not from LLM prompts. Deterministic tools calculate metrics, detect anomalies, identify which metric is driving the change, and check data quality. The evidence flows into an Evidence Store. Claims are generated from templates, not freely written. Actions are restricted to 5 safe investigation steps. A report verifier rejects any output that claims a confirmed root cause, references forbidden actions, or introduces facts not supported by evidence.

The key architectural principle is runtime/evaluation separation: the diagnostic runtime never sees ground truth, injection windows, or acceptable outputs. This is enforced by recursive metadata rejection in every module.

I also designed a three-way ablation framework to fairly compare rules, a small classifier, and LLM. The LLM-style variant is currently an offline mock, not a real provider. The template Analyst outperformed the LLM-assisted variant in the deterministic mock evaluation. That negative result is an honest finding: rules and small classifiers can be sufficient for structured diagnosis tasks.

**Result:** 839 tests, 55+ roadmap tasks (T001-T055 plus T047.5 and support tasks), covering M0 through M2 plus Track A closeout, Track B polish, and Track C second-stage prototypes. The project demonstrates that rules-first diagnosis, safe action enforcement, and honest ablation are not just theoretically sound — they are practically implementable and testable.

---

## 4. What Not to Claim

### Do NOT claim

1. **Production readiness.** This is a prototype evaluated on synthetic and semi-synthetic data only.
2. **Real advertising performance improvement.** We do not claim the system improves real ROAS, real CPA, or real conversion rates in any live advertising account.
3. **Real ad API connection.** No Google Ads, Meta Ads, or TikTok Ads API is connected.
4. **Real action execution.** The system recommends safe actions; it never pauses campaigns, changes budgets, or modifies bids in real accounts.
5. **LLM is proven worthless.** The ablation shows that in the current deterministic/mock evaluation, A1 does not outperform A0. This does not mean that a real LLM provider under genuine human evaluation would never have value. It means the current experiment did not demonstrate sufficient gain.
6. **All long-term SPEC items are complete.** Review UI, persistence, attribution delay, seasonal baseline, more realistic public datasets, and other second/third stage items are documented but not implemented as production systems.
7. **Synthetic/semi-synthetic evaluation equals real-world benchmark.** Controlled scenarios validate that the pipeline works correctly on designed inputs; they do not validate real-world diagnostic accuracy.
8. **The small classifier generalizes to real data.** The classifier baseline is deterministic and tested on synthetic/semi-synthetic cases. Its scores on these cases are not claims about real-world ad performance.
9. **Track C tools are production systems.** Attribution delay checker, seasonal baseline, review UI, and public dataset fixtures are standalone prototypes, not wired into the M0 workflow, and do not claim production-level accuracy.
10. **Real DeepSeek smoke proves LLM improves diagnosis.** T047.5 only proves that the transport/controlled-path works with a real provider. It does not prove that LLM improves diagnosis quality or business outcomes.

### CAN claim

1. A complete, testable, rules-first diagnostic pipeline with 839 deterministic tests.
2. Evidence grounding: every claim cites an evidence_id, every action comes from a closed allowlist.
3. Safe action enforcement: forbidden actions are blocked at multiple levels.
4. Honest ablation: three-way comparison with negative/neutral result reporting.
5. Runtime/evaluation separation: the diagnostic runtime never accesses ground truth.
6. Progressive rule governance: RG1-lite with tracked rules and policy_trace; RG2-full conditionally deferred.
7. LLM is not in the diagnostic mainline: it does not decide evidence_status, confidence, or actions at runtime.
8. Real DeepSeek controlled smoke verified: transport/controlled-path works with a real provider, LLM did not change diagnosis fields (T047.5).
9. Track C second-stage prototypes: diagnosis log, attribution delay checker, seasonal baseline, review UI, public dataset fixtures — all standalone, not replacing the M0 workflow.

---

## 5. Key Numbers

| Item | Value |
|------|-------|
| Tests | 839 passing, 6 skipped (6 are dual-opt-in real-provider smoke) |
| Roadmap tasks | T001-T055 plus T047.5 and support tasks |
| Milestone areas | M0, M1, M1.2, M1.5, M1.7, M2, Track A closeout, Track B polish, Track C prototypes |
| Golden cases | 3 (CPA spike, tracking hard failure, low sample fallback) |
| Safe actions | 5 (check_tracking_setup, check_conversion_mapping, extend_observation_window, do_not_execute_budget_change, escalate_to_human_review) |
| Forbidden actions | 7 (pause_campaign, increase_budget, decrease_budget, change_bid, change_bid_strategy, exclude_audience, turn_off_ads) |
| A0 vs A1 decision | keep_A0 (ADR-016): template Analyst remains mainline |
| RG2-full status | Conditionally skipped (ADR-015): 4 active rules, not triggered |
| Data tiers | Tier A (synthetic) + Tier B (semi-synthetic on public data backbone) |
| Track C tools | Diagnosis Log, Attribution Delay Checker, Seasonal Baseline, Review UI, Public Dataset Samples |
| Real DeepSeek smoke | T047.5: verified 9/9 passed, LLM did not change diagnosis |
| Review UI | Static HTML read-only preview, no server needed |

---

## 6. Technical Keywords (for Resume/LinkedIn)

Rules-first system design, evidence-grounded diagnosis, safe action allowlist, diagnostic pipeline, ablation experiment, negative result methodology, synthetic data generation, semi-synthetic injection, hidden ground truth separation, policy engine, rule governance, claim templates, report verification, deterministic fallback, three-way baseline comparison, attribution delay risk checker, seasonality-aware baseline, static HTML review preview, JSONL diagnosis log, public dataset ETL, controlled LLM boundary, streamlit-free CLI prototype, Python, pytest