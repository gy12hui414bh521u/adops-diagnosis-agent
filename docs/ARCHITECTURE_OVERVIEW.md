# Architecture Overview

## Design Principle

The system separates calculation, evidence, diagnosis flow, final status, reporting, evaluation, LLM rendering, and rule governance. This prevents a report or LLM from quietly becoming the diagnosis engine.

## Layered Architecture

### Data Layer

Location: `src/adops_agent/data/`

Responsibilities:

- define daily metric fields;
- generate clean synthetic runtime rows;
- create a separated CPA spike scenario and hidden ground truth;
- select blind baseline/current windows from runtime dates.

Runtime code must not read scenario IDs, injection windows, true conversions, or ground truth.

### Tools Layer

Location: `src/adops_agent/tools/`

Responsibilities:

- calculate CTR, CPC, CVR, CPA, and ROAS;
- detect CPA spikes;
- identify metric-level CPC/CVR drivers;
- check reported-conversion data quality;
- localize device contribution;
- score evidence reliability.

Tools produce structured evidence. They do not produce final status, claims, actions, or business root causes.

### Evidence Layer

Location: `src/adops_agent/evidence/`

Responsibilities:

- store runtime-visible evidence;
- reject hidden/evaluation metadata;
- build claims from controlled templates;
- load the safe action allowlist;
- select recommendation-only safe actions.

Claims must cite existing evidence. Actions cannot be executed and cannot leave the allowlist.

### Runbook Layer

Location: `src/adops_agent/runbooks/`

Current runbooks:

- CPA Spike
- Tracking Health
- Fallback

Runbooks orchestrate existing tools in fixed sequences. They can produce `evidence_status_candidate`, but not final `evidence_status`.

### Workflow Layer

Location: `src/adops_agent/workflow.py`

Responsibilities:

- apply blind windowing;
- calculate initial metric and alert evidence;
- route to one primary runbook;
- collect evidence, claims, and safe actions;
- call report writer and verifier;
- call EvidenceGate;
- return a traceable result.

The workflow is deterministic and does not use an LLM planner.

### Report Layer

Location: `src/adops_agent/agent/report_writer.py` and `report_verifier.py`

Responsibilities:

- render existing evidence, claims, actions, trace, and candidate status;
- reject unsupported references;
- reject dangerous actions and causal overstatement;
- reject hidden metadata and final-status leakage.

The verifier is a mechanical safety checker, not a new diagnostic tool.

### Evaluation Layer

Location: `src/adops_agent/evaluation/`

Responsibilities:

- load runtime-only golden cases;
- keep acceptable outputs separate from workflow input;
- run the M0 workflow;
- check status, runbook, actions, claim grounding, report validity, and leakage;
- return deterministic pass/fail summaries.

Current coverage is three regression cases, not statistical evaluation.

### Controlled LLM Report Layer

Location:

- `src/adops_agent/agent/llm_report_writer.py`
- `src/adops_agent/agent/prompts.py`
- `src/adops_agent/agent/schemas.py`

Responsibilities:

- accept an injected/mockable LLM callable;
- validate structured report output;
- preserve all source artifacts;
- run Report Verifier;
- retry within a fixed bound;
- fall back to deterministic reporting.

No real provider adapter or network call is implemented.

### RG1-lite Rule Governance Layer

Location:

- `configs/rules/`
- `src/adops_agent/rules/rule_loader.py`
- `src/adops_agent/rules/policy_engine.py`
- `src/adops_agent/rules/governance_trigger.py`

Responsibilities:

- hold a small set of metadata-rich rules;
- reject malformed or duplicate rules;
- apply deterministic ordering;
- expose matched rule IDs and policy trace;
- decide whether RG2-full is justified.

Policy Engine Lite is independent and not connected to the accepted M0 workflow.

## Current System Flow

```text
Synthetic/runtime daily metrics
          |
          v
Blind baseline selector
          |
          v
Metric calculator -> anomaly detector -> data-quality checker
          |
          v
Runbook router
   |           |             |
   v           v             v
CPA Spike   Tracking      Fallback
Runbook     Health
   \           |             /
    \          |            /
     v         v           v
Evidence Store -> Claim Builder -> Safe Action Selector
          |
          v
Deterministic Report Writer -> Report Verifier
          |
          v
EvidenceGate -> final evidence_status
          |
          v
Workflow output -> Evaluation Harness
```

Optional, separate report path:

```text
Existing workflow artifacts
          |
          v
Controlled LLM Report Writer
          |
   schema + verifier
          |
          v
accepted rendering OR deterministic fallback
```

Independent governance path:

```text
runtime-visible policy summary + RG1-lite catalogs
          |
          v
Policy Engine Lite
          |
          v
policy_status + allowed/blocked actions + policy_trace

This path is not wired into M0 workflow.
```

## Where LLM Is Allowed

LLM is allowed only in the controlled report-rendering boundary:

- input is existing evidence, claims, safe actions, traces, and statuses;
- output must satisfy the strict schema;
- references and language must pass Report Verifier;
- failure uses deterministic fallback.

## Where LLM Is Not Allowed

LLM cannot:

- calculate metrics;
- choose baseline windows;
- detect anomalies;
- route tools or runbooks;
- create evidence;
- create or change claims;
- create or change actions;
- change final `evidence_status`;
- read hidden ground truth;
- execute an advertising action.

## Why EvidenceGate Owns Final evidence_status

Runbooks produce candidates because they only understand their local diagnostic path. Report writers format existing artifacts. Tools produce evidence. None of these layers should make the final cross-cutting status decision.

EvidenceGate is the accepted M0 single entry point because it:

- receives candidate status, evidence, and claims;
- applies centralized M0 status rules;
- returns a traceable reason and source;
- prevents final status logic from leaking into tools, runbooks, or reports.

This ownership is protected by regression tests.

## Why Policy Engine Lite Is Independent

T022 tested a governance design without changing the accepted M0 closure. Connecting Policy Engine Lite immediately would have:

- changed T019 workflow behavior;
- replaced or duplicated EvidenceGate ownership;
- expanded T022 beyond its approved scope;
- made M1.2 code a dependency of M0.

Therefore Policy Engine Lite currently demonstrates rule loading, deterministic matching, action filtering, and policy trace as a standalone module. T023 found no RG2-full trigger, so no further governance integration or framework expansion is underway.

## Safety Boundary Summary

```text
runtime data != evaluation ground truth
metric driver != confirmed cause
candidate status != final evidence_status
safe recommendation != executed action
valid citation != proven reasoning correctness
controlled LLM rendering != LLM diagnosis
three passing golden cases != production validation
```
