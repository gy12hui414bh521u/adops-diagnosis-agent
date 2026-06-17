# CPA Spike Walkthrough

## What case is this?

This walkthrough covers the `cpa_spike_clean` golden case — the clearest example of a supported diagnosis path in the AdOps Diagnosis Agent.

**This is built-in synthetic data, not real advertising metrics. It does not claim production readiness or confirmed root cause.**

## Input

The case provides 14 days of runtime-visible daily metrics spanning 7 baseline days and 7 current days:

| Dimension | Baseline | Current |
|-----------|----------|---------|
| Impressions | ~2,000/day | ~2,000/day (stable) |
| Clicks | ~400/day | ~400/day (stable) |
| Cost | ~400/day | ~400/day (stable) |
| Reported conversions | ~40/day | ~24/day (dropped) |
| Revenue | ~800/day | ~480/day |

Key observation: traffic and spending stay roughly the same, but reported conversions drop from ~40/day to ~24/day.

## What the system does

1. **Blind baseline selection**: The system selects the 7 preceding days as a comparison baseline, without looking at any future or evaluation data.

2. **Metric calculation**: It calculates CTR, CPC, CVR, CPA, and ROAS for baseline and current windows.

3. **Anomaly detection**: It detects a CPA spike — CPA increased by ~67% (from 10 to ~16.67).

4. **Data quality check**: It checks whether the data is reliable enough to support a diagnosis. Data quality status: `normal` — no hard failure or conservative decline signal detected.

5. **Metric driver analysis**: It identifies CVR as the metric driver — CVR decreased by 40% while CPC remained stable. This means the CPA increase can be explained by the CVR decline at the metric level.

6. **Segment analysis**: It checks device-level contribution and finds mobile accounts for 100% of the conversion shortfall.

7. **Reliability scoring**: It assigns `high` reliability because the sample is sufficient and data quality is normal.

8. **Runbook selection**: It selects the `cpa_spike` runbook because CPA spike is detected with sufficient evidence.

9. **EvidenceGate**: It assigns `evidence_status = sufficient` — the evidence is strong enough to support the metric-level claim.

## Output

```
selected_runbook = cpa_spike
evidence_status = sufficient
safe_actions = []
report_valid = True
```

## Key evidence

| Evidence ID | What it means |
|-------------|---------------|
| `ev_metric_cpa` | CPA increased from 10 to ~16.67 |
| `ev_metric_cvr` | CVR decreased from 0.10 to 0.06 |
| `ev_alert_cpa_spike` | Anomaly detector flagged CPA spike, severity=high |
| `ev_metric_driver_cvr_drop` | CVR drop explains the CPA increase |
| `ev_data_quality_normal` | Data quality is clean — no tracking risk |
| `ev_reliability_high` | High reliability — sufficient sample, normal data quality |

## Claim

The system generates one claim:

> `clm_cpa_driver_cvr_drop` (metric_driver): CPA increased by 66.7%, while CVR decreased by 40.0%. At the metric level, the CPA increase can be explained by the CVR decrease.

**This is a metric-level observation, not a confirmed root cause.** The system does not claim why CVR dropped (e.g., landing page issues, audience changes, creative fatigue). Those would require investigation beyond what this system can determine.

## Why no safe actions?

The `cpa_spike` runbook produces claims and evidence, but no budget or campaign actions. The system identified the metric pattern but does not recommend changes to campaign spending. This is by design — the system diagnoses, it does not execute.

## Safety boundaries

- The system uses only runtime-visible metrics (impressions, clicks, cost, conversions, revenue, date, campaign, device).
- It never accesses `true_conversions`, `scenario_id`, `injection_window`, `ground_truth`, or any evaluation metadata.
- The diagnosis is grounded in evidence IDs, not free text.
- Actions are restricted to the safe action allowlist — in this case, none apply.
- The LLM report layer (if used) cannot change this diagnosis, evidence, claims, or actions.