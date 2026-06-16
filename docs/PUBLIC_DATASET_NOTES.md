# Public Dataset Notes

## What These Fixtures Are

The CSV fixtures in `tests/fixtures/` and their corresponding YAML configs in `configs/` are **synthetic local samples** inspired by public dataset column structures. They are NOT real data downloads.

### criteo_style_sample.csv

A small (~15 rows, ~900 bytes) synthetic fixture inspired by the Criteo Labs public dataset column shapes. Column names like `click_date`, `campaign_hash`, `conversions`, `revenue_usd` mimic Criteo-style ad-tech naming conventions.

### avazu_style_sample.csv

A small (~12 rows, ~650 bytes) synthetic fixture inspired by the Avazu public dataset column shapes. Column names like `click_date`, `banner_pos_group`, `bid_price`, `pay_price` mimic Avazu-style ad-tech naming conventions.

**Important:** The `conversions` and `pay_price` columns in the Avazu-style fixture are **synthetic proxy fields** mapped into the project's `daily_ad_metrics` runtime schema as `reported_conversions` and `revenue` respectively. They do NOT represent real Avazu benchmark semantics. The Avazu public dataset does not natively contain conversion/revenue columns in this form.

## What These Fixtures Are NOT

- NOT real Criteo or Avazu data downloads
- NOT production dataset samples
- NOT benchmarks proving real business effectiveness
- NOT containing real advertiser, campaign, or user data
- NOT proof of real-world advertising performance

## Purpose

These fixtures exist solely for:

1. **ETL shape/schema regression**: Testing that the ETL module correctly handles different column naming conventions
2. **Schema mapping validation**: Verifying that proxy columns map correctly into the `daily_ad_metrics` runtime schema
3. **Leakage regression**: Confirming that forbidden hidden/eval metadata fields never appear in ETL output

## Data Provenance

All fixture data is hand-crafted and deterministic. No data was downloaded from the internet. Campaign IDs use clearly anonymized names (e.g., `criteo_style_proxy_001`, `banner_group_a`) — these are not real advertiser identifiers.

## File Sizes

Each fixture CSV is intentionally small (< 5 KB) to keep the repository lightweight.