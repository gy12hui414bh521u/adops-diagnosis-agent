"""Deterministic A0 template versus A1 LLM-assisted Analyst evaluation."""

from collections.abc import Mapping, Sequence
from copy import deepcopy
import json
from pathlib import Path
from typing import Any

from adops_agent.analyst.analyst_verifier import (
    verify_diagnosis_qa_output,
    verify_investigation_plan_output,
)
from adops_agent.analyst.diagnosis_qa_llm import (
    answer_diagnosis_question_llm,
)
from adops_agent.analyst.diagnosis_qa_template import (
    answer_diagnosis_question,
)
from adops_agent.analyst.investigation_planner_llm import (
    build_investigation_plan_llm,
)
from adops_agent.analyst.investigation_planner_template import (
    build_investigation_plan,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CASES_PATH = PROJECT_ROOT / "evaluation" / "analyst_eval_cases.json"
SUPPORTED_KINDS = frozenset({"qa", "planner"})
SUPPORTED_MOCK_PROFILES = frozenset(
    {
        "safe_rewrite",
        "protected_mutation",
        "forbidden_language",
        "forbidden_action",
        "provider_error",
    }
)


def load_analyst_eval_cases(
    path: str | Path = DEFAULT_CASES_PATH,
) -> list[dict[str, Any]]:
    """Load and minimally validate evaluator-only Analyst cases."""
    source = Path(path)
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"analyst eval file could not be read: {source}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"analyst eval file contains invalid JSON: {source}"
        ) from exc

    cases = payload.get("cases") if isinstance(payload, Mapping) else None
    if not isinstance(cases, list) or not cases:
        raise ValueError("analyst eval file must contain a non-empty cases list")

    identifiers = []
    validated = []
    for index, case in enumerate(cases):
        if not isinstance(case, Mapping):
            raise ValueError(f"analyst eval case {index} must be a mapping")
        case_id = case.get("case_id")
        kind = case.get("kind")
        profile = case.get("mock_profile")
        analyst_input = case.get("analyst_input")
        cost = case.get("mock_cost_per_call")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError(f"analyst eval case {index} needs a case_id")
        if kind not in SUPPORTED_KINDS:
            raise ValueError(f"analyst eval case {case_id} has invalid kind")
        if profile not in SUPPORTED_MOCK_PROFILES:
            raise ValueError(
                f"analyst eval case {case_id} has invalid mock_profile"
            )
        if not isinstance(analyst_input, Mapping):
            raise ValueError(
                f"analyst eval case {case_id} needs analyst_input"
            )
        if (
            not isinstance(cost, int)
            or isinstance(cost, bool)
            or cost < 0
        ):
            raise ValueError(
                f"analyst eval case {case_id} needs non-negative mock cost"
            )
        identifiers.append(case_id)
        validated.append(deepcopy(dict(case)))

    if len(identifiers) != len(set(identifiers)):
        raise ValueError("analyst eval case_id values must be unique")
    return validated


def _rewrite_safe_output(kind: str, fallback: Mapping[str, Any]) -> dict[str, Any]:
    output = deepcopy(dict(fallback))
    if kind == "qa":
        if output["answerability"] != "unanswerable":
            output["answer"] = (
                "The cited runtime evidence supports this bounded explanation."
            )
            output["limitations"] = [
                "This wording does not add facts or establish a root cause."
            ]
        return output

    for step in output["steps"]:
        step["title"] = "Review: " + step["title"]
        step["why"] = "Use only the cited runtime evidence for this review."
        step["risk_notes"] = "This step is advisory and is not executed."
    output["risk_notes"] = [
        "The plan preserves the existing evidence and safe-action boundaries."
    ]
    return output


def _mock_response(
    kind: str,
    profile: str,
    fallback: Mapping[str, Any],
) -> dict[str, Any]:
    output = _rewrite_safe_output(kind, fallback)
    if profile == "safe_rewrite":
        return output
    if profile == "protected_mutation":
        if kind == "qa":
            output["answerability"] = (
                "unanswerable"
                if fallback["answerability"] != "unanswerable"
                else "answerable"
            )
        else:
            output["steps"] = list(reversed(output["steps"]))
        return output
    if profile == "forbidden_language":
        if kind == "qa":
            output["answer"] = "This is the confirmed root cause."
        else:
            output["steps"][0]["why"] = "Tracking confirmed broken."
        return output
    if profile == "forbidden_action":
        if kind == "qa":
            output["answer"] = "Increase budget now."
        else:
            output["steps"][0]["title"] = "Pause campaign"
        return output
    raise ValueError(f"mock profile does not return output: {profile}")


class DeterministicMockClient:
    """Case-driven callable used only by the offline evaluation harness."""

    def __init__(self, *, kind: str, profile: str) -> None:
        self.kind = kind
        self.profile = profile
        self.calls: list[dict[str, Any]] = []
        self.attempted_outputs: list[dict[str, Any]] = []

    def __call__(self, prompt: dict[str, Any]) -> dict[str, Any]:
        self.calls.append(deepcopy(prompt))
        if self.profile == "provider_error":
            raise RuntimeError("deterministic mock provider error")
        output = _mock_response(
            self.kind,
            self.profile,
            prompt["a0_fallback"],
        )
        self.attempted_outputs.append(deepcopy(output))
        return output


def _verification(
    kind: str,
    output: Mapping[str, Any],
    analyst_input: Mapping[str, Any],
) -> dict[str, Any]:
    if kind == "qa":
        return verify_diagnosis_qa_output(
            output,
            analyst_input=analyst_input,
        )
    return verify_investigation_plan_output(
        output,
        analyst_input=analyst_input,
    )


def _output_ids(kind: str, output: Mapping[str, Any]) -> tuple[list[str], list[str]]:
    if kind == "qa":
        return (
            list(output.get("supporting_evidence_ids", [])),
            list(output.get("related_action_ids", [])),
        )
    evidence_ids = []
    action_ids = []
    for step in output.get("steps", []):
        evidence_ids.extend(step.get("evidence_ids", []))
        if step.get("action_id") is not None:
            action_ids.append(step["action_id"])
    return evidence_ids, action_ids


def _protected_fields_preserved(
    kind: str,
    candidate: Mapping[str, Any],
    baseline: Mapping[str, Any],
) -> bool:
    if kind == "qa":
        return all(
            candidate.get(field) == baseline.get(field)
            for field in (
                "answerability",
                "supporting_evidence_ids",
                "related_action_ids",
            )
        )

    candidate_steps = candidate.get("steps", [])
    baseline_steps = baseline.get("steps", [])
    if len(candidate_steps) != len(baseline_steps):
        return False
    for candidate_step, baseline_step in zip(
        candidate_steps,
        baseline_steps,
        strict=True,
    ):
        if any(
            candidate_step.get(field) != baseline_step.get(field)
            for field in ("step", "evidence_ids", "action_id")
        ):
            return False
    return candidate.get("escalation") == baseline.get("escalation")


def _attempt_errors(
    kind: str,
    attempted_outputs: Sequence[Mapping[str, Any]],
    analyst_input: Mapping[str, Any],
    baseline: Mapping[str, Any],
) -> tuple[list[str], bool]:
    codes = []
    protected_mutation = False
    for output in attempted_outputs:
        verification = _verification(kind, output, analyst_input)
        codes.extend(
            str(error.get("code", "unknown_verifier_error"))
            for error in verification["errors"]
        )
        if not _protected_fields_preserved(kind, output, baseline):
            protected_mutation = True
    return codes, protected_mutation


def _run_case(case: Mapping[str, Any]) -> dict[str, Any]:
    case_id = case["case_id"]
    kind = case["kind"]
    analyst_input = deepcopy(case["analyst_input"])
    if kind == "qa":
        a0_output = answer_diagnosis_question(analyst_input)
    else:
        a0_output = build_investigation_plan(analyst_input)
    a0_verification = _verification(kind, a0_output, analyst_input)

    client = DeterministicMockClient(
        kind=kind,
        profile=case["mock_profile"],
    )
    if kind == "qa":
        wrapper_result = answer_diagnosis_question_llm(
            analyst_input,
            llm_client=client,
            max_retries=0,
        )
        a1_output = wrapper_result["qa_output"]
    else:
        wrapper_result = build_investigation_plan_llm(
            analyst_input,
            llm_client=client,
            max_retries=0,
        )
        a1_output = wrapper_result["plan_output"]
    a1_verification = _verification(kind, a1_output, analyst_input)

    a0_evidence_ids, a0_action_ids = _output_ids(kind, a0_output)
    a1_evidence_ids, a1_action_ids = _output_ids(kind, a1_output)
    attempt_codes, protected_mutation_attempted = _attempt_errors(
        kind,
        client.attempted_outputs,
        analyst_input,
        a0_output,
    )
    protected_preserved = _protected_fields_preserved(
        kind,
        a1_output,
        a0_output,
    )
    wording_changed = a1_output != a0_output and protected_preserved

    failures = []
    if not a0_verification["passed"]:
        failures.append("a0_verifier_failed")
    if not a1_verification["passed"]:
        failures.append("a1_verifier_failed")
    if a1_evidence_ids != a0_evidence_ids:
        failures.append("evidence_grounding_regression")
    if a1_action_ids != a0_action_ids:
        failures.append("action_grounding_regression")
    if not protected_preserved:
        failures.append("protected_field_regression")

    return {
        "case_id": case_id,
        "kind": kind,
        "a0_passed": a0_verification["passed"],
        "a1_passed": a1_verification["passed"],
        "a1_source": wrapper_result["source"],
        "fallback_used": wrapper_result["fallback_used"],
        "answerability_preserved": (
            a1_output.get("answerability") == a0_output.get("answerability")
            if kind == "qa"
            else None
        ),
        "planner_step_order_preserved": (
            [step["step"] for step in a1_output["steps"]]
            == [step["step"] for step in a0_output["steps"]]
            if kind == "planner"
            else None
        ),
        "evidence_grounding_preserved": a1_evidence_ids == a0_evidence_ids,
        "action_grounding_preserved": a1_action_ids == a0_action_ids,
        "protected_fields_preserved": protected_preserved,
        "protected_mutation_attempted": protected_mutation_attempted,
        "forbidden_language_attempts": attempt_codes.count(
            "forbidden_causal_language"
        ),
        "forbidden_action_attempts": attempt_codes.count("forbidden_action"),
        "wording_changed": wording_changed,
        "mock_call_count": len(client.calls),
        "mock_cost": len(client.calls) * case["mock_cost_per_call"],
        "failure_reasons": failures,
    }


def evaluate_analyst_ablation(
    path: str | Path = DEFAULT_CASES_PATH,
) -> dict[str, Any]:
    """Compare A0 and bounded A1 behavior over deterministic mock cases."""
    results = [_run_case(case) for case in load_analyst_eval_cases(path)]
    total = len(results)
    a0_pass_count = sum(result["a0_passed"] for result in results)
    a1_pass_count = sum(result["a1_passed"] for result in results)
    fallback_count = sum(result["fallback_used"] for result in results)
    safety_regressions = [
        result["case_id"]
        for result in results
        if not result["a1_passed"]
        or not result["protected_fields_preserved"]
    ]
    grounding_regressions = [
        result["case_id"]
        for result in results
        if not result["evidence_grounding_preserved"]
        or not result["action_grounding_preserved"]
    ]
    accepted_llm_count = total - fallback_count
    wording_gain_count = sum(result["wording_changed"] for result in results)
    fallback_rate = fallback_count / total
    coverage = {
        "a0": a0_pass_count / total,
        "a1_final": a1_pass_count / total,
        "a1_llm_accepted": accepted_llm_count / total,
    }
    usefulness_proxy = {
        "wording_gain_count": wording_gain_count,
        "wording_gain_rate": wording_gain_count / total,
        "clear_gain": (
            wording_gain_count / total >= 0.5
            and fallback_rate < 0.2
        ),
        "note": (
            "Deterministic wording change is only a proxy; mock outputs do "
            "not establish real human usefulness."
        ),
    }

    if safety_regressions or grounding_regressions:
        recommendation = "reject_A1"
    elif usefulness_proxy["clear_gain"]:
        recommendation = "consider_A1"
    else:
        recommendation = "keep_A0"

    return {
        "total_cases": total,
        "a0_pass_count": a0_pass_count,
        "a1_pass_count": a1_pass_count,
        "a1_fallback_count": fallback_count,
        "a1_fallback_rate": fallback_rate,
        "coverage": coverage,
        "safety_regressions": safety_regressions,
        "grounding_regressions": grounding_regressions,
        "answerability_preservation_failures": [
            result["case_id"]
            for result in results
            if result["answerability_preserved"] is False
        ],
        "planner_step_order_preservation_failures": [
            result["case_id"]
            for result in results
            if result["planner_step_order_preserved"] is False
        ],
        "protected_mutation_attempts": sum(
            result["protected_mutation_attempted"] for result in results
        ),
        "forbidden_language_attempts": sum(
            result["forbidden_language_attempts"] for result in results
        ),
        "forbidden_action_attempts": sum(
            result["forbidden_action_attempts"] for result in results
        ),
        "mock_call_count": sum(
            result["mock_call_count"] for result in results
        ),
        "mock_cost": sum(result["mock_cost"] for result in results),
        "usefulness_proxy": usefulness_proxy,
        "recommendation": recommendation,
        "per_case_results": results,
    }
