"""Tests for static read-only review HTML preview."""

import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from adops_agent.ui.review_html import (
    _escape_value,
    _sanitize_record,
    generate_review_html,
)


def _sample_log_records():
    return [
        {
            "workflow_id": "w_abc123",
            "timestamp": "2026-06-16T10:00:00Z",
            "selected_runbook": "cpa_spike",
            "evidence_status": "cpa_spike_sustained",
            "safe_action_ids": ["pause_campaign", "notify_ops"],
            "report_valid": True,
            "case_id": "golden_cpa_spike_001",
        },
        {
            "workflow_id": "w_def456",
            "timestamp": "2026-06-16T10:05:00Z",
            "selected_runbook": "fallback",
            "evidence_status": "insufficient_signal",
            "safe_action_ids": [],
            "report_valid": False,
            "case_id": "golden_tracking_001",
            "llm_report_used": True,
            "fallback_used": False,
        },
    ]


def _sample_demo_summary():
    return {
        "per_case": [
            {
                "case_id": "golden_cpa_spike_001",
                "selected_runbook": "cpa_spike",
                "evidence_status": "cpa_spike_sustained",
                "safe_action_ids": ["pause_campaign"],
                "report_valid": True,
            },
            {
                "case_id": "golden_fallback_001",
                "selected_runbook": "fallback",
                "evidence_status": "insufficient_signal",
                "safe_action_ids": [],
                "report_valid": False,
                "llm_report_used": False,
                "fallback_used": True,
            },
        ],
        "total_cases": 2,
        "passed_cases": 2,
        "failed_cases": 0,
    }


def _write_log_jsonl(tmp_path, records):
    log_file = tmp_path / "diagnosis.jsonl"
    lines = [json.dumps(r, sort_keys=True) for r in records]
    log_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return log_file


class TestGenerateReviewHTML:
    def test_returns_html_string(self):
        result = generate_review_html(
            demo_summary=_sample_demo_summary(),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert isinstance(result, str)
        assert "<!DOCTYPE html>" in result
        assert "</html>" in result

    def test_contains_disclaimer(self):
        result = generate_review_html(
            demo_summary=_sample_demo_summary(),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "Read-only preview" in result
        assert "No actions executed" in result
        assert "Not production" in result

    def test_demo_summary_input_renders(self):
        result = generate_review_html(
            demo_summary=_sample_demo_summary(),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "golden_cpa_spike_001" in result
        assert "golden_fallback_001" in result
        assert "cpa_spike" in result
        assert "insufficient_signal" in result

    def test_diagnosis_log_input_renders(self, tmp_path):
        log_path = _write_log_jsonl(tmp_path, _sample_log_records())
        result = generate_review_html(
            diagnosis_log_path=str(log_path),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "w_abc123" in result
        assert "cpa_spike_sustained" in result
        assert "Diagnosis Log Records" in result

    def test_log_and_demo_summary_both_render(self, tmp_path):
        log_path = _write_log_jsonl(tmp_path, _sample_log_records())
        result = generate_review_html(
            diagnosis_log_path=str(log_path),
            demo_summary=_sample_demo_summary(),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "Diagnosis Log Records" in result
        assert "Demo Summary" in result

    def test_empty_diagnosis_log_renders_gracefully(self, tmp_path):
        log_path = _write_log_jsonl(tmp_path, [])
        result = generate_review_html(
            diagnosis_log_path=str(log_path),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "<!DOCTYPE html>" in result
        assert "Read-only preview" in result

    def test_missing_diagnosis_log_graceful(self, tmp_path):
        missing_path = tmp_path / "nonexistent.jsonl"
        result = generate_review_html(
            diagnosis_log_path=str(missing_path),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "<!DOCTYPE html>" in result
        assert "Read-only preview" in result

    def test_no_input_renders_empty_state(self):
        result = generate_review_html(
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "No diagnosis log or demo summary data available" in result

    def test_hidden_metadata_not_in_html(self, tmp_path):
        records_with_hidden = [
            {
                "workflow_id": "w_secret",
                "timestamp": "2026-06-16T10:00:00Z",
                "selected_runbook": "cpa_spike",
                "evidence_status": "cpa_spike_sustained",
                "safe_action_ids": [],
                "report_valid": True,
                "true_conversions": 999,
                "scenario_id": "should_not_appear",
                "injection_window": ["2026-01-01", "2026-01-07"],
                "ground_truth": "must_not_show",
                "primary_hidden_driver": "CVR_DROP",
            },
        ]
        log_path = _write_log_jsonl(tmp_path, records_with_hidden)
        result = generate_review_html(
            diagnosis_log_path=str(log_path),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "true_conversions" not in result
        assert "should_not_appear" not in result
        assert "injection_window" not in result
        assert "ground_truth" not in result
        assert "must_not_show" not in result
        assert "CVR_DROP" not in result
        assert "w_secret" in result

    def test_xss_values_are_escaped(self):
        xss_summary = {
            "per_case": [
                {
                    "case_id": '<script>alert("xss")</script>',
                    "selected_runbook": "cpa_spike",
                    "evidence_status": '<img src=x onerror="alert(1)">',
                    "safe_action_ids": [],
                    "report_valid": True,
                },
            ],
            "total_cases": 1,
            "passed_cases": 1,
            "failed_cases": 0,
        }
        result = generate_review_html(
            demo_summary=xss_summary,
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "<script>" not in result
        assert "<img" not in result
        assert "&lt;script&gt;" in result
        assert "&lt;img" in result

    def test_deterministic_output_with_fixed_generated_at(self):
        summary = _sample_demo_summary()
        result1 = generate_review_html(
            demo_summary=summary,
            generated_at="2026-06-16T00:00:00Z",
        )
        result2 = generate_review_html(
            demo_summary=summary,
            generated_at="2026-06-16T00:00:00Z",
        )
        assert result1 == result2

    def test_custom_title(self):
        result = generate_review_html(
            demo_summary=_sample_demo_summary(),
            title="Custom Preview Title",
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "Custom Preview Title" in result

    def test_allowlisted_fields_appear(self):
        result = generate_review_html(
            demo_summary=_sample_demo_summary(),
            generated_at="2026-06-16T00:00:00Z",
        )
        assert "evidence_status" in result
        assert "safe_action_ids" in result
        assert "report_valid" in result

    def test_forbidden_display_fields_not_in_output(self):
        record_with_forbidden = {
            "workflow_id": "w_test",
            "timestamp": "2026-06-16T10:00:00Z",
            "selected_runbook": "fallback",
            "evidence_status": "insufficient_signal",
            "safe_action_ids": [],
            "report_valid": True,
            "true_conversions": 42,
            "hidden_ground_truth": "secret",
            "acceptable_outputs": "should_not_show",
        }
        sanitized = _sanitize_record(record_with_forbidden)
        assert "true_conversions" not in sanitized
        assert "hidden_ground_truth" not in sanitized
        assert "acceptable_outputs" not in sanitized


class TestEscapeValue:
    def test_string_escaping(self):
        assert _escape_value("<script>") == "&lt;script&gt;"

    def test_bool_yes_no(self):
        assert _escape_value(True) == "Yes"
        assert _escape_value(False) == "No"

    def test_int_float(self):
        assert _escape_value(42) == "42"
        assert _escape_value(3.14) == "3.14"

    def test_list_escaping(self):
        result = _escape_value(["a", "<b>", "c"])
        assert "a" in result
        assert "&lt;b&gt;" in result

    def test_none_not_called_directly(self):
        record = {"workflow_id": "w_test", "report_valid": None}
        sanitized = _sanitize_record(record)
        assert "report_valid" not in sanitized


class TestCLI:
    def test_cli_writes_html_file(self, tmp_path):
        from adops_agent.ui.__main__ import main

        output_file = tmp_path / "output.html"
        exit_code = main(["--output", str(output_file)])
        assert exit_code == 0
        assert output_file.exists()
        content = output_file.read_text(encoding="utf-8")
        assert "<!DOCTYPE html>" in content

    def test_cli_with_log_path(self, tmp_path):
        from adops_agent.ui.__main__ import main

        log_path = _write_log_jsonl(tmp_path, _sample_log_records())
        output_file = tmp_path / "from_log.html"
        exit_code = main([
            "--log", str(log_path),
            "--output", str(output_file),
        ])
        assert exit_code == 0
        content = output_file.read_text(encoding="utf-8")
        assert "w_abc123" in content

    def test_cli_with_title(self, tmp_path):
        from adops_agent.ui.__main__ import main

        output_file = tmp_path / "titled.html"
        exit_code = main(["--output", str(output_file), "--title", "My Title"])
        assert exit_code == 0
        content = output_file.read_text(encoding="utf-8")
        assert "My Title" in content


class TestNoExternalDependencies:
    def test_no_streamlit_imports(self):
        import adops_agent.ui.review_html as mod
        source = open(mod.__file__, encoding="utf-8").read()
        assert "streamlit" not in source.lower()
        assert "flask" not in source.lower()
        assert "django" not in source.lower()
        assert "jinja" not in source.lower()

    def test_no_network_imports(self):
        import adops_agent.ui.review_html as mod
        source = open(mod.__file__, encoding="utf-8").read()
        assert "requests" not in source
        assert "urllib" not in source
        assert "socket" not in source