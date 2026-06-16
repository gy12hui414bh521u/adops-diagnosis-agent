# Second-Stage Scope Plan

> T050 deliverable. Evaluates second-stage candidate directions from SPEC and ROADMAP.
> This is a planning document only. No code changes are made as part of T050.

---

## 0. Planning Principles

1. Track A closeout (T037-T043) and Track B polish (T044-T047) are complete.
2. The project remains rules-first, evidence-grounded, with LLM only in controlled/bounded roles (T021 report rendering, T029 A1 wrappers not in mainline per ADR-016).
3. Second-stage work must continue to respect: no real ad API, no real action execution, no claiming production readiness or real business improvement.
4. Each candidate is evaluated for: value for resume/demo, implementation risk, complexity, and dependencies on prior work.
5. The recommended priority order balances "most visible improvement for least complexity" against "framework work that unblocks later features."

---

## 1. Candidate Evaluation Summary

| # | Direction | Decision | Priority |
|---|-----------|----------|----------|
| T051 | Lightweight Diagnosis Log | **Do now** | P1 |
| T052 | Minimal Review UI | **Do later** | P3 |
| T053 | Attribution Delay Checker | **Do now** | P2 |
| T054 | Seasonality-aware Baseline | **Do now** | P2 |
| T055 | More Public Dataset Samples | **Do later** | P4 |
| — | action_log / action_review | **Defer** | Not in current scope |
| — | Postgres persistence | **Do not do now** | Track D |
| — | LangGraph / RAG / vector DB | **Do not do now** | Track D |
| — | Statistical significance testing | **Do later** | P5 |
| — | More runbooks (ROAS, budget, etc.) | **Do later** | P5 |

---

## 2. Detailed Evaluation per Candidate

### 2.1 T051 — Lightweight Diagnosis Log

**What it does:** Record each workflow/eval/demo diagnosis output as a structured JSONL entry. Support reading back historical records.

**Current gap it fills:** Currently, every `run_m0_workflow` and `evaluate_golden_cases` call produces output that disappears after the Python process exits. There is no way to compare two runs, review past diagnoses offline, or build a case history for future review UI or case memory.

**Resume/demo value:** High. A reviewer or interviewer can see that the system produces auditable, replayable diagnosis logs. It demonstrates that the workflow is not a black box — its outputs are persisted and inspectable.

**Risk:** Low. JSONL is append-only, has no external dependencies, and does not change any existing workflow behavior. The log is write-only from the workflow perspective; reading is optional.

**Estimated complexity:** Small (1 task). One new module (`storage/diagnosis_log.py`), one test file, no new dependencies.

**Dependencies:** None beyond current workflow output structure.

**Recommended priority:** P1 — Do now. This is the smallest, lowest-risk, highest-visibility improvement. It also unblocks T052 (review UI needs something to display).

**Decision: Do now.**

---

### 2.2 T052 — Minimal Review UI

**What it does:** A read-only UI that displays demo/eval results, evidence, claims, safe actions, and ablation summary. Does not execute actions or change diagnosis results.

**Current gap it fills:** Currently, the only way to see results is terminal output or Python one-liners. A minimal UI would make the project dramatically more demonstrable.

**Resume/demo value:** Very high. This is the single most visible improvement for interviews and presentations.

**Risk:** Medium. UI frameworks introduce dependency and styling complexity. Streamlit is the lightest option but still adds a new dependency. Must be strictly read-only — no action execution, no real API.

**Estimated complexity:** Medium (1 task, but larger than T051). New `ui/` directory, Streamlit or similar minimal framework, read-only rendering from diagnosis log or golden cases.

**Dependencies:** Ideally depends on T051 (diagnosis log) for historical data to display. Can be done without T051 by reading current workflow output, but the result is less compelling.

**Recommended priority:** P3 — Do later. High value but requires T051 as a data source for maximum impact. Also the most complex single task in Track C.

**Decision: Do later (after T051).**

---

### 2.3 T053 — Attribution Delay Checker Prototype

**What it does:** Implement a minimum deterministic attribution delay checker that outputs `attribution_delay_risk` evidence for scenarios where conversions appear delayed rather than truly dropped.

**Current gap it fills:** The current data quality checker can detect tracking hard failure (conversions = 0) and partial failure, but cannot distinguish "conversions will arrive later" from "conversions are truly lost." This is the most common real-world confuser for advertising diagnostics and is explicitly mentioned in SPEC as a second-stage tool.

**Resume/demo value:** High. Demonstrates understanding of a real advertising data phenomenon (attribution delay / conversion lag) that most toy projects ignore. Shows the system can handle nuance beyond "conversions dropped to zero."

**Risk:** Low. This is a new tool in isolation; it does not change existing workflow unless explicitly wired in a future task. Output is a new evidence type that downstream tools can consume or ignore.

**Estimated complexity:** Small-medium (1 task). New tool module, test file, glossary update. Does not require real data.

**Dependencies:** None. Can be built as a standalone tool and optionally wired into the data quality checker or data quality runbook in a future task.

**Recommended priority:** P2 — Do now (after T051). Low risk, high demo value, directly addresses a SPEC second-stage feature.

**Decision: Do now (after T051).**

---

### 2.4 T054 — Seasonality-aware Baseline Prototype

**What it does:** Explore weekday-aware / day-of-week-aligned baseline as an alternative or supplement to the current blind trailing baseline.

**Current gap it fills:** The current baseline is a simple trailing N-day average blind to weekday effects. Real advertising data often has day-of-week patterns (e.g., weekend CTR/CVR patterns). A seasonality-aware baseline could produce more accurate comparisons and reduce false-positive anomaly detections.

**Resume/demo value:** Medium-high. Shows sophistication in baseline methodology without claiming production accuracy.

**Risk:** Low. This is a prototype that does not replace the existing baseline unless a future task explicitly wires it in. Must remain blind (cannot use injection window or ground truth).

**Estimated complexity:** Small-medium (1 task). New data module, test file, glossary update.

**Dependencies:** None. Can be built alongside the existing baseline and compared in ablation.

**Recommended priority:** P2 — Do now (after T053). Completes the "deeper diagnostic intelligence" arc alongside T053.

**Decision: Do now (after T053).**

---

### 2.5 T055 — More Realistic Public Dataset Samples

**What it does:** Expand local small-sample fixtures and ETL mapping to make the semi-synthetic data foundation more convincing. Only uses small local CSVs; does not download or commit large datasets.

**Current gap it fills:** Currently, T032 uses a small iPinYou sample. More samples would make the semi-synthetic evaluation more persuasive and would support attribution delay testing (T053) if Criteo conversion-timestamp data is available.

**Resume/demo value:** Medium. Shows the system can handle realistic public data structures. Not as visible as UI or attribution delay.

**Risk:** Medium. Adding fixture data requires care to avoid committing large files. Must not misrepresent anonymized campaign fields as real business entities.

**Estimated complexity:** Medium (1 task). Config updates, new fixture files, ETL mapping additions.

**Dependencies:** Ideally after T053 (attribution delay) to include conversion-timestamp fixtures, but can be done independently.

**Recommended priority:** P4 — Do later. Useful but less urgent than T051-T054.

**Decision: Do later (after T054).**

---

### 2.6 action_log / action_review

**What it does:** Log actions taken (or recommended) and support human review of action outcomes with before/after metrics.

**Current gap it fills:** The current safe action catalog produces recommendations, but there is no mechanism to track whether actions were actually taken, whether they had any effect, or whether humans approved them. This is essential for closing the feedback loop.

**Resume/demo value:** Medium. Action review is more valuable in a production context than in a demo. For a resume project, demonstrating that the system has a safe action catalog with explicit "do not execute" boundaries is more useful than building the review log.

**Risk:** Medium. Requires persistence (JSONL or SQLite), and the concept of "before/after metrics" implies either simulation or real data. SPEC defines this as second-stage and specifies a Postgres `action_reviews` table. Using JSONL/SQLite for MVP is acceptable but defers the full schema.

**Estimated complexity:** Medium-large. New modules for action logging, review schema, and persistence.

**Dependencies:** T051 (diagnosis log) for shared storage infrastructure. Also ideally depends on a review UI (T052) for displaying review status.

**Recommended priority:** Defer to post-Track-C. The safe action catalog and explicit "do not execute" boundary are already demonstrated in M0. Adding action_review infrastructure without a real feedback loop is speculative.

**Decision: Defer. Not in current Track C scope. Build after T051 and T052 are stable, and only if the project moves toward a productization prototype.**

---

### 2.7 Postgres Persistence

**What it does:** Migrate from JSONL/CSV artifacts to Postgres for structured storage of alerts, diagnosis reports, action plans, action reviews, and ablation runs.

**Current gap it fills:** No structured query capability. Currently, finding past diagnoses or ablation results requires scanning JSONL files or re-running the workflow.

**Resume/demo value:** Low for a resume project. JSONL is sufficient for demonstration. Postgres adds production-like infrastructure but does not make the demo more convincing.

**Risk:** High. Postgres introduces a runtime dependency, migration scripts, schema versioning, and operational complexity that is disproportionate for a portfolio project.

**Estimated complexity:** Large. Requires schema design, migration, ORM or raw SQL, connection management, and significant test infrastructure.

**Dependencies:** Requires all the data models to be stable (diagnosis log, action log, etc.).

**Recommended priority:** Track D — Do not do now. This is a productionization step, not a portfolio/demo improvement.

**Decision: Do not do now. Track D.**

---

### 2.8 LangGraph / RAG / Vector DB

**What it does:** LangGraph for workflow orchestration, RAG for case retrieval, vector DB for embedding-based similarity.

**Current gap it fills:** The project does not have multi-agent orchestration, long-term memory, or semantic similarity search. These are mentioned in SPEC as third-stage conditional items.

**Resume/demo value:** Negative for now. Adding LangGraph would conflict with the current rules-first, evidence-grounded architecture. RAG and vector DB would add heavy dependencies without clear benefit over deterministic case retrieval.

**Risk:** Very high. Fundamental architecture change that could undermine the project's clear separation between rules and LLM.

**Estimated complexity:** Large.

**Dependencies:** Would require M1 LLM validation (currently negative per ADR-016) and significant architecture redesign.

**Decision: Do not do now. Track D. SPEC explicitly marks these as conditional on M1 validation.**

---

### 2.9 Statistical Significance Testing

**What it does:** Add proper statistical tests (two-proportion z-test, Wilson score interval, bootstrap) for alert significance instead of simple percentage-change thresholds.

**Current gap it fills:** The current anomaly detector uses percentage-change thresholds, not statistical tests. This means it cannot quantify uncertainty or avoid false positives from small-sample fluctuations (already partially handled by reliability scorer, but not statistically).

**Resume/demo value:** Medium. Shows methodological sophistication, but statistical testing is harder to demo in a portfolio context than attribution delay or diagnosis log.

**Risk:** Low. Can be added as a new module without changing existing workflow.

**Estimated complexity:** Medium.

**Dependencies:** None.

**Recommended priority:** P5 — Do later. Valuable but less visible than T051-T054.

**Decision: Do later (after T055 or when owner prioritizes).**

---

### 2.10 More Runbooks (ROAS, Budget, Multi-Factor, etc.)

**What it does:** Add 8 new runbooks specified in SPEC second stage: ROAS Drop, Audience Issue, Budget Reallocation, Attribution Delay, Learning Phase, Experiment Design, Multi-Factor, and enhanced CVR Drop.

**Current gap it fills:** Currently only CPA Spike, Tracking Health, and Fallback runbooks exist. More runbooks would cover more real-world scenarios.

**Resume/demo value:** Medium. More runbooks show breadth, but each one follows the same pattern and may not add proportional demo value.

**Risk:** Low-medium. Each runbook follows the established pattern.

**Estimated complexity:** Large (multiple tasks, one per runbook).

**Dependencies:** Some runbooks depend on new tools (attribution_lag_checker, budget_impact_estimator, audience_insight_tool) that do not exist yet.

**Recommended priority:** P5 — Do later, after T053/T054 provide the new tool foundation.

**Decision: Do later. Build individual runbooks when their prerequisite tools exist.**

---

## 3. Recommended Execution Order

Based on the evaluations above, the recommended Track C execution order is:

```text
T051 (Diagnosis Log) → T053 (Attribution Delay) → T054 (Seasonality Baseline) → T052 (Review UI) → T055 (Public Dataset Samples)
```

Rationale:

1. **T051 first**: Smallest, lowest-risk, highest-visibility, and unblocks T052.
2. **T053 second**: Low-risk tool prototype with high demo value. Directly addresses a SPEC second-stage feature.
3. **T054 third**: Complements T053 by improving baseline methodology. Also low-risk standalone prototype.
4. **T052 fourth**: Review UI becomes much more compelling when it can display historical diagnosis logs (T051) and more nuanced evidence (T053/T054).
5. **T055 fifth**: Dataset expansion is useful but less urgent than the core improvements above.

---

## 4. Explicitly Not in Current Scope

The following are **deferred** or **do not do now** for Track C:

| Direction | Reason |
|-----------|--------|
| Postgres persistence | Production infrastructure, not portfolio/demo value; Track D |
| LangGraph orchestration | Conditional on M1 validation (currently negative per ADR-016); Track D |
| RAG / vector DB | Heavy dependency, no clear benefit over deterministic retrieval; Track D |
| ClickHouse / Grafana / Metabase | Production BI tools; Track D |
| Real Google/Meta/TikTok Ads API | Real API write operations; Track D |
| Real action execution | Safety boundary; Track D |
| Creative generation / creative brief | SPEC third-stage; Track D |
| Budget impact estimator with business-effect claims | Requires real data; Track D |
| Statistical significance testing | P5 priority; do later |
| action_log / action_review | Defer until T051/T052 are stable and project moves toward productization |
| More runbooks | Do later after prerequisite tools (T053/T054) exist |

---

## 5. Boundaries That Must Continue Through Track C

1. **No real advertising API** — no Google Ads, Meta Ads, or TikTok Ads API connection.
2. **No real action execution** — no pause_campaign, increase_budget, or real bid changes.
3. **No Postgres / ClickHouse / RAG / LangGraph** in Track C implementation tasks.
4. **No claiming production readiness** — this remains a portfolio/demo project.
5. **No claiming real business improvement** — semi-synthetic evaluation, not real-world validation.
6. **No LLM entering diagnostic kernel** — LLM remains in controlled/bounded roles (T021 report rendering, T029 A1 wrappers not in mainline per ADR-016).
7. **No modifying SPEC.md** — this plan references SPEC; it does not change SPEC.

---

## 6. ADR Considerations

No new ADR is recommended at this time. The decisions in this document follow existing ADRs:
- ADR-016 (keep_A0) governs LLM Analyst layer decisions.
- ADR-015 (RG2-full conditionally skipped) governs rule governance scope.
- SPEC §5.5.1 governs rule governance progression.

If T052 (Review UI) introduces a new framework dependency (e.g., Streamlit), a new ADR should be proposed at that time to record the framework choice and its rationale. This document does not pre-decide that choice.