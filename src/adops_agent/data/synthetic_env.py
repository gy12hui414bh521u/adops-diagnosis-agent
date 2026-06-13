"""Minimal clean synthetic daily advertising metrics generator."""

from datetime import date, timedelta
import random

from .metrics_table import build_runtime_metrics_row


def generate_clean_daily_metrics(
    *,
    campaign_count: int = 1,
    days: int = 7,
    start_date: date = date(2026, 1, 1),
    seed: int = 0,
) -> list[dict[str, object]]:
    """Generate reproducible clean runtime metrics for campaign-day pairs."""
    if campaign_count < 1:
        raise ValueError("campaign_count must be at least 1")
    if days < 1:
        raise ValueError("days must be at least 1")

    random_generator = random.Random(seed)
    rows: list[dict[str, object]] = []

    for campaign_index in range(campaign_count):
        campaign_number = campaign_index + 1
        for day_offset in range(days):
            impressions = random_generator.randint(900, 1_100)
            clicks = round(impressions * random_generator.uniform(0.04, 0.06))
            reported_conversions = round(
                clicks * random_generator.uniform(0.08, 0.12)
            )
            cost = round(clicks * random_generator.uniform(0.8, 1.2), 2)
            revenue = round(
                reported_conversions * random_generator.uniform(18.0, 22.0),
                2,
            )

            row = {
                "date": (start_date + timedelta(days=day_offset)).isoformat(),
                "campaign_id": f"campaign_{campaign_number:03d}",
                "ad_group_id": f"ad_group_{campaign_number:03d}",
                "ad_id": f"ad_{campaign_number:03d}",
                "creative_id": f"creative_{campaign_number:03d}",
                "audience_segment": "general",
                "device": "all",
                "geo": "US",
                "placement": "feed",
                "landing_page": "/synthetic-clean",
                "tracking_health": "healthy",
                "impressions": impressions,
                "clicks": clicks,
                "cost": cost,
                "reported_conversions": reported_conversions,
                "revenue": revenue,
                "frequency": round(
                    random_generator.uniform(1.1, 1.5),
                    2,
                ),
                "ctr": clicks / impressions,
                "cpc": cost / clicks,
                "cvr": reported_conversions / clicks,
                "cpa": cost / reported_conversions,
                "roas": revenue / cost,
            }
            rows.append(build_runtime_metrics_row(row))

    return rows
