# T034 Small Classifier Baseline Review

## 1. Task

Task ID: T034

Title: implement M0.5 Small Classifier Baseline

Stage: M2 ablation / semi-synthetic evaluation foundation

ROADMAP mapping: T034 small classifier baseline

One-line summary: this round added an independent deterministic classifier baseline that can learn from runtime-visible evidence features and eval-side labels, so later ablation can compare rules-only control against a small learned baseline.

## 2. Why This Task Exists

The project already has a rules-first M0 workflow and an EvidenceGate that owns the final `evidence_status`. To evaluate whether a learned controller might help later, we need a small baseline that can be trained and tested without touching the live workflow.

Without T034, a later ablation would only compare against hand-written rules or LLM-assisted outputs. This task creates a simple middle point: not LLM, not production controller, just a deterministic learned baseline.

Data flow:

```text
existing runtime-visible evidence
  -> feature extraction
  -> small classifier baseline
  -> predicted evidence_status + confidence_bucket + trace
  -> later ablation summary
```

## 3. Files Changed

New files:

- `src/adops_agent/control/classifier_control.py`: defines feature extraction, hidden metadata rejection, deterministic fit/predict behavior, and train/test split.
- `src/adops_agent/evaluation/eval_classifier.py`: evaluates classifier cases and returns deterministic summary metrics.
- `tests/test_classifier_control.py`: covers feature extraction, training, prediction, split leakage, hidden metadata rejection, non-integration with workflow, and no dependency/LLM usage.
- `docs/session_reviews/T034_small_classifier_baseline_review.md`: this teaching review.

Modified files:

- `PROGRESS.md`: records T034 status, validation, changed files, and non-goals.
- `GLOSSARY.md`: adds terms for small classifier baseline, evidence features, confidence bucket, and train-test split.

Not modified:

- `SPEC.md`, `ROADMAP.md`, and `DECISIONS.md`.
- Workflow, EvidenceGate, tools, runbooks, Analyst modules, Policy Engine, reports, and configs/rules.

The task modifies more than five files because owner explicitly approved the implementation file, eval helper, tests, progress update, session review, and optional glossary update.

## 4. Core Code Flow

Input:

```python
[
    {"evidence_id": "alert_1", "source_tool": "anomaly_detector", "change_pct": 0.8},
    {"evidence_id": "dq_1", "source_tool": "data_quality_checker", "data_quality_status": "normal"},
]
```

Feature output:

```python
{
    "data_quality_suspicious": False,
    "low_sample": False,
    "driver_type": "unknown",
    "alert_severity": "none",
    "reliability": "unknown",
    "change_magnitude_bucket": "high",
}
```

Classifier output:

```python
{
    "evidence_status": "sufficient",
    "predicted_label": "sufficient",
    "confidence_bucket": "high",
    "features_used": [...],
    "model_version": "m0_5_small_classifier_v1",
    "classifier_trace": [...],
}
```

Important implementation points:

1. `reject_hidden_metadata` recursively rejects hidden/eval-only fields before feature extraction or prediction.
2. `extract_evidence_features` turns existing runtime-visible evidence into a small fixed feature set.
3. `SmallClassifierBaseline.fit` learns deterministic feature-signature label counts from eval-side training labels.
4. `SmallClassifierBaseline.predict` receives only feature dicts, never labels, ground truth, scenario_id, or injection metadata.
5. `split_train_test_cases` splits by `case_family` so a family cannot appear in both train and test.

## 5. What This Does Not Do

This round does not:

- connect the classifier to workflow;
- replace EvidenceGate;
- replace the rules-only M0 mainline;
- implement T035 three-way ablation runner;
- call DeepSeek or any LLM;
- add scikit-learn, pandas, or any new dependency;
- generate evidence, claims, or actions;
- modify safe actions or final workflow `evidence_status`;
- read hidden ground truth in runtime prediction.

## 6. Tests

Commands run:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_classifier_control.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Results:

```text
tests/test_classifier_control.py: 18 passed
full suite: 561 passed
```

What the tests prove:

- runtime-visible evidence can be converted into classifier features;
- the classifier can fit/train and predict an `evidence_status`;
- predictions include a `confidence_bucket`;
- deterministic inputs produce deterministic outputs;
- data-quality suspicious cases map to a blocked label;
- low-sample cases map to insufficient data;
- train/test split does not leak `case_family`;
- runtime prediction rejects hidden metadata such as `scenario_id` and `injection_window`;
- eval helper returns summary fields;
- workflow does not import or depend on the classifier;
- no LLM or new dependency is used.

## 7. Owner Concepts

The owner should be able to explain:

- A small classifier baseline is a comparison tool, not the production controller.
- Evidence features are safe visible clues extracted from existing evidence.
- Confidence bucket is local classifier metadata, not diagnosis reliability.
- Train/test split prevents the classifier from being tested on the same family it trained on.

Small exercise:

```python
features = {
    "data_quality_suspicious": True,
    "low_sample": False,
    "driver_type": "unknown",
    "alert_severity": "low",
    "reliability": "low",
    "change_magnitude_bucket": "low",
}
```

The owner should be able to say this should conservatively predict a data-quality blocked style label, because the visible signal says tracking/data quality is suspicious.

## 8. Risks And Limits

This classifier is intentionally simple. It is a deterministic baseline, not proof that a learned controller is better than rules. With tiny fixtures, accuracy is only a wiring/regression signal. Real usefulness must be evaluated later in T035-style ablation.

The classifier also uses coarse features only. That is intentional: T034 is about safe comparison plumbing, not building a production ML model.

## 9. Next Step

Stop after T034 and wait for owner acceptance. Do not enter T035 automatically.
