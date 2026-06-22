<p align="center">
  <h1 align="center">🔍 AdOps Diagnosis Agent</h1>
  <p align="center"><strong>Rules-first, evidence-grounded ad anomaly diagnosis system</strong></p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License: MIT">
  <img src="https://img.shields.io/badge/version-0.1.0-orange.svg" alt="Version 0.1.0">
  <img src="https://img.shields.io/badge/status-active-brightgreen.svg" alt="Status: Active">
</p>

---

## 📖 Overview

**AdOps Diagnosis Agent** detects advertising performance anomalies — CPA spikes, conversion drops, tracking failures — gathers structured evidence through deterministic tools, and produces safe, auditable conclusions.

### Why this exists

Most "AI for ads" projects default to throwing an LLM at the problem. We don't. This project starts from a different premise:

> **LLMs are not needed by default. They must earn their place through evidence.**

The system ships with **three variants** compared via rigorous ablation:

| Variant | Description | When used |
|---------|-------------|-----------|
| **M0** | Pure rules-only baseline (deterministic) | Always available, zero API cost |
| **M0.5** | Small classifier (scikit-learn, trained on synthetic/semi-synthetic data) | When rules are ambiguous |
| **M1** | LLM control layer (DeepSeek or OpenAI-compatible) | Only when M0/M0.5 is insufficient, under strict schema constraints |

If M1 cannot demonstrate measurable marginal value over M0/M0.5 in ablation experiments, **the project still succeeds** — as a rules-first diagnosis system that is fast, free, and auditable.

---

## 🏗 Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        USER QUERY                           │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    ANALYST LAYER                             │
│  Intent Parser → Diagnosis QA / Investigation Planner       │
│  (A0: template-first  |  A1: LLM-assisted, gated by A0)     │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    CONTROL LAYER                             │
│  ┌──────────┐   ┌──────────────┐   ┌───────────────────┐    │
│  │ M0: Rules│ → │M0.5: Classifier│ → │  M1: LLM (gated) │   │
│  └──────────┘   └──────────────┘   └───────────────────┘    │
│         Evidence Gate → Governance Trigger                  │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                     TOOLS LAYER                              │
│  Metric Calc │ Anomaly Detector │ Driver Analyzer           │
│  Data Quality │ Segment Analyzer │ Reliability Scorer       │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 EVIDENCE & RUNBOOK LAYER                     │
│  Evidence Store → Claim Builder → Runbooks                  │
│  (CPA Spike | Tracking Health | Fallback)                   │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                     ACTION CATALOG                           │
│  Allowlisted actions only: investigate, escalate, audit     │
│  NO budget changes. NO campaign pauses. NO bid changes.     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Design Principles

### 1. Rules-first — LLM must prove its value
The control layer starts deterministic. LLMs enter only when rules and small classifiers are insufficient, and only if ablation experiments prove marginal benefit.

### 2. Allowlist, not blocklist
The action catalog is an allowlist. The system cannot suggest budget changes, pause campaigns, or modify bids. It can only recommend investigation steps or escalate to humans.

### 3. Claims are templated, not free-form
Core numeric claims ("CPA increased by X%, driven by CVR drop of Y%") are mechanically generated from fixed YAML templates. LLMs cannot freely rewrite numeric facts.

### 4. Three-tier data strategy
| Tier | Type | Ground truth | Real distribution |
|------|------|-------------|-------------------|
| **A** | Pure synthetic | ✅ Known | ❌ Approximate |
| **B** | Semi-synthetic (real base + controlled injection) | ✅ Known | ✅ Real |
| **C** | Real read-only (Phase 3) | ❌ Unknown | ✅ Real |

Tier B bridges the gap — injecting controlled anomalies into real public datasets (Criteo, iPinYou, Avazu) so we have ground truth on real distributions.

### 5. Leakage firewall
The runtime system never sees `scenario_id`, `ground_truth_cause`, `injection_window`, or `data_tier`. Evaluation stays strictly independent.

---

## ✨ Features

- **Deterministic diagnostic runbooks** for CPA spike, tracking health, and fallback scenarios
- **Deterministic analysis tools**: metric calculation, anomaly detection, driver decomposition, segment analysis, data quality checking, reliability scoring
- **Evidence-grounded claims**: every conclusion is backed by structured evidence with traceable IDs
- **Three-mode comparison framework**: M0 (rules) vs M0.5 (classifier) vs M1 (LLM) ablation runner
- **Semi-synthetic evaluation**: controlled anomaly injection into real ad datasets with known ground truth
- **Safe action catalog**: allowlisted investigation and escalation actions only
- **HTML review previews**: generate human-readable diagnosis reports
- **45+ test files** with comprehensive coverage

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/adops-agent.git
cd adops-agent

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install the package in editable mode
pip install -e .

# Install dev dependencies (for testing)
pip install -e ".[dev]"
```

### Run the demo (no API key needed)

```bash
# Deterministic demo — rules-only, zero API calls
python -m adops_agent.demo

# Verbose output
python -m adops_agent.demo --verbose

# Generate HTML review preview
python -m adops_agent.ui
```

### With LLM (optional)

```bash
# Requires DEEPSEEK_API_KEY environment variable
export DEEPSEEK_API_KEY="your-key-here"
python -m adops_agent.demo --llm-report
```

---

## 📋 Usage

### Run a diagnosis

```python
from adops_agent.workflow import run_diagnosis
from adops_agent.data.synthetic_env import generate_synthetic_data

# Generate some ad metrics
df = generate_synthetic_data(days=30)

# Run the M0 (rules-only) diagnosis
result = run_diagnosis(df, mode="M0")

print(result.summary)
print(result.evidence)
print(result.actions)
```

### Run ablation experiments

```bash
# Compare M0 vs M0.5 vs M1 on semi-synthetic data
python -m adops_agent.evaluation.ablation_runner
```

### Run tests

```bash
# All tests
pytest

# With coverage
pytest --cov=adops_agent

# Specific module
pytest tests/test_metric_calculator.py -v
```

---

## 📁 Project Structure

```
├── src/adops_agent/           # Main package
│   ├── __init__.py            # Package entry, version
│   ├── workflow.py            # M0 diagnosis workflow
│   ├── demo.py                # CLI demo entry point
│   ├── data/                  # Data layer
│   │   ├── synthetic_env.py   # Synthetic daily metrics generator
│   │   ├── injection.py       # Controlled anomaly injection
│   │   ├── public_dataset_etl.py  # Public dataset CSV ETL
│   │   └── ...
│   ├── tools/                 # Deterministic analysis tools (7 tools)
│   ├── runbooks/              # Diagnostic runbooks (CPA spike, tracking, fallback)
│   ├── evidence/              # Evidence store, claim builder, action catalog
│   ├── control/               # M0/M0.5/M1 control layer
│   ├── rules/                 # Rule loader, policy engine, governance
│   ├── agent/                 # Constrained LLM report writer & verifier
│   ├── analyst/               # Analyst layer (QA, investigation planner)
│   ├── evaluation/            # Ablation runner, eval framework
│   ├── storage/               # Diagnosis log
│   └── ui/                    # HTML review preview generator
├── tests/                     # 45+ test files
├── configs/                   # YAML configuration files
│   ├── evidence_rules.yaml
│   ├── claim_templates.yaml
│   ├── action_catalog.yaml
│   └── rules/
├── data/fixtures/             # Test fixtures
├── docs/                      # Architecture docs, SPEC, governance
└── pyproject.toml             # Project metadata & dependencies
```

---

## ⚙️ Configuration

All runtime behavior is configured via YAML files in `configs/`:

| File | Purpose |
|------|---------|
| `evidence_rules.yaml` | Sample size thresholds, reliability rules |
| `claim_templates.yaml` | Templates for mechanically-generated claims |
| `action_catalog.yaml` | Allowlisted actions (investigate, escalate only) |
| `rules/evidence_status_rules.yaml` | Policy engine rules for evidence status |
| `rules/action_relevance_rules.yaml` | Action filtering by evidence status |
| `injection_configs.yaml` | Anomaly injection scenarios |
| `public_dataset_etl.yaml` | Column mappings for public dataset ETL |

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=adops_agent --cov-report=term-missing

# Run a specific test file
pytest tests/test_m0_workflow.py -v

# Run tests matching a pattern
pytest -k "cpa"
```

---

## 🗺 Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| **M0** | Rules core — deterministic tools, runbooks, evidence, claims | ✅ Done |
| **M1** | Constrained LLM report writer + verifier | ✅ Done |
| **M2** | Ablation framework, semi-synthetic evaluation, M0.5 classifier | ✅ Done |
| **Phase 2** | Additional runbooks (ROAS, CVR, audience, budget, attribution delay) | 🔨 In progress |
| **Phase 3** | Real read-only data, production deployment considerations | 📅 Planned |

---

## 🤝 Contributing

This project follows strict architectural principles. Before contributing, please read:

1. [`docs/archive/SPEC.md`](docs/archive/SPEC.md) — the authoritative specification
2. [`docs/governance/RULE_GOVERNANCE.md`](docs/governance/RULE_GOVERNANCE.md) — rule governance strategy
3. [`docs/governance/ANALYST_LAYER.md`](docs/governance/ANALYST_LAYER.md) — analyst layer strategy

Key constraints to respect:
- The action catalog is an **allowlist** — do not add budget/pause/bid actions
- Claims must be **templated**, not free-form
- LLM integration must pass the **ablation gate** — prove marginal value
- Never expose ground truth to the runtime system

---

## 📄 License

MIT © 2026 Yanan Wang

---

## 🙏 Acknowledgments

- Public ad datasets: Criteo, iPinYou, Avazu
- Built with Python, pandas, numpy, PyYAML
- LLM provider: DeepSeek (optional, OpenAI-compatible API)

---

<p align="center">
  <sub>Built with the principle that deterministic systems should be the default, and AI should earn its place.</sub>
</p>
