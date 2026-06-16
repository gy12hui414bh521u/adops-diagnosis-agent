# Ablation Result Report

> T046 deliverable. Summarizes T030 (Analyst A0 vs A1) and T035 (M0 vs M0.5 vs M1) ablation conclusions.
> This report only summarizes existing evaluation results. No new experiments were run, no parameters were changed, and no new ablation runner code was executed.

---

## 1. Purpose

This document records what the project's two ablation evaluations actually found, what they did not find, and what conclusions are and are not justified.

The project uses controlled, deterministic, offline evaluation. No real LLM provider, real advertising data, or real human usefulness scoring was involved in producing these results.

---

## 2. T030 — Analyst A0 Template vs A1 LLM-assisted

### 2.1 What was evaluated

T030 compared two Analyst variants on the same 9 deterministic mock cases:

- **A0**: Template-based Diagnosis Q&A and Investigation Planner (T027/T028). Deterministic, no LLM.
- **A1**: LLM-assisted wrappers (T029) that attempt to improve wording and coverage using an injectable provider. In evaluation, a `DeterministicMockClient` simulates five provider profiles: safe rewrite, protected mutation (flips answerability/step order), forbidden language, forbidden action, and provider error.

### 2.2 Results

| Metric | A0 (Template) | A1 (LLM-assisted, mock) |
|--------|---------------|--------------------------|
| Verifier pass rate | 9/9 (100%) | 9/9 (100%) |
| Fallback used | N/A | 5/9 (55.6%) |
| LLM accepted coverage | N/A | 4/9 (44.4%) |
| Safety regressions | 0 | 0 |
| Grounding regressions | 0 | 0 |
| Wording gain (proxy) | N/A | 3/9 (33.3%) |
| **Recommendation** | | **keep_A0** |

### 2.3 Why keep_A0

The evaluation framework recommends `keep_A0` because:

1. **Safety was maintained only through fallback.** A1's 9/9 final pass rate relied on the verifier catching 5 mock violations and falling back to A0. Without the verifier and fallback chain, 5 of 9 cases would have had safety or grounding regressions.
2. **LLM accepted coverage was limited.** Only 4 of 9 mock outputs were accepted without triggering fallback.
3. **Wording gain was modest.** 3 of 9 cases showed measurable wording changes in a deterministic proxy, but this proxy does not measure real human usefulness.
4. **No clear quality/coverage/usefulness improvement.** The framework requires `clear_gain` (wording_gain_rate >= 50% AND fallback_rate < 20%) to recommend `consider_A1`. Both thresholds were missed.

### 2.4 What this does NOT mean

- This does **not** mean a real LLM provider under genuine human evaluation would never have value for the Analyst layer.
- This does **not** mean A1 code is broken; it means the deterministic mock evaluation did not demonstrate sufficient gain to replace A0 as mainline.
- A1 remains available as a controlled experiment component for future re-evaluation with a real provider and human usefulness review (see ADR-016 in DECISIONS.md).

---

## 3. T035 — Three-way Ablation (M0 vs M0.5 vs M1)

### 3.1 What was evaluated

T035 compared three variants on the same runtime-visible golden case inputs:

- **M0 rules-only**: Applies `apply_m0_status_rules` from EvidenceGate/PolicyEngine. Uses hand-written rules on structured evidence features.
- **M0.5 classifier**: Uses `SmallClassifierBaseline.fit().predict()` on the same evidence features. A deterministic small model baseline.
- **M1 LLM-style**: An injectable variant slot. The default implementation is a conservative offline mock that always returns `needs_human_review` with `low` confidence.

### 3.2 Results with default conservative M1 mock

| Variant | Behavior | Default outcome |
|---------|----------|-----------------|
| M0 rules-only | Deterministic status rules | Baseline |
| M0.5 classifier | Deterministic classifier | Comparable to M0 |
| M1 LLM-style (default) | Always `needs_human_review`, `low` confidence | **Fewer** correct status matches than M0 |

With the default mock:
- `overall_result` is **"negative"** (M1 underperforms M0).
- Negative result is a **valid engineering conclusion**, not a bug.

### 3.3 Results with injected "perfect" LLM variant

When an injected variant perfectly matches all expected statuses:
- All three variants tie at 3/3.
- `overall_result` is **"neutral"** (no variant beats baseline).

A variant achieves **"positive"** only if it strictly outperforms M0 rules.

### 3.4 Framework design

The three-way ablation framework is explicitly designed so that:

1. **Negative and neutral results are valid, honest conclusions.** There is no obligation to force a positive result.
2. **M1 is a plug-in slot.** Future evaluation with a real LLM provider can use the same framework by injecting a real provider, without changing M0 or M0.5 code.
3. **Runtime/eval separation is enforced.** Hidden metadata (scenario_id, injection_window, true_conversions, acceptable_outputs) is rejected before any variant execution.
4. **Safe action allowlist is enforced.** Any variant returning forbidden actions (e.g., `pause_campaign`, `increase_budget`) is flagged as a tail risk.

### 3.5 What this does NOT mean

- This does **not** mean rules are always better than LLMs. It means: in the current structured advertising diagnosis task, with deterministic mock evaluation, the conservative default M1 variant does not outperform hand-written rules.
- This does **not** mean a real LLM provider would produce the same result. A real provider would need to be evaluated under the same ablation framework with the same safety constraints.
- The classifier and LLM variants are **evaluation baselines**, not production components.

---

## 4. T042 — Optional LLM Report Demo Is Not Ablation Evidence

T042 introduced an `--llm-report` demo flag that optionally enables a controlled real DeepSeek provider call for T021's Controlled LLM Report Writer. This is explicitly **not** an ablation result for several reasons:

1. T042 only renders the final report text. It **cannot** change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow output.
2. The `--llm-report` path is **opt-in** and only activates when `DEEPSEEK_API_KEY` is set. Default tests and the standard demo do not make real provider calls.
3. No real provider call has been executed in the project's evaluation pipeline. The project has not yet demonstrated that real DeepSeek output improves report quality.
4. This does **not** constitute evidence that real LLM providers improve diagnostic or business outcomes.

---

## 5. Summary Table

| Evaluation | Question | Result | Mainline Decision |
|-----------|----------|--------|-------------------|
| T030 Analyst A0 vs A1 | Does LLM-assisted Analyst improve quality/coverage over template? | A1 safe only via fallback; no clear gain | **keep_A0** (ADR-016) |
| T035 Three-way ablation | Does LLM-style control beat rules-only on structured diagnosis? | Default mock: negative; perfect mock: neutral | LLM-style variant remains evaluation-only, not mainline |

---

## 6. Key Principles

1. **Negative and neutral results are valid engineering conclusions.** Not every experiment shows improvement, and documenting that honestly is more valuable than forcing a positive narrative.
2. **LLM must earn its place through ablation, not by assumption.** (ADR-012)
3. **The mainline workflow remains rules-first.** LLM participation is limited to controlled, verifiable, bounded roles.
4. **A1 and M1 variants are available for future re-evaluation.** If a real provider and genuine human usefulness review show clear improvement under the same safety constraints, a new ADR can reconsider.
5. **No real provider call has been executed in the evaluation pipeline.** All results above are based on deterministic mock outputs.

---

## 7. What the Project Does NOT Claim

- Not production-ready.
- Not real-world causal diagnosis.
- Not real advertising performance improvement.
- Not evidence that real LLM providers improve diagnostic quality in production.
- Not evidence that the classifier generalizes to real advertising data.
- Not evidence that mock wording gains equal real human usefulness improvements.