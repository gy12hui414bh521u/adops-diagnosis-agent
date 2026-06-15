# AdOps Diagnosis Agent

A rules-first, evidence-grounded prototype for diagnosing advertising performance anomalies without executing changes in a real ad account.

## Current Milestone

Completed:

- M0 Rules-only Core MVP
- M1 Controlled LLM Report Writer
- M1.2 RG1-lite Rule Governance Foundation

The M0 workflow can process runtime-visible daily metrics, select a blind baseline, detect a CPA spike or data-quality risk, run a fixed diagnostic runbook, produce grounded claims and allowlisted recommendations, verify the report, and assign final `evidence_status` through EvidenceGate.

RG2-full was not triggered. T024 Rule Registry / Rule Linter has not started.

## Recommended Demo Path

Windows PowerShell:

```powershell
cd E:\project4-ad-optimizer
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -c "import adops_agent; print('adops_agent import: OK')"
.\my-ad-optimizer\Scripts\python.exe -m pytest --version
```

Expected health-check output includes `True`, Python 3.10 or newer,
`adops_agent import: OK`, and a pytest version. The repository's existing
`my-ad-optimizer` environment is the primary demo path; an editable reinstall
is not required when these checks pass.

Run all tests:

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

Run the deterministic M0 evaluation harness:

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

Expected milestone results are `360 passed` and `3` of `3` golden cases passed.

## Optional Fresh Development Setup

Prepare this before a demo, not during screen sharing:

```powershell
cd E:\project4-ad-optimizer
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

The editable install uses isolated build dependencies and may require package
index access. If it stalls at `Installing build dependencies`, stop it, confirm
network/package-index access, install or upgrade `pip setuptools`, and retry
before the demo. Do not replace a known-working demo environment immediately
before presenting.

The current demo is test/evaluation based. There is no project CLI or UI yet.

## Optional DeepSeek Adapter

The project includes an optional DeepSeek-compatible callable for T021's
Controlled LLM Report Writer. Default tests and the standard demo do not need
an API key and do not make real provider calls.

For an explicitly approved real call, configure environment variables in the
current PowerShell session:

```powershell
$env:DEEPSEEK_API_KEY = "<your-key>"
$env:DEEPSEEK_BASE_URL = "https://api.deepseek.com"  # optional
$env:DEEPSEEK_MODEL = "deepseek-chat"                # optional
```

The adapter does not read `.env` files. Real calls may incur provider charges.
It is only a transport callable: returned content still passes through T021's
schema validation, Report Verifier, bounded retry, and deterministic fallback.
The LLM cannot change diagnosis, evidence, claims, actions, or final
`evidence_status`.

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
