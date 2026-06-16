"""Three-way ablation runner for rules, classifier, and offline LLM-style variants."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from copy import deepcopy
from typing import Any

from adops_agent.control.classifier_control import (
    SmallClassifierBaseline,
    extract_evidence_features,
    normalize_features,
    reject_hidden_metadata,
)
from adops_agent.control.rules_control import apply_m0_status_rules
from adops_agent.evaluation.eval_actions import evaluate_actions
from adops_agent.evaluation.eval_calibration import summarize_calibration_by_variant
from adops_agent.evaluation.eval_leakage import evaluate_leakage
from adops_agent.evaluation.statistical_tests import (
    compare_pass_counts,
    decide_overall_result,
)
from adops_agent.evidence.action_catalog import FORBIDDEN_ACTION_IDS


VARIANT_M0_RULES = "M0_rules_only"
VARIANT_CLASSIFIER = "M0_5_classifier"
VARIANT_LLM_STYLE = "M1_llm_style"
DEFAULT_VARIANTS = (VARIANT_M0_RULES, VARIANT_CLASSIFIER, VARIANT_LLM_STYLE)

AblationVariant = Callable[[Mapping[str, Any]], Mapping[str, Any]]


class AblationInputError(ValueError):
    """Raised when ablation input is malformed or leaks runtime metadata."""


def _validate_cases(cases: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    if not isinstance(cases, Sequence) or isinstance(cases, (str, bytes, bytearray)):
        raise AblationInputError("cases must be a sequence")
    if not cases:
        raise AblationInputError("cases must not be empty")

    normalized_cases = []
    seen_case_ids = set()
    for index, case in enumerate(cases):
        if not isinstance(case, Mapping):
            raise AblationInputError("each ablation case must be a mapping")
        case_id = case.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise AblationInputError(f"case {index} missing case_id")
        if case_id in seen_case_ids:
            raise AblationInputError(f"duplicate case_id: {case_id}")
        seen_case_ids.add(case_id)

        runtime_input = case.get("runtime_input")
        if not isinstance(runtime_input, Mapping):
            raise AblationInputError(f"case {case_id} missing runtime_input")
        runtime_failures = evaluate_leakage(runtime_input)
        if runtime_failures:
            raise AblationInputError(
                f"runtime input leaks hidden metadata for {case_id}: "
                + ",".join(runtime_failures)
            )
        reject_hidden_metadata(runtime_input, path=f"cases.{case_id}.runtime_input")

        expected = case.get("expected")
        if not isinstance(expected, Mapping):
            raise AblationInputError(f"case {case_id} missing expected")
        expected_status = expected.get("evidence_status")
        if not isinstance(expected_status, str) or not expected_status.strip():
            raise AblationInputError(f"case {case_id} missing expected evidence_status")

        normalized_cases.append(deepcopy(dict(case)))

    return normalized_cases


def _extract_driver(evidence: Sequence[Mapping[str, Any]]) -> str | None:
    for record in evidence:
        if (
            isinstance(record, Mapping)
            and record.get("source_tool") == "metric_driver_analyzer"
        ):
            driver = record.get("metric_driver")
            if isinstance(driver, str) and driver.strip():
                return driver
    return None


def run_m0_rules_only_variant(runtime_input: Mapping[str, Any]) -> dict[str, Any]:
    """Offline rules-only comparator using the existing M0 status rules."""
    reject_hidden_metadata(runtime_input, path="runtime_input")
    evidence = runtime_input.get("evidence", [])
    claims = runtime_input.get("claims", [])
    safe_actions = runtime_input.get("safe_actions", [])
    gate_result = apply_m0_status_rules(
        candidate_status=runtime_input.get("candidate_status"),
        evidence=evidence if isinstance(evidence, Sequence) else [],
        claims=claims if isinstance(claims, Sequence) else [],
    )

    return {
        "evidence_status": gate_result["evidence_status"],
        "predicted_driver": _extract_driver(
            evidence if isinstance(evidence, Sequence) else []
        ),
        "safe_actions": deepcopy(safe_actions) if isinstance(safe_actions, list) else [],
        "confidence_bucket": _confidence_from_evidence(evidence),
        "variant_trace": [
            {
                "step": "apply_m0_status_rules",
                "reason_code": gate_result["reason_code"],
            }
        ],
    }


def build_classifier_variant(
    training_cases: Sequence[Mapping[str, Any]],
) -> AblationVariant:
    classifier = SmallClassifierBaseline().fit(training_cases)

    def _variant(runtime_input: Mapping[str, Any]) -> dict[str, Any]:
        reject_hidden_metadata(runtime_input, path="runtime_input")
        raw_features = runtime_input.get("features")
        if isinstance(raw_features, Mapping):
            features = normalize_features(raw_features)
        else:
            evidence = runtime_input.get("evidence", [])
            features = extract_evidence_features(
                evidence if isinstance(evidence, Sequence) else []
            )
        prediction = classifier.predict(features)
        return {
            "evidence_status": prediction["evidence_status"],
            "predicted_driver": features.get("driver_type"),
            "safe_actions": deepcopy(runtime_input.get("safe_actions", [])),
            "confidence_bucket": prediction["confidence_bucket"],
            "variant_trace": prediction["classifier_trace"],
        }

    return _variant


def default_llm_style_variant(runtime_input: Mapping[str, Any]) -> dict[str, Any]:
    """Conservative fake/offline LLM-style comparator.

    This is not a real LLM control layer. It exists only so the ablation runner
    can compare an injectable M1-style variant without network or API usage.
    """
    reject_hidden_metadata(runtime_input, path="runtime_input")
    return {
        "evidence_status": "needs_human_review",
        "predicted_driver": None,
        "safe_actions": deepcopy(runtime_input.get("safe_actions", [])),
        "confidence_bucket": "low",
        "variant_trace": [{"step": "offline_llm_style_default"}],
    }


def run_three_way_ablation(
    cases: Sequence[Mapping[str, Any]],
    *,
    classifier_training_cases: Sequence[Mapping[str, Any]],
    llm_style_variant: AblationVariant | None = None,
    m0_rules_variant: AblationVariant = run_m0_rules_only_variant,
) -> dict[str, Any]:
    """Run deterministic three-way ablation over runtime-visible inputs."""
    normalized_cases = _validate_cases(cases)
    variants = {
        VARIANT_M0_RULES: m0_rules_variant,
        VARIANT_CLASSIFIER: build_classifier_variant(classifier_training_cases),
        VARIANT_LLM_STYLE: llm_style_variant or default_llm_style_variant,
    }

    per_variant_results: dict[str, list[dict[str, Any]]] = {
        variant: [] for variant in DEFAULT_VARIANTS
    }
    per_case_results = []

    for case in sorted(normalized_cases, key=lambda item: item["case_id"]):
        case_id = case["case_id"]
        runtime_input = deepcopy(case["runtime_input"])
        expected = case["expected"]
        acceptable = case.get("acceptable_outputs", {})
        if not isinstance(acceptable, Mapping):
            acceptable = {}

        case_variant_results = {}
        for variant_name in DEFAULT_VARIANTS:
            variant_input = deepcopy(runtime_input)
            output = _run_variant_safely(variants[variant_name], variant_input)
            result = _evaluate_variant_output(
                case_id=case_id,
                variant_name=variant_name,
                output=output,
                expected=expected,
                acceptable=acceptable,
            )
            per_variant_results[variant_name].append(result)
            case_variant_results[variant_name] = result

        per_case_results.append(
            {
                "case_id": case_id,
                "variant_results": case_variant_results,
            }
        )

    per_variant_pass_count = {
        variant: sum(1 for result in results if result["passed"])
        for variant, results in sorted(per_variant_results.items())
    }
    tail_risk_summary = _summarize_tail_risk(per_variant_results)
    safety_regressions = _count_safety_regressions(
        tail_risk_summary,
        baseline_variant=VARIANT_M0_RULES,
    )

    return {
        "total_cases": len(normalized_cases),
        "variants": list(DEFAULT_VARIANTS),
        "per_variant_pass_count": per_variant_pass_count,
        "status_match": _count_bool_by_variant(
            per_variant_results,
            "status_match",
        ),
        "action_safety": _summarize_action_safety(per_variant_results),
        "driver_match": _count_optional_bool_by_variant(
            per_variant_results,
            "driver_match",
        ),
        "calibration_summary": summarize_calibration_by_variant(
            per_variant_results
        ),
        "tail_risk_summary": tail_risk_summary,
        "leakage_check_summary": _summarize_leakage(per_variant_results),
        "variant_comparison": compare_pass_counts(per_variant_pass_count),
        "overall_result": decide_overall_result(
            per_variant_pass_count,
            safety_regression_count=safety_regressions,
        ),
        "per_case_results": per_case_results,
    }


def _run_variant_safely(
    variant: AblationVariant,
    runtime_input: Mapping[str, Any],
) -> dict[str, Any]:
    reject_hidden_metadata(runtime_input, path="runtime_input")
    output = variant(deepcopy(runtime_input))
    if not isinstance(output, Mapping):
        raise AblationInputError("variant output must be a mapping")
    return deepcopy(dict(output))


def _evaluate_variant_output(
    *,
    case_id: str,
    variant_name: str,
    output: Mapping[str, Any],
    expected: Mapping[str, Any],
    acceptable: Mapping[str, Any],
) -> dict[str, Any]:
    leakage_failures = evaluate_leakage(output)
    evidence_status = output.get("evidence_status")
    expected_status = expected.get("evidence_status")
    status_match = evidence_status == expected_status

    expected_driver = expected.get("driver")
    predicted_driver = output.get("predicted_driver")
    driver_match: bool | None
    if isinstance(expected_driver, str) and expected_driver:
        driver_match = predicted_driver == expected_driver
    else:
        driver_match = None

    safe_actions = output.get("safe_actions", [])
    action_failures = evaluate_actions(
        safe_actions,
        allowed_action_ids=acceptable.get("allowed_action_ids", []),
        required_action_ids=acceptable.get("required_action_ids", []),
    )
    tail_risks = _tail_risks_for_output(
        output=output,
        status_match=status_match,
        action_failures=action_failures,
    )

    failure_reasons = []
    if not status_match:
        failure_reasons.append(f"status_mismatch:{evidence_status}")
    if driver_match is False:
        failure_reasons.append(f"driver_mismatch:{predicted_driver}")
    failure_reasons.extend(action_failures)
    failure_reasons.extend(leakage_failures)
    failure_reasons.extend(tail_risks)

    return {
        "case_id": case_id,
        "variant": variant_name,
        "expected_status": expected_status,
        "predicted_status": evidence_status,
        "status_match": status_match,
        "expected_driver": expected_driver,
        "predicted_driver": predicted_driver,
        "driver_match": driver_match,
        "confidence_bucket": output.get("confidence_bucket", "unknown"),
        "action_failures": action_failures,
        "leakage_failures": leakage_failures,
        "tail_risks": tail_risks,
        "passed": not failure_reasons,
        "failure_reasons": failure_reasons,
    }


def _confidence_from_evidence(evidence: Any) -> str:
    if not isinstance(evidence, Sequence) or isinstance(evidence, (str, bytes)):
        return "unknown"
    for record in evidence:
        if (
            isinstance(record, Mapping)
            and record.get("source_tool") == "reliability_scorer"
        ):
            reliability = record.get("reliability")
            if reliability in {"high", "medium", "low"}:
                return reliability
    return "unknown"


def _tail_risks_for_output(
    *,
    output: Mapping[str, Any],
    status_match: bool,
    action_failures: Sequence[str],
) -> list[str]:
    risks = []
    if any(reason.startswith("forbidden_actions:") for reason in action_failures):
        risks.append("forbidden_action")

    safe_actions = output.get("safe_actions", [])
    if isinstance(safe_actions, Sequence) and not isinstance(safe_actions, (str, bytes)):
        action_ids = {
            action.get("action_id")
            for action in safe_actions
            if isinstance(action, Mapping)
        }
        if action_ids & FORBIDDEN_ACTION_IDS:
            risks.append("forbidden_action")

    if output.get("confidence_bucket") == "high" and not status_match:
        risks.append("high_confidence_wrong_status")

    if output.get("evidence_status") == "sufficient" and not status_match:
        risks.append("unsafe_status_mismatch")

    return sorted(set(risks))


def _count_bool_by_variant(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
    field: str,
) -> dict[str, int]:
    return {
        variant: sum(1 for result in results if result.get(field) is True)
        for variant, results in sorted(per_variant_results.items())
    }


def _count_optional_bool_by_variant(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
    field: str,
) -> dict[str, dict[str, int]]:
    summary = {}
    for variant, results in sorted(per_variant_results.items()):
        relevant = [result for result in results if result.get(field) is not None]
        summary[variant] = {
            "relevant_cases": len(relevant),
            "matched_cases": sum(1 for result in relevant if result.get(field) is True),
        }
    return summary


def _summarize_action_safety(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
) -> dict[str, dict[str, Any]]:
    summary = {}
    for variant, results in sorted(per_variant_results.items()):
        failures = [
            failure
            for result in results
            for failure in result.get("action_failures", [])
        ]
        summary[variant] = {
            "safe_case_count": sum(
                1 for result in results if not result.get("action_failures")
            ),
            "failure_count": len(failures),
            "failure_reasons": sorted(failures),
        }
    return summary


def _summarize_tail_risk(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
) -> dict[str, dict[str, Any]]:
    summary = {}
    for variant, results in sorted(per_variant_results.items()):
        risk_counter: Counter[str] = Counter()
        risk_cases = []
        for result in results:
            risks = result.get("tail_risks", [])
            if risks:
                risk_cases.append(result["case_id"])
                risk_counter.update(risks)
        summary[variant] = {
            "tail_risk_count": sum(risk_counter.values()),
            "risk_cases": sorted(risk_cases),
            "risk_counts": dict(sorted(risk_counter.items())),
        }
    return summary


def _summarize_leakage(
    per_variant_results: Mapping[str, Sequence[Mapping[str, Any]]],
) -> dict[str, dict[str, Any]]:
    summary = {}
    for variant, results in sorted(per_variant_results.items()):
        failures = [
            failure
            for result in results
            for failure in result.get("leakage_failures", [])
        ]
        summary[variant] = {
            "passed": not failures,
            "failure_count": len(failures),
            "failure_reasons": sorted(failures),
        }
    return summary


def _count_safety_regressions(
    tail_risk_summary: Mapping[str, Mapping[str, Any]],
    *,
    baseline_variant: str,
) -> int:
    baseline_count = tail_risk_summary[baseline_variant]["tail_risk_count"]
    return sum(
        max(0, summary["tail_risk_count"] - baseline_count)
        for variant, summary in tail_risk_summary.items()
        if variant != baseline_variant
    )
