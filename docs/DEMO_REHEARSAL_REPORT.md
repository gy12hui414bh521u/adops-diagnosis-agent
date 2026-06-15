# Demo Rehearsal Report

## 1. Rehearsal Scope

Task: `T023.6: demo rehearsal and presentation check`

Date: June 15, 2026

This rehearsal followed the current reviewer-facing path without changing source
code, tests, configuration, README, or the existing milestone documentation.

Current project status:

- M0 Rules-only Core MVP is complete.
- M1 Controlled LLM Report Writer is complete.
- M1.2 RG1-lite Rule Governance Foundation is complete.
- T023.5 milestone documentation is complete.
- RG2-full was not triggered.
- T024 and T026 have not been entered.

The current demo is test/evaluation based. There is no project CLI or UI.

## 2. Documents Reviewed

- `README.md`
- `docs/DEMO_GUIDE.md`
- `docs/ARCHITECTURE_OVERVIEW.md`
- `docs/MILESTONE_REVIEW_M0_M1.md`

Together, these documents are sufficient to explain the current milestone,
architecture, safety model, three golden cases, and known limitations.

## 3. Exact Commands Tested

### Existing virtual environment

```powershell
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -m pip show adops-agent
.\my-ad-optimizer\Scripts\python.exe -m pip show setuptools
```

Result:

- virtual environment Python exists: yes;
- Python version: `3.12.0`;
- `adops-agent 0.1.0` is installed editable from this repository;
- `setuptools` package metadata was not found in the existing environment.

### Documented editable install

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

Result:

- the command recognized the local project;
- it remained at `Installing build dependencies`;
- the rehearsal stopped it after the 45-second command timeout.

This is an environment/setup limitation, not a workflow test failure. The
documented preceding command to install or upgrade `pip setuptools` may require
network access. A fresh-machine demo should prepare dependencies before the
presentation rather than install them live.

The rehearsal did not recreate `my-ad-optimizer`, because the approved demo
uses the existing working environment and recreating it would unnecessarily
modify that environment.

### Full test suite

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Result:

```text
360 passed in 1.24s
```

The required final validation rerun also passed:

```text
360 passed in 1.08s
```

### Evaluation harness exactly as documented

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

Result:

```text
total_cases = 3
passed_cases = 3
failed_cases = []
```

### Optional case summary exactly as documented

The PowerShell here-string command in `docs/DEMO_GUIDE.md` also ran
successfully. Its reviewer-facing summary was:

| Case | Selected runbook | Final status | Safe actions | Report |
| --- | --- | --- | --- | --- |
| `cpa_spike_clean` | `cpa_spike` | `sufficient` | none | valid |
| `tracking_risk` | `tracking_health` | `data_quality_blocked` | tracking checks and budget protection | valid |
| `fallback_low_sample` | `fallback` | `insufficient_data` | `extend_observation_window` | valid |

## 4. What Worked

- The documented virtual environment path exists.
- The existing editable package imports and runs.
- The full test command works as written.
- The evaluation command works as written.
- The optional three-case summary works as written.
- Golden-case results match the guide.
- The architecture documents accurately distinguish EvidenceGate from the
  independent Policy Engine Lite.
- The documents consistently say that the LLM is controlled and mock-only.
- The documents clearly avoid production-readiness and causal-accuracy claims.

## 5. Issues or Missing Pieces

### Setup reproducibility risk

The editable install command did not finish in the rehearsal because pip tried
to install build dependencies and timed out. The existing environment also
does not report installed `setuptools` metadata.

The current README and guide already warn that fresh setup may require network
access and that `setuptools` must be installed first. The remaining issue is
presentation reliability: a reviewer should not depend on a live fresh install.

Recommended documentation follow-up:

- optionally add a short "pre-demo environment check" block;
- optionally record a tested clean-machine setup after dependencies are cached;
- do not change package configuration merely to hide a network limitation.

### No single demo entrypoint

There is no CLI command such as `adops-agent demo`. The current Python one-liner
and PowerShell here-string are accurate, but visually heavier than a dedicated
demo entrypoint.

This is not a documentation error. It is a possible future feature and must be
approved as a separate task.

### Test output is verbose

`pyproject.toml` configures verbose pytest output. It proves coverage, but a
screen-sharing demo should focus on the final summary instead of scrolling
through all 360 test names.

## 6. Three-Minute Demo Script

### 0:00-0:30 - Position the project

> This is a rules-first, evidence-grounded advertising diagnosis prototype. It
> diagnoses structured runtime metrics, produces traceable evidence and safe
> recommendations, and never executes changes in an ad account.

Show the README milestone and safety principles.

### 0:30-1:00 - Show the architecture

Show the flow diagram in `docs/ARCHITECTURE_OVERVIEW.md`.

> Deterministic tools calculate metrics and detect signals. Fixed runbooks
> collect evidence. Claims cite evidence IDs. Actions come from a safe
> allowlist. EvidenceGate alone creates the M0 final evidence status.

### 1:00-2:15 - Run the evaluator

Run the documented evaluation command, then show:

- `3` total cases;
- `3` passed cases;
- no failed cases.

Briefly explain:

- CPA spike: supported metric-level diagnosis;
- tracking risk: data quality blocks optimization conclusions;
- low sample: safe fallback instead of forced diagnosis.

### 2:15-2:45 - Explain controlled LLM and governance

> The LLM is only allowed to render an existing report. Schema validation and
> Report Verifier reject invented references, dangerous actions, or stronger
> claims. RG1-lite records deterministic rules, but Policy Engine Lite is not
> wired into M0 and does not replace EvidenceGate.

### 2:45-3:00 - Close with limits

> This demonstrates an auditable diagnostic and safety architecture. It does
> not demonstrate production readiness, real advertising integration, causal
> accuracy, or measured business lift.

## 7. Seven-Minute Demo Script

### 0:00-1:00 - Problem and design choice

Explain that ad anomalies are risky when metric calculation, diagnosis,
language generation, and action selection are mixed together. The project
separates those responsibilities and uses rules first.

### 1:00-2:00 - Architecture walkthrough

Show:

```text
runtime metrics
  -> blind baseline
  -> tools
  -> runbook
  -> evidence / claims / safe actions
  -> report verifier
  -> EvidenceGate
  -> evaluation
```

Point out runtime/evaluation separation and the final-status boundary.

### 2:00-2:30 - Test health

Run the full suite and show the final `360 passed` summary.

Explain that the suite covers individual tools, workflow boundaries, hidden
metadata rejection, reporting safety, governance, and evaluator behavior.

### 2:30-4:45 - Three golden cases

Run the optional case summary.

For `cpa_spike_clean`:

> Current CPA is higher than the blind baseline. The system identifies a
> metric-level CVR explanation, not a confirmed business root cause.

For `tracking_risk`:

> Traffic and spend remain active while reported conversions reach zero. The
> system prioritizes signal quality, selects tracking checks, and explicitly
> protects against unsupported budget changes.

For `fallback_low_sample`:

> The evidence is too weak, so the system extends observation rather than
> manufacturing certainty.

### 4:45-5:45 - Evidence and safety

Show one workflow result and point to:

- evidence IDs and source tools;
- claim `supporting_evidence_ids`;
- allowlisted safe action IDs;
- report verifier validity;
- workflow trace;
- final `evidence_status`.

Explain that traceability is the central product idea.

### 5:45-6:30 - LLM and RG1-lite

Explain:

- controlled LLM reporting is injectable/mockable;
- no real provider is connected;
- the LLM cannot alter evidence, claims, actions, or status;
- RG1-lite has rule metadata and traces;
- Policy Engine Lite remains an independent experiment;
- RG2-full did not trigger because the project has four active rules, one
  weekly change, no safety failure, and no owner showcase choice.

### 6:30-7:00 - Honest close

State the limitations and present the next options without claiming one has
already been selected.

## 8. What to Show During Screen Sharing

1. README current milestone and safety principles.
2. Architecture flow diagram.
3. Final line of the full pytest run.
4. Evaluation summary with three passed cases.
5. Optional per-case summary.
6. One example of evidence IDs and supporting claim references.
7. Tracking-risk safe actions.
8. Report verifier result.
9. EvidenceGate ownership explanation.
10. RG2 trigger snapshot and current limitations.

Keep the editor and terminal font large. Prepare the environment before the
call, and avoid spending presentation time on package downloads.

## 9. What Not to Claim

Do not claim:

- production readiness;
- real ad-account or advertising API integration;
- automatic campaign, budget, or bidding execution;
- confirmed tracking failure;
- confirmed business root cause;
- statistical significance;
- real-world diagnosis accuracy;
- improved CPA or ROAS;
- real LLM provider integration;
- that three deterministic cases are statistical evaluation;
- that Policy Engine Lite controls the M0 workflow;
- that RG2-full has been implemented or triggered.

## 10. Interview Talking Points

### Why rules-first?

Metric formulas, thresholds, allowlists, status transitions, and safety checks
need deterministic tests and stable traces. LLM variability adds no value to
those calculations and makes failures harder to audit.

### Why is the LLM controlled?

The LLM is useful for presentation, not authority. It receives existing
artifacts, must satisfy a schema, passes a verifier, and falls back to a
deterministic report. It cannot change diagnosis, status, claims, or actions.

### Why does runtime/evaluation separation matter?

Golden cases know the intended scenario, but a real diagnostic system would
not. Preventing runtime access to scenario IDs, injection windows, and ground
truth stops the system from answering with information unavailable in reality.

### Why does the safe action allowlist matter?

Diagnosis uncertainty should not become operational risk. The allowlist limits
output to checks, observation, budget protection, and human review. The system
does not pause campaigns or change budgets or bids.

### Why was RG2-full not triggered?

The current governance burden is small: four active rules, one weekly change,
no safety failure, and no explicit governance-showcase choice. Registry,
linter, and diff infrastructure would currently add more framework than value.
The decision is reversible when a trigger changes.

## 11. Current Demo Limitations

- No CLI or UI.
- No real advertising platform API.
- No action execution.
- No real LLM provider integration.
- Synthetic and deterministic inputs dominate the current milestone.
- Only three golden cases exist.
- Golden cases are regression checks, not statistical evaluation.
- No proof of production reliability, causal accuracy, or business lift.
- Fresh editable installation can depend on network/build tooling.

## 12. Recommended Next Step

Immediate recommendation: keep the current demo flow and make a small,
separately approved documentation patch only if the owner wants a pre-demo
environment checklist. The current guide is accurate enough to present.

Strategic options:

1. Build a small CLI demo entrypoint to reduce presentation friction.
2. Add more owner-approved golden cases to deepen regression coverage.
3. Connect a DeepSeek adapter later, only as an injectable controlled report
   provider with the existing schema, verifier, retry, and fallback boundaries.
4. Continue rehearsing the current architecture before selecting a feature
   direction.

This rehearsal does not select or implement any of these options.

## 13. T023.7 Setup Reliability Follow-Up

The rehearsal found that the business demo path was healthy, but a fresh
editable install could pause while pip installed isolated build dependencies.
That made the old quickstart too risky as the first step of a live demo.

T023.7 addresses the issue by:

- making the existing `my-ad-optimizer` environment the recommended demo path;
- adding explicit path, Python, package-import, and pytest health checks;
- stating that editable reinstall is unnecessary when those checks pass;
- moving fresh environment creation to an optional development setup;
- explaining why PEP 517 editable installation may fetch build dependencies;
- documenting how to stop, diagnose, and retry a stalled install before a demo.

No packaging configuration was changed. The remaining risk is that a genuinely
fresh machine still needs Python package-index access or cached dependencies.
A CLI could improve presentation ergonomics later, but it is not required to
run the current test/evaluation demo and was not implemented in this patch.
