# Fallback / Low Sample Walkthrough

## What case is this?

This walkthrough covers the `fallback_low_sample` golden case — the safe degradation path where the system does not have enough data to support any diagnosis, so it recommends collecting more data.

**This is built-in synthetic data, not real advertising metrics. It does not claim production readiness.**

## Input

The case provides only 2 days of low-volume metrics:

| Dimension | Value |
|-----------|-------|
| Days of data | 2 (insufficient for reliable analysis) |
| Clicks | Very low |
| Conversions | Very low |

Key observation: there simply is not enough data to draw any reliable conclusion. The system does not force a diagnosis from weak evidence.

## What the system does

1. **Blind baseline selection**: The system attempts to select baseline windows, but has very limited history.

2. **Metric calculation**: Metrics are calculated, but the sample is too small for reliability.

3. **Reliability check**: The reliability scorer finds insufficient data — sample sizes are too small to support confident conclusions.

4. **Data quality check**: With such small data, the system cannot confirm or deny data quality issues.

5. **EvidenceGate**: Because the sample is insufficient for any reliable diagnosis, the system assigns `evidence_status = insufficient_data`. This is deliberate — it means "we don't know enough to say anything useful."

6. **Runbook selection**: It selects the `fallback` runbook, which handles cases where no specific diagnosis can be supported.

## Output

```
selected_runbook = fallback
evidence_status = insufficient_data
safe_actions = [extend_observation_window]
report_valid = True
```

## Key evidence

| Evidence ID | What it means |
|-------------|---------------|
| Insufficient data signals | The system cannot produce reliable metric-level or data-quality evidence from such small samples |

## Claim

The system generates one claim:

> `clm_unsupported_pattern` (unsupported_pattern): No supported claim can be generated from the evidence.

This is honest — the system admits it cannot find a supported pattern rather than guessing.

## Why extend_observation_window?

The only safe action is `extend_observation_window` (risk=low, investigation type). This means:

- Do not change budget, bids, or targeting based on this data.
- Wait for more data to accumulate before attempting diagnosis again.
- This is a conservative, safe recommendation.

## Why not just diagnose anyway?

The system could try to find patterns in 2 days of data, but:

1. Small samples produce unreliable statistics (high variance, low confidence).
2. Any apparent "pattern" could easily be random noise.
3. Acting on noise risks wasting real budget.
4. The system chooses safe degradation over false confidence.

This is the "do no harm" principle: when you don't know, say you don't know.

## Safety boundaries

- `evidence_status = insufficient_data` is an explicit statement of uncertainty, not a diagnosis.
- The only action is to observe more, never to change campaigns.
- The system does not guess, fabricate a root cause, or recommend spending changes.
- The fallback runbook is the safest possible output — it admits limitations and protects the advertiser.