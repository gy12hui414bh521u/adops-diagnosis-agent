# T036: Ambiguity Explainer — Session Review

## 1. 本轮任务是什么

实现 Ambiguity Explainer：在 conflicting / multi_factor / weak signal 证据下，生成多假设解释。

## 2. 为什么要做这个任务

M2 ROADMAP 要求：当证据冲突、多因素或弱信号时，系统不能硬说一个 confirmed root cause，而是要列出多个 possible_cause，每个有 supporting 和 counter evidence，高风险冲突推荐人工复核。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T036 实现 Ambiguity Explainer
SPEC §18A.6 Ambiguity Explainer 输入输出约束
SPEC §8.8 M2 Ambiguity Explainer 验收标准
SPEC §30.6 Ambiguity Explainer Contract
SPEC §21.13 Ambiguity Explainer Test

## 4. 改了哪些文件

- `src/adops_agent/analyst/ambiguity_explainer.py`（新增）
- `tests/test_ambiguity_explainer.py`（新增）
- `PROGRESS.md`（更新）
- `docs/session_reviews/T036_ambiguity_explainer_review.md`（新增）
- `GLOSSARY.md`（更新）

## 5. 每个文件的作用

- `ambiguity_explainer.py`：核心模块，包含冲突模式分类、假设生成、推荐状态计算、输入验证、hidden metadata 拒绝、输出验证
- `test_ambiguity_explainer.py`：61 个测试覆盖所有模式、安全检查、edge case、确定性、无 LLM 依赖

## 6. 核心代码流程

```
explain_ambiguity(input_data)
  → _validate_input(input_data)           # 结构验证
  → _check_hidden_metadata(input_data)     # 拒绝 true_conversions/scenario_id 等
  → _classify_conflict_pattern(ce, status) # 判断 tracking_vs_segment / driver_vs_data_quality / multi_driver / weak_signal
  → _build_*_hypotheses(ce, actions)       # 按模式生成 2+ hypotheses
  → _compute_recommended_status(pattern)    # needs_human_review 或 insufficient_data
  → return hypotheses + recommended_status
```

## 7. 关键代码逐行解释

### 模式分类 `_classify_conflict_pattern`

按证据 source 工具分类：data_quality_checker + segment_analyzer → tracking_vs_segment；metric_driver_analyzer + data_quality_checker → driver_vs_data_quality；driver + segment → multi_driver；否则 → weak_signal。evidence_status 为 insufficient_data / low_sample / weak_signal 时优先返回 weak_signal。

### 假设生成 `_build_tracking_vs_segment_hypotheses`

- Hypothesis 1: tracking_degradation（supporting=data_quality evidence, counter=segment evidence）
- Hypothesis 2: segment_level_performance_change（supporting=segment evidence, counter=data_quality + reliability evidence）

类似地，driver_vs_data_quality 生成 metric_driver_indicated 和 data_quality_interference 两个假设。multi_driver 生成 metric_driver_contribution 和 segment_contribution。weak_signal 生成 insufficient_signal_for_diagnosis。

### 输出验证 `verify_ambiguity_output`

使用 `analyst_verifier` 的共享常量（FORBIDDEN_CAUSAL_PHRASES, FORBIDDEN_ACTION_IDS, FORBIDDEN_ACTION_PHRASES）做安全检查，加上 hypotheses 结构、evidence 引用、action 引用、confidence、recommended_status 的 correctness 检查。

## 8. 输入是什么

```python
AmbiguityExplainerInput = {
    "conflicting_evidence": [
        {"evidence_id": "ev_quality_001", "claim": "...", "source": "data_quality_checker"},
        {"evidence_id": "ev_segment_001", "claim": "...", "source": "segment_analyzer"},
    ],
    "safe_actions": [{"action_id": "check_tracking_setup", ...}, ...],
    "evidence_status": "conflicting_evidence"  # 或 "insufficient_data" / "low_sample" / "weak_signal"
}
```

## 9. 输出是什么

```python
AmbiguityExplainerOutput = {
    "hypotheses": [
        {
            "possible_cause": "tracking_degradation",
            "supporting_evidence_ids": ["ev_quality_001"],
            "counter_evidence_ids": ["ev_segment_001"],
            "confidence": "medium",
            "next_check": "check_tracking_setup",
        },
        ...
    ],
    "recommended_status": "needs_human_review"  # 或 "insufficient_data"
}
```

## 10. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py      # 61 passed
.\my-ad-optimizer\Scripts\python.exe -m pytest                                       # 638 passed
```

## 11. 测试结果是什么

- Focused: 61 passed
- Full suite: 638 passed

## 12. 有哪些边界情况

- 空 conflicting_evidence → hypotheses 为空，recommended_status = insufficient_data
- 单条 evidence → 1 个保守 hypothesis，counter_evidence_ids 为空，recommended_status = insufficient_data
- 2+ 条 evidence 但不足 2 条时 → safe degradation
- hidden/eval metadata → ValueError
- invalid input → ValueError
- 所有 next_check 必须来自 APPROVED_ACTION_IDS
- 所有 possible_cause 不包含 confirmed / root cause

## 13. owner 需要理解哪些概念

- **Conflict Pattern**：Ambiguity Explainer 自动判断冲突属于哪种模式（跟踪 vs 维度、驱动 vs 数据质量、多驱动、弱信号）
- **Possible Cause**：每个 hypothesis 说的是"可能原因"，不是"确认根因"。系统永远不输出 confirmed root cause
- **Recommended Status**：建议走 needs_human_review（人工复核）还是 insufficient_data（信号不足继续观察），不是 final evidence_status
- **Verifier**：复用 analyst_verifier 的共享安全常量检查 forbidden language、forbidden action、hidden metadata

## 14. owner 应该能自己复述哪部分

- Ambiguity Explainer 在证据冲突时列出多种可能原因，不会硬下结论
- 每个 hypothesis 必须有 supporting（支持）和 counter（反对）evidence
- 高风险冲突推荐人工复核，弱信号推荐继续观察
- next_check 只能来自 safe action allowlist
- 没有使用 LLM，没有修改 workflow 或其他模块

## 15. 下一步是什么

停止并等待 owner 验收。不进入 T037 或后续任务。