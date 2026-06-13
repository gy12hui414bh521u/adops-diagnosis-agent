"""Field contracts for the daily advertising metrics table."""

DIMENSION_FIELDS = (
    "date",
    "campaign_id",
    "ad_group_id",
    "ad_id",
    "creative_id",
    "audience_segment",
    "device",
    "geo",
    "placement",
    "landing_page",
)

OBSERVATION_FIELDS = (
    "tracking_health",
    "impressions",
    "clicks",
    "cost",
    "reported_conversions",
    "revenue",
    "frequency",
)

DERIVED_METRIC_FIELDS = (
    "ctr",
    "cpc",
    "cvr",
    "cpa",
    "roas",
)

EVAL_ONLY_FIELDS = ("true_conversions",)

CANONICAL_FIELDS = (
    "date",
    "campaign_id",
    "ad_group_id",
    "ad_id",
    "creative_id",
    "audience_segment",
    "device",
    "geo",
    "placement",
    "landing_page",
    "tracking_health",
    "impressions",
    "clicks",
    "cost",
    "true_conversions",
    "reported_conversions",
    "revenue",
    "frequency",
    "ctr",
    "cpc",
    "cvr",
    "cpa",
    "roas",
)

RUNTIME_FIELDS = tuple(
    field for field in CANONICAL_FIELDS if field not in EVAL_ONLY_FIELDS
)
EVAL_FIELDS = CANONICAL_FIELDS


def validate_fields(
    fields: list[str] | tuple[str, ...] | set[str],
    *,
    mode: str = "runtime",
    strict: bool = False,
) -> None:
    """Validate field names for a runtime-visible or evaluation table."""
    if mode not in {"runtime", "eval"}:
        raise ValueError("mode must be 'runtime' or 'eval'")

    provided = set(fields)
    required = set(RUNTIME_FIELDS if mode == "runtime" else EVAL_FIELDS)
    missing = required - provided
    if missing:
        raise ValueError(f"missing required fields: {', '.join(sorted(missing))}")

    if mode == "runtime":
        leaked = provided.intersection(EVAL_ONLY_FIELDS)
        if leaked:
            raise ValueError(
                "runtime fields must not include eval-only fields: "
                f"{', '.join(sorted(leaked))}"
            )

    if strict:
        allowed = set(RUNTIME_FIELDS if mode == "runtime" else EVAL_FIELDS)
        unknown = provided - allowed
        if unknown:
            raise ValueError(f"unknown fields: {', '.join(sorted(unknown))}")
