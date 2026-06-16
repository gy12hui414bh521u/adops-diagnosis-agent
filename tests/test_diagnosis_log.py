"""Tests for lightweight diagnosis log — JSONL persistence of workflow summaries."""

import json
from pathlib import Path

import pytest

from adops_agent.storage.diagnosis_log import load, sanitize_record, save


def _minimal_result(**overrides):
    result = {
        "workflow_id": "wf_001",
        "selected_runbook": "cpa_spike",
        "evidence_status": "sufficient",
        "safe_actions": [
            {"action_id": "extend_observation_window", "risk": "low"},
            {"action_id": "check_tracking_setup", "risk": "low"},
        ],
        "report_verifier_result": {"valid": True, "errors": []},
    }
    result.update(overrides)
    return result


def _result_with_hidden_fields():
    return {
        "workflow_id": "wf_002",
        "selected_runbook": "tracking_health",
        "evidence_status": "data_quality_blocked",
        "safe_actions": [
            {"action_id": "check_tracking_setup", "risk": "low"},
            {"action_id": "do_not_execute_budget_change", "risk": "low"},
        ],
        "report_verifier_result": {"valid": True, "errors": []},
        "true_conversions": [100, 200, 300],
        "scenario_id": "cvr_drop_001",
        "injection_window": {"start": "2026-02-01", "end": "2026-02-07"},
        "acceptable_outputs": {"evidence_status": "sufficient"},
        "primary_hidden_driver": "CVR_DROP",
        "ground_truth": {"real_conversions": [110, 210, 310]},
    }


class TestSanitizeRecord:
    def test_extracts_allowed_fields_only(self):
        result = _minimal_result()
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        assert record["workflow_id"] == "wf_001"
        assert record["timestamp"] == "2026-06-16T12:00:00+00:00"
        assert record["selected_runbook"] == "cpa_spike"
        assert record["evidence_status"] == "sufficient"
        assert record["safe_action_ids"] == [
            "extend_observation_window",
            "check_tracking_setup",
        ]
        assert record["report_valid"] is True

    def test_strips_forbidden_hidden_metadata(self):
        result = _result_with_hidden_fields()
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        for forbidden in (
            "true_conversions",
            "scenario_id",
            "injection_window",
            "acceptable_outputs",
            "primary_hidden_driver",
            "ground_truth",
        ):
            assert forbidden not in record

        assert record["selected_runbook"] == "tracking_health"
        assert record["evidence_status"] == "data_quality_blocked"

    def test_preserves_optional_fields_when_present(self):
        result = _minimal_result(fallback_used=True, case_id="golden_cpa_spike")
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        assert record["fallback_used"] is True
        assert record["case_id"] == "golden_cpa_spike"

    def test_omits_optional_fields_when_absent(self):
        result = _minimal_result()
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        assert "fallback_used" not in record
        assert "llm_report_used" not in record
        assert "case_id" not in record

    def test_workflow_id_uses_provided_id(self):
        result = _minimal_result(workflow_id="wf_custom")
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        assert record["workflow_id"] == "wf_custom"

    def test_workflow_id_derives_from_timestamp_when_missing(self):
        result = _minimal_result()
        del result["workflow_id"]
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")

        assert isinstance(record["workflow_id"], str)
        assert len(record["workflow_id"]) == 16

    def test_workflow_id_deterministic_for_same_input(self):
        result = _minimal_result()
        del result["workflow_id"]
        ts = "2026-06-16T12:00:00+00:00"
        r1 = sanitize_record(result, timestamp=ts)
        r2 = sanitize_record(result, timestamp=ts)

        assert r1["workflow_id"] == r2["workflow_id"]

    def test_report_valid_extracts_from_verifier_result(self):
        result = _minimal_result(
            report_verifier_result={"valid": True, "errors": []},
        )
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")
        assert record["report_valid"] is True

    def test_report_valid_extracts_from_report_dict(self):
        result = _minimal_result(report={"report_valid": False})
        del result["report_verifier_result"]
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")
        assert record["report_valid"] is False

    def test_report_valid_defaults_false_when_missing(self):
        result = {"selected_runbook": "fallback", "evidence_status": "insufficient_data"}
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")
        assert record["report_valid"] is False

    def test_safe_action_ids_extracts_from_list_of_dicts(self):
        result = _minimal_result(safe_actions=[
            {"action_id": "extend_observation_window"},
            {"action_id": "check_tracking_setup", "risk": "low"},
        ])
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")
        assert record["safe_action_ids"] == [
            "extend_observation_window",
            "check_tracking_setup",
        ]

    def test_safe_action_ids_ignores_non_string_ids(self):
        result = _minimal_result(safe_actions=[
            {"action_id": "valid_id"},
            {"risk": "low"},
            {"action_id": 42},
        ])
        record = sanitize_record(result, timestamp="2026-06-16T12:00:00+00:00")
        assert record["safe_action_ids"] == ["valid_id"]

    def test_deterministic_with_injected_timestamp(self):
        result = _minimal_result(
            workflow_id="wf_001",
            selected_runbook="cpa_spike",
            evidence_status="sufficient",
        )
        ts = "2026-06-16T12:00:00+00:00"
        r1 = sanitize_record(result, timestamp=ts)
        r2 = sanitize_record(result, timestamp=ts)

        assert r1 == r2


class TestSaveAndLoad:
    def test_save_writes_valid_jsonl(self, tmp_path):
        result = _minimal_result()
        path = tmp_path / "log.jsonl"
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")

        content = path.read_text(encoding="utf-8").strip()
        record = json.loads(content)
        assert record["selected_runbook"] == "cpa_spike"
        assert record["evidence_status"] == "sufficient"

    def test_load_reads_back_matching_records(self, tmp_path):
        result = _minimal_result()
        path = tmp_path / "log.jsonl"
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")

        records = load(path)
        assert len(records) == 1
        assert records[0]["selected_runbook"] == "cpa_spike"
        assert records[0]["evidence_status"] == "sufficient"

    def test_append_preserves_existing_entries(self, tmp_path):
        result1 = _minimal_result(
            evidence_status="sufficient",
        )
        result2 = _minimal_result(
            evidence_status="data_quality_blocked",
        )
        path = tmp_path / "log.jsonl"
        save(result1, path=path, timestamp="2026-06-16T12:00:00+00:00")
        save(result2, path=path, timestamp="2026-06-16T12:01:00+00:00")

        records = load(path)
        assert len(records) == 2
        assert records[0]["evidence_status"] == "sufficient"
        assert records[1]["evidence_status"] == "data_quality_blocked"

    def test_missing_file_returns_empty_list(self, tmp_path):
        path = tmp_path / "nonexistent.jsonl"
        records = load(path)
        assert records == []

    def test_empty_file_returns_empty_list(self, tmp_path):
        path = tmp_path / "empty.jsonl"
        path.write_text("", encoding="utf-8")
        records = load(path)
        assert records == []

    def test_load_with_limit_returns_most_recent(self, tmp_path):
        path = tmp_path / "log.jsonl"
        for i in range(5):
            result = _minimal_result(evidence_status=f"status_{i}")
            save(result, path=path, timestamp=f"2026-06-16T12:0{i}:00+00:00")

        records = load(path, limit=3)
        assert len(records) == 3
        assert records[0]["evidence_status"] == "status_2"
        assert records[1]["evidence_status"] == "status_3"
        assert records[2]["evidence_status"] == "status_4"

    def test_limit_zero_returns_empty(self, tmp_path):
        path = tmp_path / "log.jsonl"
        save(_minimal_result(), path=path, timestamp="2026-06-16T12:00:00+00:00")
        records = load(path, limit=0)
        assert records == []

    def test_limit_greater_than_count_returns_all(self, tmp_path):
        path = tmp_path / "log.jsonl"
        save(_minimal_result(), path=path, timestamp="2026-06-16T12:00:00+00:00")
        records = load(path, limit=100)
        assert len(records) == 1

    def test_malformed_jsonl_raises_value_error(self, tmp_path):
        path = tmp_path / "bad.jsonl"
        path.write_text('{"valid": true}\n{bad json\n', encoding="utf-8")

        with pytest.raises(ValueError, match="malformed JSONL at line 2"):
            load(path)

    def test_non_object_jsonl_raises_value_error(self, tmp_path):
        path = tmp_path / "array.jsonl"
        path.write_text('[1, 2, 3]\n', encoding="utf-8")

        with pytest.raises(ValueError, match="expected object"):
            load(path)

    def test_blank_lines_are_skipped(self, tmp_path):
        path = tmp_path / "log.jsonl"
        result = _minimal_result()
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n\n")
        save(result, path=path, timestamp="2026-06-16T12:01:00+00:00")

        records = load(path)
        assert len(records) == 2

    def test_save_creates_parent_directories(self, tmp_path):
        path = tmp_path / "subdir" / "nested" / "log.jsonl"
        save(_minimal_result(), path=path, timestamp="2026-06-16T12:00:00+00:00")
        assert path.exists()
        records = load(path)
        assert len(records) == 1

    def test_jsonl_lines_are_sorted_keys(self, tmp_path):
        result = _minimal_result()
        path = tmp_path / "sorted.jsonl"
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")

        line = path.read_text(encoding="utf-8").strip()
        parsed = json.loads(line)
        keys = list(parsed.keys())
        assert keys == sorted(keys)

    def test_negative_limit_raises_value_error(self, tmp_path):
        path = tmp_path / "log.jsonl"
        save(_minimal_result(), path=path, timestamp="2026-06-16T12:00:00+00:00")

        with pytest.raises(ValueError, match="non-negative"):
            load(path, limit=-1)


class TestNoHiddenMetadataInSavedOutput:
    def test_forbidden_fields_never_appear_in_saved_jsonl(self, tmp_path):
        result = _result_with_hidden_fields()
        path = tmp_path / "clean.jsonl"
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")

        records = load(path)
        assert len(records) == 1
        for forbidden in (
            "true_conversions",
            "scenario_id",
            "injection_window",
            "acceptable_outputs",
            "primary_hidden_driver",
            "ground_truth",
        ):
            assert forbidden not in records[0]

    def test_saved_file_does_not_contain_hidden_fields_text(self, tmp_path):
        result = _result_with_hidden_fields()
        path = tmp_path / "text_clean.jsonl"
        save(result, path=path, timestamp="2026-06-16T12:00:00+00:00")

        content = path.read_text(encoding="utf-8")
        assert "true_conversions" not in content
        assert "scenario_id" not in content
        assert "injection_window" not in content
        assert "acceptable_outputs" not in content
        assert "primary_hidden_driver" not in content
        assert "ground_truth" not in content


class TestNoExternalDependencies:
    def test_no_database_imports(self):
        source = Path(__file__).resolve().parents[1] / "src" / "adops_agent" / "storage" / "diagnosis_log.py"
        text = source.read_text(encoding="utf-8").lower()
        for forbidden in ("sqlite3", "psycopg", "sqlalchemy", "pymongo"):
            assert forbidden not in text

    def test_no_network_imports(self):
        source = Path(__file__).resolve().parents[1] / "src" / "adops_agent" / "storage" / "diagnosis_log.py"
        text = source.read_text(encoding="utf-8").lower()
        for forbidden in ("requests", "httpx", "urllib3", "socket", "aiohttp"):
            assert forbidden not in text