# AdOps Diagnosis Agent

A rules-first, evidence-grounded prototype for diagnosing advertising performance anomalies without executing changes in a real ad account.

## Current Milestone

Completed:

- M0 Rules-only Core MVP
- M1 Controlled LLM Report Writer
- M1.2 RG1-lite Rule Governance Foundation

The M0 workflow can process runtime-visible daily metrics, select a blind baseline, detect a CPA spike or data-quality risk, run a fixed diagnostic runbook, produce grounded claims and allowlisted recommendations, verify the report, and assign final `evidence_status` through EvidenceGate.

RG2-full was not triggered. T024 Rule Registry / Rule Linter has not started.

## Quickstart

Windows PowerShell:

```powershell
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

Package installation may require network access unless dependencies are already cached. If the repository's existing `my-ad-optimizer` environment is available, use its Python executable directly.

Run all tests:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Run the deterministic M0 evaluation harness:

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

The current demo is test/evaluation based. There is no project CLI or UI yet.

## Documentation

- [Milestone review](docs/MILESTONE_REVIEW_M0_M1.md)
- [Demo guide](docs/DEMO_GUIDE.md)
- [Architecture overview](docs/ARCHITECTURE_OVERVIEW.md)
- [Authoritative specification](SPEC.md)
- [Development roadmap](ROADMAP.md)

## Safety Principles

- Rules-first metric calculation and diagnosis
- Strict runtime/evaluation metadata separation
- Claims grounded in existing evidence IDs
- Recommendations restricted to a safe action allowlist
- LLM cannot change diagnosis, final status, claims, evidence, or actions
- No real advertising API calls or action execution

## Scope

This repository demonstrates a controlled diagnostic workflow and regression harness. It does not prove production readiness, real-world causal diagnosis, or advertising performance improvement.
