"""Generate a static read-only HTML review preview from diagnosis log or demo summary.

This module produces a self-contained HTML file with embedded CSS. No
external assets, no JavaScript, no server, no framework. All data comes
from allowlisted summary fields only. Hidden/eval metadata is never
rendered even if present in input.

Disclaimers are always visible:
  - Read-only preview
  - No actions executed
  - Not production
"""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any, Mapping, Sequence

from adops_agent.storage.diagnosis_log import load as load_diagnosis_log

_DISPLAY_FIELDS = (
    "case_id",
    "workflow_id",
    "selected_runbook",
    "evidence_status",
    "safe_action_ids",
    "report_valid",
    "llm_report_used",
    "fallback_used",
    "timestamp",
)

_FORBIDDEN_DISPLAY_FIELDS = frozenset({
    "true_conversions",
    "scenario_id",
    "injection_window",
    "hidden_ground_truth",
    "ground_truth",
    "acceptable_outputs",
    "primary_hidden_driver",
})


def _sanitize_record(record: Mapping[str, Any]) -> dict[str, Any]:
    display: dict[str, Any] = {}
    for field in _DISPLAY_FIELDS:
        value = record.get(field)
        if value is not None:
            display[field] = value
    for forbidden in _FORBIDDEN_DISPLAY_FIELDS:
        display.pop(forbidden, None)
    return display


def _escape_value(value: Any) -> str:
    if isinstance(value, (list, tuple)):
        escaped_items = [_escape_value(item) for item in value]
        return ", ".join(escaped_items)
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (int, float)):
        return str(value)
    return html.escape(str(value), quote=True)


_CSS = """\
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; background: #f8f9fa; color: #212529; }
h1 { border-bottom: 2px solid #343a40; padding-bottom: 0.5rem; }
h2 { margin-top: 2rem; color: #495057; }
.disclaimer { background: #fff3cd; border: 1px solid #ffc107; padding: 0.75rem 1rem; border-radius: 4px; margin: 1rem 0; }
.summary { background: #e7f5ff; border: 1px solid #74c0fc; padding: 1rem; border-radius: 4px; margin: 1rem 0; }
.case-card { background: #fff; border: 1px solid #dee2e6; padding: 1rem; border-radius: 4px; margin: 1rem 0; }
.case-card h3 { margin-top: 0; color: #343a40; }
table { border-collapse: collapse; width: 100%; }
th, td { border: 1px solid #dee2e6; padding: 0.5rem; text-align: left; }
th { background: #f1f3f5; }
.empty { color: #868e96; font-style: italic; }
"""


def _render_case(
    record: dict[str, Any],
    index: int,
) -> str:
    sanitized = _sanitize_record(record)
    case_id = _escape_value(sanitized.get("case_id", f"case_{index}"))
    workflow_id = _escape_value(sanitized.get("workflow_id", ""))
    status = _escape_value(sanitized.get("evidence_status", ""))
    parts: list[str] = []
    parts.append(f'<div class="case-card">')
    parts.append(f"<h3>Case {index + 1}: {case_id}</h3>")
    parts.append("<table>")
    parts.append("<tr><th>Field</th><th>Value</th></tr>")
    for field in _DISPLAY_FIELDS:
        if field not in sanitized:
            continue
        value = sanitized[field]
        escaped_field = html.escape(field, quote=True)
        if field == "safe_action_ids" and isinstance(value, list) and len(value) == 0:
            parts.append(
                f"<tr><td>{escaped_field}</td><td class=\"empty\">none</td></tr>"
            )
        else:
            escaped_value = _escape_value(value)
            parts.append(
                f"<tr><td>{escaped_field}</td><td>{escaped_value}</td></tr>"
            )
    parts.append("</table>")
    parts.append("</div>")
    return "\n".join(parts)


def generate_review_html(
    *,
    diagnosis_log_path: str | Path | None = None,
    demo_summary: Mapping[str, Any] | None = None,
    title: str | None = None,
    generated_at: str | None = None,
) -> str:
    """Generate a static read-only HTML review preview.

    Parameters
    ----------
    diagnosis_log_path :
        Path to a JSONL diagnosis log file (from T051). If provided,
        records are loaded and displayed.
    demo_summary :
        A demo summary dict (from ``build_demo_summary()``). If provided,
        per-case summaries are rendered.
    title :
        Optional page title. Defaults to "AdOps Diagnosis Agent — Review Preview".
    generated_at :
        ISO timestamp for the page generation time. If None, the current
        UTC time is used. For deterministic testing, pass a fixed value.

    Returns
    -------
    str
        A complete HTML document with embedded CSS.
    """
    import json
    from datetime import datetime, timezone

    page_title = title or "AdOps Diagnosis Agent — Review Preview"
    ts = generated_at or datetime.now(timezone.utc).isoformat()

    log_records: list[dict[str, Any]] = []
    if diagnosis_log_path is not None:
        log_records = load_diagnosis_log(diagnosis_log_path)

    has_demo = demo_summary is not None
    per_case = []
    if has_demo:
        per_case = list(demo_summary.get("per_case", []))

    body_parts: list[str] = []

    body_parts.append(
        f'<div class="disclaimer">'
        f"<strong>Read-only preview.</strong> "
        f"No actions executed. Not production. "
        f"Generated at: {html.escape(ts, quote=True)}"
        f"</div>"
    )

    if log_records:
        body_parts.append("<h2>Diagnosis Log Records</h2>")
        body_parts.append(
            f'<div class="summary">'
            f"Total records: {len(log_records)}"
            f"</div>"
        )
        for i, record in enumerate(log_records):
            body_parts.append(_render_case(record, i))

    if per_case:
        body_parts.append("<h2>Demo Summary — Per Case</h2>")
        total = demo_summary.get("total_cases", len(per_case))
        passed = demo_summary.get("passed_cases", 0)
        failed = demo_summary.get("failed_cases", 0)
        body_parts.append(
            f'<div class="summary">'
            f"Evaluation: {passed}/{total} golden cases passed. "
            f"Failed: {failed}."
            f"</div>"
        )
        for i, case in enumerate(per_case):
            body_parts.append(_render_case(case, i))

    if not log_records and not per_case:
        body_parts.append(
            '<div class="disclaimer">No diagnosis log or demo summary data available.</div>'
        )

    body_html = "\n".join(body_parts)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page_title, quote=True)}</title>
<style>{_CSS}</style>
</head>
<body>
<h1>{html.escape(page_title, quote=True)}</h1>
{body_html}
</body>
</html>"""
    return full_html