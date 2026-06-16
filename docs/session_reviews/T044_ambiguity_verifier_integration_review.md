# T044 Session Review: Integrate Ambiguity Explainer with Shared AnalystVerifier

## 1. 本轮任务是什么

Move the Ambiguity Explainer's verify_ambiguity_output logic into the shared analyst_verifier.py, replacing duplicated helpers with shared ones, while keeping backward-compatible imports.

## 2. 为什么要做这个任务

T036's verify_ambiguity_output had duplicated hidden-metadata checks (_check_hidden_metadata vs _find_forbidden_field) and duplicated forbidden-language/action checks. Integrating reduces duplication and makes the Analyst Layer mechanical verification boundary more uniform.

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T044: Integrate Ambiguity Explainer with Shared AnalystVerifier.

## 4. 改了哪些文件

- `src/adops_agent/analyst/analyst_verifier.py`: Added AMBIGUITY_HYPOTHESIS_FIELDS, AMBIGUITY_CONFIDENCE_LEVELS, AMBIGUITY_RECOMMENDED_STATUSES constants and verify_ambiguity_output function using shared helpers
- `src/adops_agent/analyst/ambiguity_explainer.py`: Removed local verify_ambiguity_output function body and _check_hidden_metadata; added import of _find_forbidden_field and _shared_verify_ambiguity_output; replaced old body with backward-compatible re-export wrapper; removed unused Mapping/Sequence imports
- `tests/test_ambiguity_explainer.py`: Added 4 import-path tests (legacy import, shared import, same result, delegation)
- `tests/test_analyst_verifier.py`: Added 13 tests for verify_ambiguity_output covering valid, malformed, hidden metadata, forbidden language, unknown evidence, forbidden actions, recommended_status, confidence, hypothesis fields, hypothesis not a list
- `PROGRESS.md`: Updated
- `docs/session_reviews/T044_ambiguity_verifier_integration_review.md`: This file

## 5. 每个文件的作用

- `analyst_verifier.py`: Now hosts three verifier functions: verify_diagnosis_qa_output, verify_investigation_plan_output, verify_ambiguity_output. All share the same helpers for hidden metadata, forbidden language, error formatting, and field validation.
- `ambiguity_explainer.py`: Still exports verify_ambiguity_output for backward compatibility, but it delegates to the shared verifier. The local 200+ line verifier body is replaced with a thin wrapper. explain_ambiguity now uses shared _find_forbidden_field instead of local _check_hidden_metadata.

## 6. 核心代码流程

1. `analyst_verifier.verify_ambiguity_output(output, input_data=...)` receives AmbiguityExplainerOutput
2. Uses `_available_ids(collection="conflicting_evidence", id_field="evidence_id")` to collect available evidence IDs
3. Uses same approach for safe_actions + APPROVED_ACTION_IDS for action IDs
4. Uses `_check_exact_fields` for hypothesis structure validation
5. Uses `_find_forbidden_field` for hidden metadata detection (shared with Q&A and Planner verifiers)
6. Uses `_check_common_safety` for forbidden causal language and action phrases across all hypothesis text
7. Per-hypothesis: validates possible_cause, supporting/counter evidence IDs, confidence, next_check action ID
8. Returns `{passed, errors, warnings}` consistent with other verifiers

## 7. 关键代码逐段解释

### Backward-compatible re-export (ambiguity_explainer.py)

```python
from adops_agent.analyst.analyst_verifier import (
    _find_forbidden_field,
    verify_ambiguity_output as _shared_verify_ambiguity_output,
)

def verify_ambiguity_output(output, *, input_data):
    """Backward-compatible re-export of the shared ambiguity verifier."""
    return _shared_verify_ambiguity_output(output, input_data=input_data)
```

This ensures existing `from adops_agent.analyst.ambiguity_explainer import verify_ambiguity_output` continues to work. The wrapper is not duplicated logic — it delegates entirely to the shared implementation.

### Shared verifier now uses _find_forbidden_field (explain_ambiguity)

```python
# Old: hidden = _check_hidden_metadata(input_copy)
# New: hidden = _find_forbidden_field(input_copy)
```

The local `_check_hidden_metadata` had identical logic to the shared `_find_forbidden_field`. Now explain_ambiguity imports and uses the shared version.

## 8. 输入是什么

Same as T036: AmbiguityExplainerInput with conflicting_evidence, safe_actions, evidence_status.

## 9. 输出是什么

Same as T036: AmbiguityExplainerOutput with hypotheses and recommended_status. No output schema changes.

## 10. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_analyst_verifier.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

## 11. 测试结果是什么

- test_ambiguity_explainer.py: 65 passed (61 original + 4 import-path)
- test_analyst_verifier.py: 27 passed (14 original + 13 new)
- Full suite: 683 passed in 3.76s

## 12. 有哪些边界情况

- Backward-compatible import: `from ambiguity_explainer import verify_ambiguity_output` still works
- Shared import: `from analyst_verifier import verify_ambiguity_output` also works
- Both produce identical results for the same inputs (tested)
- Forbidden action IDs that are also not in available_action_ids are caught as `unsupported_action_reference` (not `forbidden_action`) — this matches the original local verifier's behavior
- Hidden metadata detection now uses shared `_find_forbidden_field` instead of duplicated `_check_hidden_metadata`

## 13. owner 需要理解哪些概念

- The verifier logic itself did not change — same checks, same pass/fail behavior
- The only change is WHERE the logic lives: moved from local function in ambiguity_explainer.py to shared function in analyst_verifier.py
- Old imports still work because ambiguity_explainer.py re-exports via a thin wrapper
- All three Analyst verifiers (Q&A, Planner, Ambiguity) now live in the same file with shared helpers

## 14. owner 应该能自己复述/手写哪部分

- "The ambiguity verifier used to have its own duplicate of the hidden-metadata check and about 200 lines of verification logic. Now it imports from the shared analyst_verifier.py. Old code importing from ambiguity_explainer still works because there's a thin wrapper that delegates. No output behavior changed."

## 15. 下一步是什么

Stop and wait for owner review. Recommended next: T045 or T046 per Track B sequence.