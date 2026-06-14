"""Deterministic global reliability scoring for runtime evidence."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import yaml


RELIABILITY_ORDER = {"low": 0, "medium": 1, "high": 2}
DEFAULT_RULES_PATH = (
    Path(__file__).resolve().parents[3] / "configs" / "evidence_rules.yaml"
)


def _load_rules(rules_path: str | Path | None) -> dict[str, Any]:
    path = Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH
    try:
        loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError):
        return {}
    return loaded if isinstance(loaded, dict) else {}


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _find_metric_evidence(
    metric_evidence: Sequence[Mapping[str, Any]],
    thresholds: Mapping[str, Any],
) -> Mapping[str, Any] | None:
    by_metric = {}
    for record in metric_evidence:
        metric = record.get("metric")
        if isinstance(metric, str) and metric not in by_metric:
            by_metric[metric] = record

    for metric in ("cpa", "cvr", "ctr", "roas"):
        if metric in thresholds and metric in by_metric:
            return by_metric[metric]
    return None


def _sample_is_sufficient(
    record: Mapping[str, Any],
    thresholds: Mapping[str, Any],
) -> bool | None:
    metric = record.get("metric")
    metric_thresholds = thresholds.get(metric)
    sample_size = record.get("sample_size")
    if (
        not isinstance(metric, str)
        or not isinstance(metric_thresholds, Mapping)
        or not isinstance(sample_size, Mapping)
    ):
        return None

    for window in ("baseline", "current"):
        values = sample_size.get(window)
        if not isinstance(values, Mapping):
            return None
        for field, minimum in metric_thresholds.items():
            value = values.get(field)
            if (
                not _is_number(value)
                or not _is_number(minimum)
                or value < 0
                or minimum < 0
            ):
                return None
            if value < minimum:
                return False
    return True


def _evidence_ids(
    records: Sequence[Mapping[str, Any] | None],
) -> list[str]:
    evidence_ids = []
    for record in records:
        if record is None:
            continue
        evidence_id = record.get("evidence_id")
        if (
            isinstance(evidence_id, str)
            and evidence_id not in evidence_ids
        ):
            evidence_ids.append(evidence_id)
    return evidence_ids


def _lower_reliability(current: str, candidate: str) -> str:
    if candidate not in RELIABILITY_ORDER:
        return "low"
    return (
        candidate
        if RELIABILITY_ORDER[candidate] < RELIABILITY_ORDER[current]
        else current
    )


def _low_result(
    reason_code: str,
    supporting_evidence_ids: list[str],
) -> dict[str, Any]:
    return {
        "evidence_id": "ev_reliability_low",
        "source_tool": "reliability_scorer",
        "reliability": "low",
        "reason_codes": [reason_code],
        "supporting_evidence_ids": supporting_evidence_ids,
    }


def score_reliability(
    metric_evidence: Sequence[Mapping[str, Any]],
    data_quality_evidence: Mapping[str, Any],
    segment_evidence: Mapping[str, Any] | None = None,
    *,
    rules_path: str | Path | None = None,
) -> dict[str, Any]:
    """Score global evidence reliability without policy decisions."""
    supporting_ids = _evidence_ids(
        [*metric_evidence, data_quality_evidence, segment_evidence]
    )
    rules = _load_rules(rules_path)
    thresholds = rules.get("metric_sample_thresholds")
    quality_rules = rules.get("data_quality_reliability")
    reason_config = rules.get("reason_codes")
    if (
        not isinstance(thresholds, Mapping)
        or not isinstance(quality_rules, Mapping)
        or not isinstance(reason_config, Mapping)
    ):
        return _low_result("malformed_evidence", supporting_ids)

    metric_record = _find_metric_evidence(metric_evidence, thresholds)
    if metric_record is None:
        return _low_result(
            str(reason_config.get("malformed_evidence", "malformed_evidence")),
            supporting_ids,
        )

    sample_sufficient = _sample_is_sufficient(metric_record, thresholds)
    quality_status = data_quality_evidence.get("data_quality_status")
    quality_reliability = quality_rules.get(quality_status)
    if (
        sample_sufficient is None
        or not isinstance(quality_status, str)
        or quality_reliability not in RELIABILITY_ORDER
    ):
        return _low_result(
            str(reason_config.get("malformed_evidence", "malformed_evidence")),
            supporting_ids,
        )

    reliability = "high"
    reason_codes = []
    if sample_sufficient:
        reason_codes.append(
            str(reason_config.get("sample_sufficient", "sample_sufficient"))
        )
    else:
        reliability = "low"
        reason_codes.append(
            str(
                reason_config.get(
                    "sample_insufficient",
                    "sample_insufficient",
                )
            )
        )

    reliability = _lower_reliability(reliability, quality_reliability)
    quality_reason_key = {
        "normal": "data_quality_normal",
        "insufficient_signal": "data_quality_insufficient",
        "suspicious": "data_quality_suspicious",
    }.get(quality_status)
    if quality_reason_key is None:
        return _low_result(
            str(reason_config.get("malformed_evidence", "malformed_evidence")),
            supporting_ids,
        )
    reason_codes.append(
        str(reason_config.get(quality_reason_key, quality_reason_key))
    )

    if (
        segment_evidence is not None
        and segment_evidence.get("localization_status") == "LOCALIZED"
        and quality_status == "suspicious"
    ):
        reliability = "low"
        reason_codes.append(
            str(reason_config.get("tool_conflict", "tool_conflict"))
        )

    return {
        "evidence_id": f"ev_reliability_{reliability}",
        "source_tool": "reliability_scorer",
        "reliability": reliability,
        "reason_codes": reason_codes,
        "supporting_evidence_ids": supporting_ids,
    }
