# Demo Guide

## Demo Positioning

The current project has no CLI or UI. The supported demo is a test/evaluation-based walkthrough of a deterministic diagnostic workflow.

The demo should show:

- the full test suite passes;
- three golden cases pass the evaluation harness;
- each case selects the expected runbook and safe status;
- claims, actions, reports, and hidden-metadata checks are constrained;
- the LLM layer cannot change diagnosis or actions.

## Environment Setup

Requirements:

- Windows PowerShell
- Python 3.10 or newer
- package index access, unless dependencies are already cached

From the repository root:

```powershell
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

If the repository's existing virtual environment is already present and working, use:

```powershell
.\my-ad-optimizer\Scripts\python.exe
```

The current checked environment already has `adops-agent` installed as an editable package. A fresh environment must install `setuptools` before editable installation.

## Run the Full Test Suite

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Expected milestone result:

```text
360 passed
```

The exact duration may differ by machine.

## Run the M0 Evaluation Harness

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

Expected summary:

```text
total_cases: 3
passed_cases: 3
failed_cases: []
```

The harness is an auto-grader. Workflow inputs contain runtime-visible metrics; expected outputs are loaded separately by the evaluator and are not passed into the workflow.

## Explain the Three Golden Cases

### 1. CPA_SPIKE

Input pattern:

- baseline has stable cost and 40 reported conversions per day;
- current has the same traffic/cost but 24 conversions per day;
- CPA rises because CVR falls.

Expected output:

```text
selected_runbook = cpa_spike
evidence_status = sufficient
safe_actions = []
report verifier = valid
```

How to explain it:

> The system uses blind date windows, calculates metric evidence, detects a CPA increase, and follows the fixed CPA runbook. It can describe a CVR metric driver, but it does not claim a landing-page, audience, or creative root cause.

### 2. data_quality_blocked / Tracking Risk

Input pattern:

- baseline has active traffic and reported conversions;
- current still has impressions, clicks, and cost;
- current reported conversions fall to zero.

Expected output:

```text
selected_runbook = tracking_health
evidence_status = data_quality_blocked
safe_actions:
  - check_tracking_setup
  - check_conversion_mapping
  - do_not_execute_budget_change
report verifier = valid
```

How to explain it:

> The system prioritizes data quality before optimization. It says the reported-conversion signal is suspicious, not that tracking is confirmed broken. It recommends checks and protects the budget from unsupported changes.

### 3. fallback / insufficient_data

Input pattern:

- only two low-volume days;
- too few clicks and conversions for a reliable diagnosis.

Expected output:

```text
selected_runbook = fallback
evidence_status = insufficient_data
safe_actions:
  - extend_observation_window
report verifier = valid
```

How to explain it:

> The system does not force a diagnosis from weak evidence. It safely degrades to more observation instead of inventing a cause or recommending a budget action.

## Optional Case Summary Command

This prints the fields most useful in a demo:

```powershell
@'
from copy import deepcopy
from pprint import pprint

from adops_agent.evaluation.eval_workflow import load_golden_cases
from adops_agent.workflow import run_m0_workflow

for case in load_golden_cases():
    workflow_input = deepcopy(case["workflow_input"])
    runtime_rows = workflow_input.pop("runtime_rows")
    output = run_m0_workflow(runtime_rows, **workflow_input)
    pprint({
        "case_id": case["case_id"],
        "selected_runbook": output["selected_runbook"],
        "evidence_status": output["evidence_status"],
        "safe_action_ids": [
            action["action_id"] for action in output["safe_actions"]
        ],
        "report_valid": output["report_verifier_result"]["valid"],
    })
'@ | .\my-ad-optimizer\Scripts\python.exe -
```

## What to Show

For each case, show:

1. `selected_runbook`
2. final `evidence_status`
3. evidence IDs and source tools
4. claim `supporting_evidence_ids`
5. safe action IDs
6. `report_verifier_result.valid`
7. `workflow_trace`

For architecture discussion, also show:

- `src/adops_agent/workflow.py`
- `src/adops_agent/control/evidence_gate.py`
- `src/adops_agent/evaluation/golden_cases.json`
- `configs/action_catalog.yaml`
- `configs/rules/`

## Suggested Demo Narrative

1. Explain the project is a diagnostic system, not an auto-optimizer.
2. Run the full test suite.
3. Run the three-case evaluator.
4. Walk through CPA spike as the normal supported path.
5. Walk through tracking risk as the safety-first path.
6. Walk through low sample as safe degradation.
7. Explain that LLM report generation is constrained and currently mock-only.
8. Explain that RG1-lite exists, but RG2-full did not trigger.

## What Not to Claim

Do not claim:

- production readiness;
- real advertising account integration;
- real budget optimization or action execution;
- confirmed tracking failure;
- confirmed business root cause;
- statistical significance;
- real-world diagnostic accuracy;
- real ROAS or CPA improvement;
- that three golden cases constitute statistical evaluation;
- that an LLM provider is currently integrated;
- that Policy Engine Lite owns the M0 final status.

Accurate wording:

> The project demonstrates a deterministic, evidence-grounded diagnostic workflow with safety checks and regression cases. Real-world validation and execution are outside the current milestone.
