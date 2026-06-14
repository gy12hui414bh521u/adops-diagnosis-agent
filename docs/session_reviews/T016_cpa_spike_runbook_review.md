# T016 教学复盘：实现 CPA Spike Runbook

## 一、本轮任务总览

任务 ID：T016

所属阶段：M0-E Runbooks / Workflow / Evaluation。

对应规格：`SPEC.md` Runbooks、Evidence / Claim、Safe Action 与 M0 固定流程；`ROADMAP.md` T016。

一句话总结：把 T007-T015 已验收组件按固定顺序串成 CPA_SPIKE 排查流程，但不新增工具规则、不做最终 policy 决策，也不执行任何动作。

## 二、为什么要做

此前每个组件都能独立工作，但还缺少一个确定性的“总流程”：

```text
baseline/current runtime rows
  -> metrics
  -> CPA_SPIKE alert
  -> metric driver
  -> data quality
  -> device localization
  -> global reliability
  -> EvidenceStore
  -> Claim Builder
  -> Action Selector
```

Runbook 的价值不是重新计算，而是规定先后顺序、收集产物并处理安全退出。

## 三、修改文件

- `src/adops_agent/control/state.py`：最小 Runbook 状态、runtime 输入隔离和 trace。
- `src/adops_agent/runbooks/cpa_spike.py`：CPA Spike 固定编排。
- `tests/test_cpa_spike_runbook.py`：完整流程、降级、安全与 leakage 测试。
- `GLOSSARY.md`：补充 Runbook State、runbook_trace、evidence_status_candidate。
- `PROGRESS.md`：记录 T015 关闭、T016 完成和 T017 未开始。
- `docs/session_reviews/T016_cpa_spike_runbook_review.md`：本教学复盘。

6 个文件均在 owner 批准范围内。没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

主要输入是两个 runtime window：

```python
run_cpa_spike(
    baseline_rows=[...],
    current_rows=[...],
)
```

也可以传入已有 T008 alert：

```python
run_cpa_spike(
    baseline_rows=[...],
    current_rows=[...],
    alert={"alert_type": "CPA_SPIKE", ...},
)
```

输出结构包含：

```python
{
    "runbook_id": "cpa_spike",
    "input_summary": {...},
    "alert": {...},
    "evidence": [...],
    "claims": [...],
    "safe_actions": [...],
    "runbook_trace": [...],
    "evidence_status_candidate": "sufficient",
    "unsupported_reason": None,
}
```

这里没有 final `evidence_status`。candidate 只是给后续 EvidenceGate / workflow 的建议。

## 五、核心代码流程

1. 递归拒绝 hidden/eval metadata，并复制 runtime 输入。
2. 调用 T007 `calculate_metric_evidence`。
3. 使用输入 alert，或调用 T008 `detect_cpa_spike`。
4. 如果没有 CPA_SPIKE，记录跳过步骤并安全返回。
5. 调用 T009 driver、T010 data quality、T011 segment、T012 reliability。
6. 把 metric、alert 和诊断 evidence 一次写入 EvidenceStore。
7. 调用 T014 Claim Builder，优先保留 data-quality risk claim。
8. 调用 T015 Action Selector，只返回 allowlisted 建议。
9. 返回 trace 和候选状态，不做最终 policy 决策。

## 六、关键实现解释

### 1. Runtime 输入隔离

```python
forbidden_field = _find_forbidden_field(value)
if forbidden_field is not None:
    raise ValueError(...)
return deepcopy(value)
```

Runbook 在工具执行前检查所有嵌套字段。发现 ground truth、scenario_id 或 injection_window 等字段时直接拒绝，避免答案泄漏进入诊断链。

### 2. Alert 来源

```python
if state.supplied_alert is None:
    alert_result = detect_cpa_spike(metric_evidence)
else:
    alert_result = state.supplied_alert
```

Runbook 支持两种合法来源，但不复制 T008 阈值。由 T008 生成时，所有 alert 判断仍归 anomaly_detector 所有。

### 3. 无相关告警时安全退出

```python
if alert_result.get("alert_type") != "CPA_SPIKE":
    ...
    return _result(..., unsupported_reason="no_relevant_alert")
```

没有 CPA_SPIKE 时不会强行做 driver、data quality 或 segment 诊断。trace 会记录这些步骤被跳过。

### 4. 候选状态不是最终状态

```python
if data_quality_evidence.get("candidate_status") == "data_quality_blocked":
    return "data_quality_blocked"
```

这只是 Runbook 对已有 evidence 的候选汇总。T016 没有实现 EvidenceGate 或 PolicyEngine。

## 七、测试与验证

运行命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_cpa_spike_runbook.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

最终结果：

```text
21 passed in 0.17s
189 passed in 0.53s
```

专项测试覆盖：

- CPA_SPIKE 完整固定流程；
- EvidenceStore 收集各工具 evidence；
- claim 引用存在的 evidence_id；
- safe actions 只来自 allowlist；
- data-quality risk 的 tracking 检查与预算保护；
- 无 CPA_SPIKE 的安全退出；
- low sample 和 unsupported pattern 的保守降级；
- 不输出 final evidence_status；
- 不执行 action 或调用 API；
- 递归拒绝 11 个 hidden/eval 字段；
- runbook_trace 的固定顺序。

## 八、边界与风险

- T016 只处理 CPA_SPIKE，不处理 tracking/fallback 路由。
- 当前 Claim Builder 每次返回一条 claim，因此 Runbook 选择最相关的可报告 claim，而不是实现 claim 合并。
- alert 没有原生 evidence_id，Runbook 只为入库副本增加确定性 `ev_alert_cpa_spike`，不改 alert 判断。
- `evidence_status_candidate` 是 M0 候选汇总，最终状态仍留给后续 EvidenceGate / workflow。
- 没有统计显著性、季节性、归因延迟或真实 API。

## 九、owner 需要理解

Runbook 像一张固定排查清单：它不发明检查方法，只决定按什么顺序使用已有检查工具。

owner 应能复述：

```text
T016 把已有工具串起来。
没有 CPA_SPIKE 就停止。
有告警才继续生成 evidence、claim 和 safe actions。
candidate 不是最终 evidence_status。
```

可以尝试手写的小练习：

1. 写出完整的九步调用顺序。
2. 解释为什么 Runbook 不应该复制 anomaly threshold。
3. 解释 `data_quality_blocked` candidate 为什么不能直接当最终 policy。

## 十、项目原则检查

- rules-first：顺序固定，不使用 LLM planner。
- evidence-grounded：所有 claim 和 action 都绑定已有 evidence。
- leakage firewall：运行前递归拒绝 eval-only metadata。
- safe action：只调用 T015 selector，不执行任何动作。
- scope control：未实现 T017、T019、EvidenceGate、PolicyEngine 或 Rule Governance。

## 十一、下一步

ROADMAP 下一任务是 T017 Tracking Health / Fallback Runbook。

本轮停止在 T017 之前，等待 owner 验收和下一轮批准。
