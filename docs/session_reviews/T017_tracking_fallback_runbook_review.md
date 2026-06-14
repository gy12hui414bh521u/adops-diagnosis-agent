# T017 教学复盘：实现 Tracking Health 与 Fallback Runbook

## 一、本轮任务总览

任务 ID：T017

所属阶段：M0-E Runbooks / Workflow / Evaluation。

对应规格：`SPEC.md` Runbooks、Evidence / Claim、Safe Action 与 M0 固定流程；`ROADMAP.md` T017。

一句话总结：新增两条不使用 LLM 的固定流程，一条检查 reported-conversion 数据质量，另一条在未知、低样本或不受支持时安全降级。

## 二、为什么要做

T016 已能处理 CPA_SPIKE，但系统还需要两种安全出口：

```text
baseline/current runtime rows
  -> Tracking Health Runbook
  -> data-quality evidence / controlled claim / safe actions

unknown or weak runtime evidence
  -> Fallback Runbook
  -> unsupported or low-sample result / conservative safe actions
```

它们避免系统在 tracking 信号可疑或证据不足时继续给出过强诊断。

## 三、修改文件

- `src/adops_agent/runbooks/tracking_health.py`：Tracking Health 固定编排。
- `src/adops_agent/runbooks/fallback.py`：未知、unsupported、低样本和证据不足时的固定降级流程。
- `tests/test_tracking_health_runbook.py`：Tracking Health 的流程、安全动作、措辞和 leakage 测试。
- `tests/test_fallback_runbook.py`：Fallback 的候选状态、unsupported 保留、allowlist 和 leakage 测试。
- `GLOSSARY.md`：补充 Tracking Health Runbook、Fallback Runbook 和 safe degradation。
- `PROGRESS.md`：记录 T016 已关闭、T017 完成和 T018 未开始。
- `docs/session_reviews/T017_tracking_fallback_runbook_review.md`：本教学复盘。

7 个文件均在 owner 明确批准范围内。没有修改 SPEC、ROADMAP、DECISIONS 或 T016。

## 四、输入与输出

Tracking Health 输入 baseline/current runtime rows：

```python
run_tracking_health(
    baseline_rows=[...],
    current_rows=[...],
)
```

Fallback 输入已有 runtime-visible evidence，可选已有 claims：

```python
run_fallback(
    evidence=[...],
    claims=[...],
)
```

两者输出共同包含：

```python
{
    "runbook_id": "...",
    "input_summary": {...},
    "evidence": [...],
    "claims": [...],
    "safe_actions": [...],
    "runbook_trace": [...],
    "evidence_status_candidate": "...",
    "unsupported_reason": ...,
}
```

这里没有 final `evidence_status`。所有 actions 都只是建议结构，不会执行。

## 五、核心代码流程

### Tracking Health

1. 用 T016 已有 runtime validator 递归拒绝 hidden/eval metadata。
2. 调用 T007 metric calculator 生成 window-level evidence。
3. 调用 T010 data quality checker 检查 reported conversion 信号。
4. 将 metric 和 data-quality evidence 写入 EvidenceStore。
5. 用 T014 Claim Builder 生成受控数据质量 claim。
6. 用 T015 Action Selector 返回 allowlisted safe actions。
7. hard failure 风险返回 `data_quality_blocked` candidate，否则安全降级。

### Fallback

1. 复制并验证传入 evidence/claims，拒绝 hidden/eval metadata。
2. 将 evidence 放入 EvidenceStore。
3. 有输入 claim 时原样使用；没有时调用 Claim Builder。
4. 无模板支持时保留 `unsupported_pattern`，不硬造结论。
5. 调用 Action Selector 返回保守建议。
6. low sample/insufficient signal 返回 `insufficient_data`，其他未知模式返回 `needs_human_review`。

## 六、关键实现解释

### 1. Runbook 只编排现有工具

```python
metric_evidence = calculate_metric_evidence(...)
data_quality_evidence = check_data_quality(metric_evidence)
claim = build_claim([data_quality_evidence])
safe_actions = select_safe_actions(...)
```

每一条规则仍归原工具所有。Runbook 只负责顺序、收集和返回结果。

### 2. Tracking Health 不确认真实故障

```python
is_blocked = (
    data_quality_evidence.get("candidate_status")
    == "data_quality_blocked"
)
```

代码只读取 T010 的候选状态，不生成 “tracking confirmed broken” 结论。候选状态用于保护后续预算动作。

### 3. Fallback 不硬生成 claim

```python
if claim_records:
    output_claims = claim_records
else:
    output_claims = [build_claim(evidence_records)]
```

没有已有 claim 时仍使用受控 Claim Builder。无模板匹配会返回 `unsupported_pattern`，而不是自由拼接结论。

### 4. 候选状态表示安全降级

```python
candidate = "insufficient_data" if low_sample else "needs_human_review"
```

Fallback 只区分低样本与其他未知模式。它不实现 EvidenceGate 或 PolicyEngine，因此不能决定最终状态。

## 七、测试与验证

运行命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_tracking_health_runbook.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_fallback_runbook.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

最终结果：

```text
16 passed in 0.12s
18 passed in 0.12s
223 passed in 0.54s
```

专项测试覆盖：

- active traffic/spend 且 reported_conversions=0 时返回 blocked candidate；
- Tracking Health 不输出 final evidence_status 或 confirmed tracking wording；
- Tracking Health 返回 tracking 检查、conversion mapping 和预算保护；
- unknown/unsupported 与 low-sample Fallback；
- unsupported claim 不被硬改成可报告结论；
- safe actions 只来自 allowlist；
- 两条 Runbook 都有 trace、不执行动作；
- 递归拒绝 11 个 hidden/eval 字段；
- 源码未引入 PolicyEngine、Rule Governance 或动态 planner。

## 八、边界与风险

- Tracking Health 只检查 reported conversion signal，不做真实 pixel/CAPI/API 排查。
- Fallback 不负责路由，它必须由后续 workflow 明确调用。
- candidate 不是最终 evidence status。
- 当前降级分类是 M0 deterministic 行为，没有统计显著性或 LLM。
- 没有实现 T018 report、T019 workflow/router、EvidenceGate 或 PolicyEngine。

## 九、owner 需要理解

Tracking Health 像“先检查仪表是否可信”；Fallback 像“看不清时停止猜测并转为观察或人工复核”。

owner 应能复述：

```text
Tracking Health 发现的是数据质量风险，不是确认 tracking 坏了。
Fallback 在证据不足时保守退回。
两者都只返回建议和候选状态，不执行动作，也不决定最终 evidence_status。
```

可以尝试手写的小练习：

1. 写出 Tracking Health 的五个组件调用顺序。
2. 解释 `data_quality_blocked` candidate 与 confirmed failure 的区别。
3. 解释 Fallback 为什么要保留 `unsupported_pattern`。

## 十、项目原则检查

- rules-first：固定顺序，不使用 LLM 或动态 planner。
- reuse：只编排 T007、T010、T013、T014、T015 已有组件。
- leakage firewall：所有输入递归拒绝 eval-only metadata。
- safe action：只返回 allowlisted 建议，不执行。
- scope control：未修改 T016，未实现 T018、T019、EvidenceGate、PolicyEngine 或 Rule Governance。

## 十一、下一步

ROADMAP 下一任务是 T018 Report Template 与 Report Verifier 基础版。

本轮停止在 T018 之前，等待 owner 验收和下一轮批准。
