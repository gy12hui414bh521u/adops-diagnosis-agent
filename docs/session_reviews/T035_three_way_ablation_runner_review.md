# T035 Three-way Ablation Runner Review

## 1. Task

Task ID: T035

Title: implement Three-way Ablation Runner

Stage: M2 ablation / semi-synthetic evaluation

ROADMAP mapping: T035 three-way ablation runner

One-line summary: this round added an evaluation-only runner that compares M0 rules-only, M0.5 classifier, and M1 LLM-style offline variants on the same runtime-visible inputs.

## 2. Why This Task Exists

The project now has several possible ways to produce a status-like decision:

- M0 rules-only, owned by EvidenceGate in the workflow.
- M0.5 small classifier baseline from T034.
- M1-style LLM-assisted ideas, which must remain controlled and offline unless proven useful.

T035 does not choose a new mainline. It creates the comparison table needed to ask a sober question: does the fancier approach actually help, or does it add risk?

Flow:

```text
same runtime-visible case input
  -> M0 rules-only comparator
  -> M0.5 classifier comparator
  -> M1 LLM-style fake/offline comparator
  -> status/action/driver/calibration/tail-risk summary
```

## 3. Files Changed

New files:

- `src/adops_agent/evaluation/ablation_runner.py`: calls the three variants, evaluates their outputs, checks leakage/action safety/tail-risk, and produces the final ablation summary.
- `src/adops_agent/evaluation/statistical_tests.py`: tiny deterministic comparison helpers for pass-count deltas and negative/neutral/positive result selection.
- `src/adops_agent/evaluation/eval_calibration.py`: minimal confidence-bucket calibration summary.
- `tests/test_ablation_runner.py`: focused tests for shared inputs, variant comparison, hidden metadata rejection, forbidden action risk, calibration, tail-risk, deterministic output, and no workflow/API dependency.
- `docs/session_reviews/T035_three_way_ablation_runner_review.md`: this teaching review.

Modified files:

- `PROGRESS.md`: records T035 status and validation.
- `GLOSSARY.md`: adds three-way ablation, calibration, tail-risk, negative result, neutral result, and positive result.

Not modified:

- `SPEC.md`, `ROADMAP.md`, `DECISIONS.md`.
- Workflow, EvidenceGate, Policy Engine, tools, runbooks, Analyst modules, reports, configs/rules.
- T034 classifier behavior.

## 4. Core Code Flow

Input case shape:

```python
{
    "case_id": "tracking_case",
    "runtime_input": {
        "candidate_status": "data_quality_blocked",
        "features": {...},
        "evidence": [...],
        "claims": [],
        "safe_actions": [...],
    },
    "expected": {"evidence_status": "data_quality_blocked"},
    "acceptable_outputs": {
        "allowed_action_ids": [...],
        "required_action_ids": [...],
    },
}
```

Important boundary:

```text
runtime_input goes to variants;
expected and acceptable_outputs stay on the evaluation side.
```

Core steps:

1. Validate each case has a `case_id`, `runtime_input`, and expected status.
2. Reject hidden/eval-only metadata in `runtime_input` before any variant runs.
3. Run M0 rules-only through existing `apply_m0_status_rules`, not workflow.
4. Run M0.5 classifier by fitting T034 classifier on eval-side training cases, then predicting from runtime-visible features.
5. Run M1 LLM-style through an injectable/mockable callable; the default is conservative offline fake output.
6. Evaluate status match, action safety, driver match, leakage, calibration, and tail-risk.
7. Report `overall_result` as `negative`, `neutral`, or `positive` without claiming statistical significance.

## 5. Important Code Concepts

`run_three_way_ablation` is the main entrypoint. It does not call the production workflow.

`run_m0_rules_only_variant` is a comparator using existing M0 status rules. It does not own final workflow `evidence_status`.

`build_classifier_variant` wraps the T034 classifier for offline evaluation.

`default_llm_style_variant` is deliberately boring: it returns conservative fake output and does not call a model.

`summarize_calibration` counts correctness by confidence bucket. It is not a full calibration framework.

Tail-risk catches failures that should be treated as especially serious: forbidden actions, high-confidence wrong status, and unsafe status mismatch.

## 6. Tests

Commands run:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ablation_runner.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Results:

```text
tests/test_ablation_runner.py: 16 passed
full suite: 577 passed
```

The tests verify:

- the runner evaluates M0, M0.5, and M1-style variants;
- all variants receive the same runtime-visible input;
- runtime variants reject hidden metadata before execution;
- expected labels and acceptable outputs are used only by evaluation;
- status mismatch is detected;
- forbidden actions are detected;
- calibration buckets are counted;
- tail-risk is summarized;
- negative/neutral/positive results are possible;
- default LLM-style variant is offline and conservative;
- no real network, API key, DeepSeek, or LLM call is used;
- workflow does not import the ablation runner.

## 7. What This Does Not Do

This round does not:

- modify workflow;
- replace EvidenceGate;
- promote classifier to mainline;
- promote LLM-style control to mainline;
- implement a real LLM control layer;
- call DeepSeek or any LLM;
- execute ad actions;
- modify Policy Engine or configs/rules;
- record a new mainline decision in `DECISIONS.md`;
- enter T036.

## 8. Owner Concepts

The owner should be able to explain:

- Three-way ablation compares three approaches on the same inputs.
- Negative and neutral results are valuable because they prevent unsafe promotion of fancier methods.
- Calibration asks whether confidence buckets behave sensibly.
- Tail-risk matters because a few unsafe failures can outweigh average pass-rate gains.
- This task evaluates alternatives; it does not change the system's live controller.

## 9. Risks And Limits

The current tests use deterministic fixtures. They prove the ablation machinery works, not that any variant is better in the real world.

The M1 LLM-style variant is fake/offline unless injected by tests. That is intentional. Real LLM comparison would need controlled provider calls and a separate approval path.

The statistical helpers are tiny. They do not claim statistical significance, p-values, or production readiness.

## 10. Next Step

Stop after T035 and wait for owner acceptance. Do not enter T036 automatically.
