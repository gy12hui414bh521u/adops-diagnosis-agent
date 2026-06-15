# Milestone Review: M0, M1, and M1.2

## Current Status

As of June 15, 2026, the project has completed:

- M0 Rules-only Core MVP
- M1 Controlled LLM Report Writer
- M1.2 RG1-lite Rule Governance Foundation

The repository is at a deliberate feature-development pause. T023 concluded that RG2-full is not currently justified:

```text
active_rules_count = 4
weekly_rule_changes = 1
safety_failures = false
owner_showcase_choice = false
should_enter_rg2 = false
```

T024 has not started.

## Completed Tasks

| Task | Result |
| --- | --- |
| T001 | Initialized the Python package and project structure. |
| T002 | Configured pytest and import smoke tests. |
| T002.5 | Migrated the AI development constitution to `AGENTS.md`. |
| T003 | Defined runtime and evaluation fields for daily ad metrics. |
| T004 | Generated reproducible clean synthetic daily metrics. |
| T005 | Added a CPA spike clean scenario with separated hidden ground truth. |
| T006 | Added blind baseline/current window selection from runtime dates only. |
| T007 | Calculated window-level CTR, CPC, CVR, CPA, and ROAS evidence. |
| T008 | Added deterministic CPA spike detection with low-sample protection. |
| T009 | Added metric-level CPA driver analysis without causal claims. |
| T010 | Added conservative reported-conversion data-quality checks. |
| T011 | Added device-level segment localization. |
| T012 | Added deterministic global evidence reliability scoring. |
| T013 | Added an in-memory defensive-copy Evidence Store. |
| T014 | Added template-controlled claims grounded in evidence IDs. |
| T015 | Added a safe action allowlist and recommendation-only selector. |
| T016 | Added the fixed CPA Spike Runbook. |
| T017 | Added Tracking Health and Fallback Runbooks. |
| T018 | Added deterministic Report Writer and mechanical Report Verifier. |
| T019 | Added the end-to-end M0 Workflow Runner and EvidenceGate final status. |
| T020 | Added three golden cases and the deterministic evaluation harness. |
| T021 | Added a mockable Controlled LLM Report Writer with validation and fallback. |
| T022 | Added Rule Catalog Lite and independent Policy Engine Lite. |
| T023 | Added the RG2-full governance trigger check. |

## What M0 Can Do End-to-End

The M0 workflow accepts runtime-visible daily advertising rows and performs this fixed process:

```text
runtime daily metrics
  -> blind baseline/current windows
  -> metric evidence
  -> CPA anomaly detection
  -> data-quality check
  -> runbook routing
  -> fixed runbook tools
  -> Evidence Store
  -> template claims
  -> safe action selection
  -> deterministic report
  -> Report Verifier
  -> EvidenceGate final evidence_status
```

It supports three demonstrated outcomes:

1. A clean CPA spike routes to the CPA Spike Runbook and produces `sufficient`.
2. Active traffic with zero reported conversions routes to Tracking Health and produces `data_quality_blocked`.
3. Low sample evidence routes to Fallback and produces `insufficient_data`.

M0 also enforces:

- runtime data cannot contain hidden/evaluation fields;
- baseline selection cannot use scenario metadata or injection windows;
- metric drivers are not called confirmed business causes;
- claims must cite existing evidence;
- actions must come from the safe allowlist;
- dangerous execution actions are rejected;
- reports cannot invent references or convert suspicion into confirmation.

## What M1 Adds

M1 adds a Controlled LLM Report Writer, not an LLM diagnosis engine.

The LLM client is injectable and mockable. No provider SDK, credentials, `.env` loading, or network call is implemented. Any candidate report must:

1. match a strict schema;
2. preserve the existing evidence, claims, actions, trace, and status;
3. pass the existing Report Verifier;
4. fall back to the deterministic report after bounded failure.

The LLM is allowed to render controlled language. It cannot calculate metrics, alter diagnosis, add evidence, add claims, select actions, or change final `evidence_status`.

## What M1.2 RG1-lite Adds

RG1-lite introduces a small, inspectable governance foundation:

- two YAML rule catalogs;
- stable `rule_id`;
- owner, version, priority, description, and required tests;
- strict malformed-rule rejection;
- deterministic matching order;
- `matched_rule_ids` and `policy_trace`;
- an independent Policy Engine Lite;
- a governance trigger that prevents premature RG2-full expansion.

Policy Engine Lite is intentionally not connected to M0. EvidenceGate remains the only owner of final `evidence_status` in the accepted M0 workflow.

## Intentionally Not Done

- No T024 Rule Registry or Rule Linter
- No Rule Diff
- No Policy Engine integration into M0 workflow
- No replacement of EvidenceGate
- No real LLM provider adapter, including DeepSeek
- No Analyst Layer, Q&A, Planner, or NL intent parser
- No public-dataset ETL or semi-synthetic data layer
- No classifier or three-way ablation
- No CLI, web UI, database, or persistence
- No real ad platform API
- No action execution, budget changes, bidding changes, or campaign pauses

## Current Test Status

The last completed feature task, T023, ended with:

```text
360 passed
```

The M0 evaluation harness currently contains three deterministic golden cases:

```text
total_cases = 3
passed_cases = 3
failed_cases = []
```

These are regression checks, not statistical evaluation or proof of real-world accuracy.

## Known Limitations

- Synthetic inputs are intentionally small and controlled.
- Only three golden cases exist.
- CPA spike is the primary anomaly family.
- Segment localization only supports `device`.
- Thresholds are deterministic MVP thresholds, not statistical significance.
- No seasonality, attribution delay, platform learning phase, or missing-date repair.
- The system identifies metric-level explanations and data risks, not confirmed root causes.
- Safe actions are evaluated for safety and relevance, not real-world effectiveness.
- The current demo is code/test based, not an operator-facing product.
- Fresh installation needs Python package tooling and may require network access.

## Why RG2-full Is Not Entered

RG2-full is condition-triggered, not the automatic next task. The current catalog contains four active rules, rule changes are not frequent enough, no safety failure has been recorded, and the owner has not selected a governance-showcase route.

This is a reversible decision. The trigger should be rerun if:

- active rules exceed 20;
- weekly rule changes reach at least 3;
- rule conflicts cause a safety failure;
- the owner explicitly chooses the showcase route.

## Next Possible Directions

The owner can choose among several strategies without entering T024:

1. **Consolidate the milestone:** rehearse the current demo, improve explanatory examples, and collect owner questions.
2. **M1.5 template-first Analyst:** begin with schemas/verifier and deterministic Q&A or investigation-plan baselines before any LLM variant.
3. **M2 data realism:** prepare a small local public-dataset fixture and semi-synthetic plan without downloading a large dataset.
4. **Evaluation depth:** add owner-approved cases only after defining what new behavior they are meant to test.
5. **RG2-full later:** rerun T023 only when a documented trigger condition changes.

No next direction is selected by this review.
