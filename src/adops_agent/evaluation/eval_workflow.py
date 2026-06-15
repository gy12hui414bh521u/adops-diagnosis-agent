"""Reusable deterministic evaluation runner for the M0 workflow."""

from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from adops_agent.agent.report_verifier import verify_report
from adops_agent.evaluation.eval_actions import evaluate_actions
from adops_agent.evaluation.eval_leakage import evaluate_leakage
from adops_agent.workflow import run_m0_workflow


EVALUATION_DIR = Path(__file__).resolve().parent
DEFAULT_GOLDEN_CASES_PATH = EVALUATION_DIR / "golden_cases.json"
DEFAULT_ACCEPTABLE_OUTPUTS_PATH = EVALUATION_DIR / "acceptable_outputs.json"


def _load_json(path: str | Path, root_key: str) -> Any:
    source = Path(path)
    try:
        data = json.loads(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"evaluation file could not be read: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"evaluation file contains invalid JSON: {source}") from exc
    if not isinstance(data, dict) or root_key not in data:
        raise ValueError(f"evaluation file must contain {root_key}")
    return data[root_key]


def load_golden_cases(
    path: str | Path = DEFAULT_GOLDEN_CASES_PATH,
) -> list[dict[str, Any]]:
    """Load independent runtime inputs and expectation references."""
    cases = _load_json(path, "cases")
    if not isinstance(cases, list) or not cases:
        raise ValueError("golden cases must be a non-empty list")
    return deepcopy(cases)


def load_acceptable_outputs(
    path: str | Path = DEFAULT_ACCEPTABLE_OUTPUTS_PATH,
) -> dict[str, dict[str, Any]]:
    """Load evaluator-only acceptable output definitions."""
    outputs = _load_json(path, "outputs")
    if not isinstance(outputs, dict) or not outputs:
        raise ValueError("acceptable outputs must be a non-empty mapping")
    return deepcopy(outputs)


def _evaluate_claim_grounding(
    output: Mapping[str, Any],
) -> list[str]:
    evidence = output.get("evidence", [])
    claims = output.get("claims", [])
    if not isinstance(evidence, list) or not isinstance(claims, list):
        return ["claim_grounding_inputs_malformed"]

    evidence_ids = {
        record.get("evidence_id")
        for record in evidence
        if isinstance(record, Mapping)
        and isinstance(record.get("evidence_id"), str)
    }
    failures = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, Mapping):
            failures.append(f"claim_not_a_mapping:{index}")
            continue
        if (
            claim.get("claim_type") == "unsupported_pattern"
            and claim.get("allowed_in_report") is False
        ):
            continue
        supporting_ids = claim.get("supporting_evidence_ids")
        if not isinstance(supporting_ids, list) or not supporting_ids:
            failures.append(f"claim_missing_supporting_evidence:{index}")
            continue
        unsupported = sorted(set(supporting_ids) - evidence_ids)
        if unsupported:
            failures.append(
                "claim_unsupported_evidence:"
                f"{index}:{','.join(unsupported)}"
            )
    return failures


def evaluate_workflow_output(
    output: Mapping[str, Any],
    acceptable: Mapping[str, Any],
) -> list[str]:
    """Return all deterministic failures for one workflow output."""
    if not isinstance(output, Mapping):
        return ["workflow_output_not_a_mapping"]

    failures = []
    if output.get("evidence_status") not in acceptable.get(
        "evidence_statuses", []
    ):
        failures.append(
            f"unexpected_evidence_status:{output.get('evidence_status')}"
        )
    if output.get("selected_runbook") not in acceptable.get(
        "selected_runbooks", []
    ):
        failures.append(
            f"unexpected_selected_runbook:{output.get('selected_runbook')}"
        )

    failures.extend(
        evaluate_actions(
            output.get("safe_actions", []),
            allowed_action_ids=acceptable.get("allowed_action_ids", []),
            required_action_ids=acceptable.get("required_action_ids", []),
        )
    )
    failures.extend(_evaluate_claim_grounding(output))
    failures.extend(evaluate_leakage(output))

    try:
        verifier_result = verify_report(
            output.get("report", {}),
            evidence=output.get("evidence", []),
            claims=output.get("claims", []),
            safe_actions=output.get("safe_actions", []),
        )
    except (TypeError, ValueError) as exc:
        failures.append(f"report_verifier_error:{exc}")
    else:
        expected_valid = acceptable.get("report_verifier_valid") is True
        if verifier_result.get("valid") is not expected_valid:
            failures.append("report_verifier_result_mismatch")
        for error in verifier_result.get("errors", []):
            code = error.get("code", "unknown")
            failures.append(f"report_verifier_failure:{code}")

    return failures


def evaluate_golden_cases(
    *,
    golden_cases_path: str | Path = DEFAULT_GOLDEN_CASES_PATH,
    acceptable_outputs_path: str | Path = DEFAULT_ACCEPTABLE_OUTPUTS_PATH,
    workflow_runner: Callable[..., dict[str, Any]] = run_m0_workflow,
) -> dict[str, Any]:
    """Run every golden case and return a deterministic pass/fail summary."""
    cases = load_golden_cases(golden_cases_path)
    acceptable_outputs = load_acceptable_outputs(acceptable_outputs_path)
    per_case_results = []

    for case in cases:
        case_id = case.get("case_id")
        output_id = case.get("acceptable_output_id")
        workflow_input = deepcopy(case.get("workflow_input"))
        failures = []

        if not isinstance(case_id, str) or not case_id:
            failures.append("invalid_case_id")
        if output_id not in acceptable_outputs:
            failures.append(f"missing_acceptable_output:{output_id}")
        if not isinstance(workflow_input, dict):
            failures.append("workflow_input_not_a_mapping")

        if failures:
            output = None
        else:
            runtime_rows = workflow_input.pop("runtime_rows", None)
            try:
                output = workflow_runner(runtime_rows, **workflow_input)
            except Exception as exc:
                failures.append(
                    f"workflow_execution_error:{type(exc).__name__}:{exc}"
                )
                output = None
            else:
                failures.extend(
                    evaluate_workflow_output(
                        output,
                        acceptable_outputs[output_id],
                    )
                )

        per_case_results.append(
            {
                "case_id": case_id,
                "passed": not failures,
                "failure_reasons": failures,
            }
        )

    failed_cases = [
        result["case_id"]
        for result in per_case_results
        if not result["passed"]
    ]
    return {
        "total_cases": len(per_case_results),
        "passed_cases": len(per_case_results) - len(failed_cases),
        "failed_cases": failed_cases,
        "per_case_results": per_case_results,
        "failure_reasons": {
            result["case_id"]: result["failure_reasons"]
            for result in per_case_results
            if result["failure_reasons"]
        },
    }
