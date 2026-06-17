# Demo Guide

## Examples-Driven Demo Path (Recommended First Path)

Start here for a 5-minute walkthrough that explains what the system does:

```powershell
# 1. Run all 3 built-in golden cases with human-readable summary
.\my-ad-optimizer\Scripts\python.exe examples\01_run_builtin_demo.py

# 2. Walk through one case with full evidence, claims, and explanation
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py
# Optional: select a different case
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py --case 1

# 3. Generate a static HTML review preview (opens in browser)
.\my-ad-optimizer\Scripts\python.exe examples\03_generate_html_preview.py --output review_preview.html

# 4. Explain the LLM report boundary (no real provider call)
.\my-ad-optimizer\Scripts\python.exe examples\04_optional_llm_report.py
```

For detailed plain-language explanations of each case, see:

- [CPA Spike walkthrough](../examples/sample_outputs/cpa_spike_walkthrough.md)
- [Tracking Risk walkthrough](../examples/sample_outputs/tracking_risk_walkthrough.md)
- [Low Sample walkthrough](../examples/sample_outputs/fallback_low_sample_walkthrough.md)

None of these examples require API keys or make network calls.

## Recommended Demo Commands

### Health Check

```powershell
cd E:\project4-ad-optimizer
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -c "import adops_agent; print('adops_agent import: OK')"
.\my-ad-optimizer\Scripts\python.exe -m pytest --version
```

### Full Test Suite

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

### Demo Summary (recommended)

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo
```

This prints each golden case with `selected_runbook`, `evidence_status`, `safe_action_ids`, and `report_valid`, plus a total/passed count.

### Demo Summary with Verbose Output

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose
```

This adds full evidence, claims, and workflow trace per case.

### Optional LLM Report Rendering

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

The `--llm-report` flag attempts controlled LLM report rendering for the first golden case through T021's safety chain (schema validation, Report Verifier, source-consistency, bounded retry, deterministic fallback). It requires `DEEPSEEK_API_KEY` in the environment. If the key is missing, the flag is silently ignored and the default deterministic demo runs.

Without `DEEPSEEK_API_KEY`, the default `python -m adops_agent.demo` and `python -m adops_agent.demo --llm-report` both produce the same output: no real API calls, no real LLM calls, no action execution.

With a valid key, the LLM attempts to render a report for the first golden case. If the LLM output passes all T021 safety checks, the output shows `Fallback used: False`. If any check fails, the system falls back to the deterministic report and shows the fallback reason. The LLM cannot change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results.

### Evaluation Harness (previous one-liner, still works)

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

## Demo Positioning

The current project has a CLI demo entrypoint (`python -m adops_agent.demo`). There is no web UI or Streamlit interface. The supported demo is a test/evaluation-based walkthrough of a deterministic diagnostic workflow.

The demo should show:

- the full test suite passes;
- three golden cases pass the evaluation harness;
- each case selects the expected runbook and safe status;
- claims, actions, reports, and hidden-metadata checks are constrained;
- the LLM layer cannot change diagnosis or actions.

## Recommended Pre-Demo Setup

Requirements:

- Windows PowerShell
- repository root at `E:\project4-ad-optimizer`
- existing virtual environment at `.\my-ad-optimizer`

Use the existing environment as the primary demo path:

```powershell
cd E:\project4-ad-optimizer
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -c "import adops_agent; print('adops_agent import: OK')"
.\my-ad-optimizer\Scripts\python.exe -m pytest --version
```

Expected checks:

```text
virtual environment path: True
Python: 3.10 or newer
adops_agent import: OK
pytest: version is printed
```

If all checks pass, do not reinstall the package before the demo. Proceed
directly to the tests and evaluation harness below.

## Optional Fresh Development Setup

Use this only when the existing environment is missing or broken. Complete it
before presentation day because package installation may need network access:

```powershell
cd E:\project4-ad-optimizer
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

Why pip may install build dependencies:

- `pyproject.toml` declares the `setuptools.build_meta` build backend;
- pip normally creates an isolated build environment for editable installation;
- it may download the declared build tooling even when project runtime
  dependencies are already installed.

If editable installation stalls at `Installing build dependencies`:

1. stop the install instead of waiting during a demo;
2. verify network and Python package-index access;
3. rerun the `pip setuptools` upgrade command;
4. retry the editable install before the demo;
5. keep using a previously verified environment if it still passes the health
   checks.

Do not use `--no-build-isolation` as the default workaround. It still requires
the selected environment to contain a working build backend and can make setup
failures less clear.

## Run the Full Test Suite

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Expected milestone result:

```text
839 passed, 6 skipped
```

The exact duration may differ by machine. The 6 skipped tests are real-provider
smoke tests that require both `DEEPSEEK_API_KEY` and `ADOPS_RUN_REAL_LLM_SMOKE=1`
environment variables.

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

If these commands pass, the current supported demo is ready. Use `python -m adops_agent.demo` for the structured demo summary, or `python -m adops_agent.demo --verbose` for full output.

The harness is an auto-grader. Workflow inputs contain runtime-visible metrics; expected outputs are loaded separately by the evaluator and are not passed into the workflow.

## Optional DeepSeek Provider Demo

The default demo does not use DeepSeek, does not need an API key, and does not
make network calls. T021 remains fully testable with fake clients.

`DeepSeekAdapter` is an optional callable that can be injected into
`write_controlled_llm_report`. It only:

1. serializes the existing controlled prompt;
2. sends a DeepSeek-compatible chat-completions request;
3. returns the provider's message content to T021.

It does not validate or approve the report itself. T021 still performs:

```text
provider content
  -> strict report schema
  -> Report Verifier
  -> source-consistency checks
  -> bounded retry
  -> deterministic fallback on failure
```

For a separately approved real-call demonstration:

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
$env:DEEPSEEK_BASE_URL = "https://api.deepseek.com"  # optional
$env:DEEPSEEK_MODEL = "deepseek-chat"                # optional
```

The adapter reads these process environment variables only. It does not read a
`.env` file or hardcode credentials. Missing `DEEPSEEK_API_KEY` fails before
any request is attempted.

Real provider calls may incur cost and can fail because of network, quota,
authentication, model availability, or provider response changes. Do not make
a real provider call during the standard demo unless it was explicitly planned
and approved. A provider failure falls back to the deterministic report when
the adapter is used through T021.

The LLM remains a rendering layer. It cannot change diagnosis, evidence,
claims, safe actions, or final `evidence_status`.

## Optional Real Provider Smoke Tests

The project includes optional smoke tests that verify the DeepSeek adapter can
make a real provider call and that the result enters the T021 controlled report
path. These tests do **not** verify LLM quality, diagnostic improvement, or
business effect.

They are **skipped by default** and require dual opt-in:

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
$env:ADOPS_RUN_REAL_LLM_SMOKE = "1"
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v
```

Both environment variables must be set. If either is missing, all real-call
tests are skipped with a clear reason message.

Real calls may incur provider charges. The smoke tests only verify:
1. The adapter can make one real provider call and return a non-empty string.
2. The result enters the T021 controlled path (schema validation, Report Verifier,
   bounded retry, deterministic fallback).
3. Failure is reported as `DeepSeekAdapterError`, not as an unhandled crash.
4. The real call does not change diagnosis, evidence, claims, actions, or
   `evidence_status`.

The real-call smoke test is a **transport and controlled-path check only**. It is
not ablation evidence, and it does not claim that real LLM providers improve
diagnostic quality or business outcomes.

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
9. Show the static HTML review preview (`python -m adops_agent.ui`).
10. Optionally show the attribution delay checker output (risk levels only, never "likely" or "confirmed").
11. Optionally show the seasonality-aware baseline (weekday-aligned row selection, standalone prototype).

## Track C Demo Additions

### Static HTML Review Preview

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui
```

This creates `review_preview.html` in the current directory. Open it in any browser. No server needed. The preview is read-only — no actions are executed and no LLM calls are made.

To display T051 diagnosis log records:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --log path/to/diagnosis_log.jsonl
```

### Attribution Delay Checker

The attribution delay checker is a supplementary evidence tool. It outputs risk levels (`unlikely`/`possible`/`not_assessed`), never "likely" or "confirmed". "Possible" is a hypothesis, not a diagnosis.

### Seasonality-aware Baseline

The seasonal baseline selects weekday-aligned historical rows for comparison. It is a standalone prototype and does not replace the existing blind trailing baseline in the M0 workflow.

### Public Dataset ETL Fixtures

Criteo-style and Avazu-style synthetic local CSV fixtures test ETL column mapping. They are not real data downloads, not benchmarks, and do not contain real advertiser data.

### Real DeepSeek Controlled Smoke (T047.5)

T047.5 verified that the DeepSeek adapter can make one real provider call and the result enters the T021 controlled path. The LLM did not change diagnosis, evidence_status, evidence, claims, actions, or workflow results. This proves transport/controlled-path correctness only, not that LLM improves diagnosis quality. Do not require a real provider call in live demo unless explicitly planned.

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
- that Policy Engine Lite owns the M0 final status;
- that Track C prototype tools are production systems;
- that the attribution delay checker confirms real attribution delay;
- that seasonal baseline replaces the existing workflow baseline;
- that public dataset fixtures are real data or benchmarks;
- that the real DeepSeek smoke proves LLM improves diagnosis quality.

Accurate wording:

> The project demonstrates a deterministic, evidence-grounded diagnostic workflow with safety checks and regression cases. Real-world validation and execution are outside the current milestone.
