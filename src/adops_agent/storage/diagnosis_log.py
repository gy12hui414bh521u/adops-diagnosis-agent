"""Lightweight diagnosis log — JSONL persistence for workflow diagnosis summaries."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

_FORBIDDEN_FIELDS = frozenset({
    "true_conversions",
    "scenario_id",
    "injection_window",
    "acceptable_outputs",
    "primary_hidden_driver",
    "ground_truth",
})

_ALLOWED_SUMMARY_FIELDS = frozenset({
    "workflow_id",
    "timestamp",
    "selected_runbook",
    "evidence_status",
    "safe_action_ids",
    "report_valid",
    "fallback_used",
    "llm_report_used",
    "case_id",
    "data_tier",
})


def _extract_safe_action_ids(
    safe_actions: Sequence[Mapping[str, Any]],
) -> list[str]:
    ids = []
    for action in safe_actions:
        if isinstance(action, Mapping):
            aid = action.get("action_id")
            if isinstance(aid, str):
                ids.append(aid)
    return ids


def _extract_report_valid(
    result: Mapping[str, Any],
) -> bool:
    verifier = result.get("report_verifier_result")
    if isinstance(verifier, Mapping):
        return bool(verifier.get("valid", False))
    report = result.get("report")
    if isinstance(report, Mapping):
        return bool(report.get("report_valid", False))
    return False


def _derive_workflow_id(
    result: Mapping[str, Any],
    timestamp: str,
) -> str:
    wid = result.get("workflow_id")
    if isinstance(wid, str) and wid.strip():
        return wid.strip()
    import hashlib
    raw = f"{timestamp}"
    runbook = result.get("selected_runbook")
    if isinstance(runbook, str):
        raw = f"{raw}:{runbook}"
    status = result.get("evidence_status")
    if isinstance(status, str):
        raw = f"{raw}:{status}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def sanitize_record(
    result: Mapping[str, Any],
    *,
    timestamp: str | None = None,
) -> dict[str, Any]:
    """Construct an allowlisted diagnosis summary from a workflow result.

    Only fields in _ALLOWED_SUMMARY_FIELDS are included. Hidden/eval
    metadata (_FORBIDDEN_FIELDS) is never written, even if present in
    the input.
    """
    ts = timestamp or datetime.now(timezone.utc).isoformat()
    safe_action_ids = _extract_safe_action_ids(
        result.get("safe_actions", []),
    )
    report_valid = _extract_report_valid(result)

    record: dict[str, Any] = {
        "workflow_id": _derive_workflow_id(result, ts),
        "timestamp": ts,
        "selected_runbook": result.get("selected_runbook"),
        "evidence_status": result.get("evidence_status"),
        "safe_action_ids": safe_action_ids,
        "report_valid": report_valid,
    }

    for field in ("fallback_used", "llm_report_used", "case_id", "data_tier"):
        value = result.get(field)
        if value is not None:
            record[field] = value

    for forbidden in _FORBIDDEN_FIELDS:
        record.pop(forbidden, None)

    return record


def save(
    result: Mapping[str, Any],
    *,
    path: Path | str,
    timestamp: str | None = None,
) -> Path:
    """Append one sanitized diagnosis summary to a JSONL file.

    Creates the file if it does not exist. Appends if it does.
    Does not overwrite existing entries.
    """
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    record = sanitize_record(result, timestamp=timestamp)
    line = json.dumps(record, sort_keys=True, ensure_ascii=False)
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return file_path


def load(
    path: Path | str,
    *,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Read diagnosis log records from a JSONL file.

    Returns records in file order (oldest first).
    If limit is given, returns the most recent N records
    (i.e. the last N lines of the file), still in file order
    (oldest-first within that selection).

    Raises ValueError on malformed JSONL lines.
    Returns [] for missing or empty files.
    """
    file_path = Path(path)
    if not file_path.exists():
        return []
    lines = file_path.read_text(encoding="utf-8").splitlines()
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            record = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"malformed JSONL at line {line_number} in {file_path}: {exc}"
            ) from exc
        if not isinstance(record, dict):
            raise ValueError(
                f"malformed JSONL at line {line_number} in {file_path}: "
                f"expected object, got {type(record).__name__}"
            )
        records.append(record)
    if limit is not None:
        if not isinstance(limit, int) or limit < 0:
            raise ValueError(f"limit must be a non-negative integer, got {limit}")
        if limit == 0:
            return []
        return records[-limit:]
    return records