# data/fixtures/

> Dataset-derived and shared fixture policy for the AdOps Report-to-Insight Workbench.

## Purpose

This directory stores small, anonymized fixture samples derived from public datasets or created for shared use across examples and tests. Fixtures here are **not** runnable demo scripts — they are data files.

## Fixture size limits

- Maximum: 100 KB per file
- Recommended: < 10 KB per file
- If a fixture exceeds 100 KB, it must be split or reduced.

## What belongs here

- Small samples (20-200 rows) derived from public datasets listed in `docs/DATASET_SOURCE_CARDS.md`
- Anonymized shared fixtures used by multiple modules (adapters, analyzers, evaluation)
- Dataset cards accompanying each fixture

## What does NOT belong here

- Raw large dataset downloads (use `data/raw/` with `.gitignore` instead)
- Real customer data or real advertising exports
- API keys, credentials, or `.env` files
- Hidden/eval metadata (`true_conversions`, `scenario_id`, `injection_window`, `ground_truth`)

## Three fixture directories — what is the difference?

The project has three distinct fixture locations. Each has a specific role:

### `data/fixtures/` — dataset-derived shared fixtures

- **What:** Small anonymized samples derived from public datasets (e.g., Amazon Reviews, ESCI, Ad Copy datasets).
- **Who uses it:** Multiple modules may share these fixtures. Adapters read them to produce SourcePackets. Evaluation cases may reference them.
- **Policy:** Each file must have a dataset card (see `docs/DATASET_SOURCE_CARDS.md` section 6). License/terms must be checked before adding.
- **Example:** `data/fixtures/amazon_reviews_sample.csv` — 50 anonymized review rows from Amazon Fine Food Reviews.

### `examples/fixtures/` — runnable demo/example CSVs

- **What:** CSV files used by runnable example scripts in `examples/`. These are the inputs that users see when running demos.
- **Who uses it:** Example scripts like `examples/10_import_platform_report.py` (future T082) read these files to demonstrate the workflow.
- **Policy:** Must be small, anonymized, and clearly labeled as synthetic or sampled. No dataset card required, but origin must be documented in the example script or its README.
- **Example:** `examples/fixtures/facebook_ads_report_sample.csv` — a hand-crafted anonymous platform report for demo purposes.

### `tests/fixtures/` — test-only fixtures

- **What:** CSV/JSON files used exclusively by pytest test files. These exist to verify adapter logic, schema validation, and leakage prevention.
- **Who uses it:** Test files under `tests/` only. Never imported by src/ or examples/.
- **Policy:** Must be minimal (often 3-10 rows). Must test edge cases (missing fields, extra fields, forbidden metadata). No dataset card required.
- **Example:** `tests/fixtures/criteo_style_sample.csv` — 15-row synthetic fixture for ETL column mapping tests (already exists from T055).

## Summary table

| Directory | Purpose | Size | Dataset card? | Used by |
|---|---|---|---|---|
| `data/fixtures/` | Shared dataset-derived samples | < 100 KB | Yes | Adapters, evaluation, multiple modules |
| `examples/fixtures/` | Demo/example inputs | < 100 KB | No (document origin in example) | Example scripts |
| `tests/fixtures/` | Test-only data | < 10 KB | No | pytest test files only |

## Current state

As of T060, this directory is empty. Fixtures will be added in subsequent adapter tasks (T063-T067) per the vNext ROADMAP.

## Related documentation

- `docs/DATASET_SOURCE_CARDS.md` — dataset source links, license status, and fixture creation flow
- `docs/DEVELOPMENT_GUARDRAILS_VNEXT.md` — data and privacy rules