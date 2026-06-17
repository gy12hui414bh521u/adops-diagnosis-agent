# Tracking Risk Walkthrough

## What case is this?

This walkthrough covers the `tracking_risk` golden case — the safety-first path where the system refuses to recommend budget changes because reported data may be unreliable.

**This is built-in synthetic data, not real advertising metrics. It does not claim production readiness or confirmed tracking failure.**

## Input

The case provides daily metrics where:

| Dimension | Baseline | Current |
|-----------|----------|---------|
| Impressions | Normal | Normal (stable) |
| Clicks | Normal | Normal (stable) |
| Cost | Normal | Normal (stable) |
| Reported conversions | Normal | Near zero |

Key observation: traffic and spending remain stable, but reported conversions drop to near-zero. This could be a real conversion decline or a tracking/data collection problem.

## What the system does

1. **Blind baseline selection**: Selects preceding days as comparison baseline.

2. **Metric calculation**: Calculates CTR, CPC, CVR, CPA, ROAS. CVR and CPA are extreme because conversions dropped to near-zero.

3. **Data quality check**: The system detects that reported conversions show a suspicious pattern — they dropped to near-zero while traffic and cost remained normal. Data quality status: flagged as a risk.

4. **EvidenceGate**: Because data quality is flagged, the system assigns `evidence_status = data_quality_blocked`. This means the system will not support optimization actions based on potentially unreliable data.

5. **Runbook selection**: It selects the `tracking_health` runbook, which focuses on checking data integrity rather than adjusting campaigns.

## Output

```
selected_runbook = tracking_health
evidence_status = data_quality_blocked
safe_actions = [check_tracking_setup, check_conversion_mapping, do_not_execute_budget_change]
report_valid = True
```

## Key evidence

| Evidence ID | What it means |
|-------------|---------------|
| Reported conversion data quality risk | Conversions dropped suspiciously — the signal may not be trustworthy |
| Data quality flagged | The system does not trust the conversion data enough to support budget decisions |

## Claim

The system generates one claim:

> `clm_reported_conversion_data_quality_risk` (data_quality_risk): Reported conversions show a data-quality risk, so this signal should not be used alone to drive optimization decisions.

**This is a data quality risk, not a confirmed tracking failure.** The system says the conversion data looks suspicious, not that tracking is definitely broken. The user needs to investigate whether the drop is real or a data collection issue.

## Why budget change is blocked

The safe actions include `do_not_execute_budget_change`. This is crucial:

- The system sees conversions dropping, which naively might suggest reducing spend.
- But if the conversion data is unreliable, reducing spend based on bad data could waste budget.
- The system blocks budget changes and recommends checking tracking first.

This is the "safety-first" principle: when data quality is questionable, the system does not act on potentially false signals.

## Safety boundaries

- The system flags a risk, it does not confirm the cause.
- Actions are limited to investigation (check_tracking_setup, check_conversion_mapping) and a protective action (do_not_execute_budget_change).
- No real API calls to ad platforms are made.
- The LLM report layer cannot change this diagnosis or these actions.