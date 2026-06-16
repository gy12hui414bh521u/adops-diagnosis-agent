# T045 Session Review: Expand M2 Regression / Eval Cases

## 1. 本轮任务是什么

Add targeted regression cases covering T031-T036 boundary scenarios without wiring modules into the M0 workflow.

## 2. 为什么要做这个任务

Three golden cases only cover M0 workflow scenarios. T031-T036 added NL Intent Parser, Ambiguity Explainer, semi-synthetic injection, and other modules, but key boundary scenarios were under-tested.

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T045: Expand Golden / Eval Cases for M2.

## 4. 改了哪些文件

- `tests/test_intent_parser.py` (added 4 regression tests)
- `tests/test_ambiguity_explainer.py` (added 3 regression tests)
- `tests/test_injection.py` (added 3 regression tests)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T045_expand_eval_cases_review.md` (this file)

## 5. 每个文件的作用

- `test_intent_parser.py`: Added `TestM2RegressionBoundaryCases` covering mixed-language unsupported requests, direction-only without metric, ambiguous dual metric with time window, and metric with diagnosis keyword but no direction.
- `test_ambiguity_explainer.py`: Added boundary cases for weak signal with only reliability items, next_check fallback to approved list when not in safe_actions, and tracking_vs_segment with empty safe_actions.
- `test_injection.py`: Added boundary cases for forbidden-field validation across all three non-cvr_drop injection types (tracking_hard_failure, tracking_partial_failure, traffic_mix_shift).

## 6. 核心代码变更

No production code changes. Only test additions.

## 7. 新增 regression cases 详细说明

### NL Intent Parser (4 tests)
1. `test_mixed_language_unsupported_budget_request`: Chinese+English budget request → unsupported
2. `test_direction_only_without_metric_is_unsupported`: "it dropped" → unsupported
3. `test_ambiguous_dual_metric_with_time_window`: "CPA and CVR both dropped last 7 days" → needs_clarification
4. `test_metric_with_diagnosis_keyword_but_no_direction`: "CPA check please" → either unsupported or needs clarification

### Ambiguity Explainer (3 tests)
5. `test_weak_signal_with_only_reliability_items`: Only reliability-source evidence → produces hypothesis, passes verifier
6. `test_next_check_fallback_to_approved_list_when_not_in_safe_actions`: Preferred action not in safe_actions → falls back to approved allowlist
7. `test_tracking_vs_segment_with_empty_safe_actions`: Empty safe_actions list → next_check still falls back to approved action

### Injection (3 tests)
8. `test_tracking_hard_failure_no_forbidden_fields_in_runtime_rows`: All runtime rows for tracking_hard_failure have no hidden/eval metadata
9. `test_tracking_partial_failure_no_forbidden_fields_in_runtime_rows`: Same for tracking_partial_failure
10. `test_traffic_mix_shift_no_forbidden_fields_in_runtime_rows`: Same for traffic_mix_shift

## 8. 没有修改的内容

- No changes to golden_cases.json or acceptable_outputs.json
- No changes to eval_workflow.py or any evaluation runner
- No changes to workflow.py, EvidenceGate, tools, runbooks, rules, configs
- No changes to SPEC.md, DECISIONS.md, ROADMAP.md
- No wiring of T031-T036 into M0 workflow mainline
- No real LLM/API calls

## 9. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_intent_parser.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_injection.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

## 10. 测试结果

- test_intent_parser.py: 50 passed (46 original + 4 new)
- test_ambiguity_explainer.py: 68 passed (65 original + 3 new)
- test_injection.py: 23 passed (20 original + 3 new)
- Full suite: 693 passed in 3.97s

## 11. 分析判定

Ablation runner (16 tests), classifier (18 tests), and analyst eval (8 tests) were audited and found adequate. No critical gaps were identified. Adding 1-2 cases would not provide significant new coverage beyond what unit tests already verify.

## 12. owner 需要理解哪些概念

- New regression cases are test-only additions, not production code changes
- Each module's boundary is preserved: intent parser tests stay in intent parser, ambiguity explainer tests stay in ambiguity explainer, injection tests stay in injection
- No module was wired into the M0 workflow that wasn't already there

## 13. owner 应该能自己复述/手写哪部分

- "Added 10 regression tests across three test files: 4 for intent parser edge cases, 3 for ambiguity explainer edge cases, and 3 for injection forbidden-field validation. No production code changed. No golden cases or eval runners were modified. Total test count went from 683 to 693."

## 14. 下一步是什么

Stop and wait for owner review. Recommended next: T046 or T047 per Track B sequence.