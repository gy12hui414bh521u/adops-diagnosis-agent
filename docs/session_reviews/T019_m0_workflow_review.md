# T019 教学复盘：实现 M0 Workflow Runner 与最小 EvidenceGate

## 一、本轮任务总览

任务 ID：T019

所属阶段：M0-E Runbooks / Workflow / Evaluation。

对应规格：`SPEC.md` 的 M0 rules-only workflow、EvidenceGate、final evidence status 和 runtime/eval leakage firewall；`ROADMAP.md` T019。

一句话总结：把 T006-T018 已完成的组件串成一条确定性诊断流水线，并让最小 EvidenceGate 成为 final `evidence_status` 的唯一入口。

## 二、为什么要做

前面的任务已经分别完成窗口、指标、异常、数据质量、Runbook、claim、safe action 和报告，但缺少一个统一入口：

```text
runtime daily metrics
  -> blind baseline + tools
  -> runbook routing
  -> evidence / claims / safe actions
  -> report + verifier
  -> EvidenceGate
  -> final evidence_status
```

没有 Workflow Runner，调用方必须自己决定顺序；没有 EvidenceGate，候选状态可能被误当成最终状态。T019 解决的是“如何固定编排”和“谁有权产出最终状态”。

## 三、修改文件

- `src/adops_agent/control/rules_control.py`：集中保存少量 M0 final-status 规则。
- `src/adops_agent/control/evidence_gate.py`：验证 runtime-visible 输入并调用 M0 状态规则。
- `src/adops_agent/workflow.py`：固定执行窗口、工具、路由、Runbook、报告、校验和 EvidenceGate。
- `tests/test_m0_workflow.py`：端到端、路由、安全降级、引用、泄漏和边界测试。
- `GLOSSARY.md`：补充 Workflow Runner、EvidenceGate、final evidence_status、workflow_trace。
- `PROGRESS.md`：记录 T019 完成、测试结果和 T020 未开始。
- `docs/session_reviews/T019_m0_workflow_review.md`：本教学复盘。

7 个文件均在 owner 明确批准范围内。没有修改 SPEC、ROADMAP、DECISIONS、已验收工具或 Runbook。

## 四、输入与输出

Workflow 输入是 runtime-visible daily metrics：

```python
run_m0_workflow(
    runtime_rows,
    baseline_days=7,
    current_days=7,
)
```

输出至少包括：

```python
{
    "workflow_id": "m0_rules_only",
    "selected_runbook": "cpa_spike",
    "alerts": [...],
    "evidence": [...],
    "claims": [...],
    "safe_actions": [...],
    "evidence_status": "sufficient",
    "evidence_gate": {
        "reason_code": "...",
        "candidate_status": "...",
        "supporting_evidence_ids": [...],
    },
    "report": {...},
    "report_verifier_result": {...},
    "workflow_trace": [...],
}
```

## 五、核心代码流程

1. defensive copy runtime rows，并递归拒绝 hidden/eval metadata。
2. blind baseline 按唯一日期切 baseline/current windows。
3. 调用 T007 metric calculator。
4. 调用 T008 anomaly detector 和 T010 data quality checker。
5. data-quality blocked 优先 Tracking Health；CPA_SPIKE 进入 CPA Spike；其余进入 Fallback。
6. 收集 Runbook 已生成的 evidence、claims、safe actions 和 candidate status。
7. 调用 Report Writer，再调用 Report Verifier。
8. 最后调用 EvidenceGate，产生 final `evidence_status` 和可追踪原因。

## 六、关键实现解释

### 1. 路由只看 runtime-visible 信号

```python
if data_quality_evidence.get("candidate_status") == "data_quality_blocked":
    return "tracking_health"
if alert.get("alert_type") == "CPA_SPIKE":
    return "cpa_spike"
return "fallback"
```

数据质量风险优先，避免在 reported conversions 可疑时继续给出普通 CPA 诊断。没有匹配信号时保守进入 Fallback。

### 2. Workflow 复用已有 Runbook

```python
runbook_output = run_cpa_spike(
    windows["baseline_rows"],
    windows["current_rows"],
    alert=alert,
)
```

Workflow 只传递窗口和已有 alert，不复制 anomaly、driver、reliability、claim 或 action 规则。

### 3. final status 只能来自 EvidenceGate

```python
gate_result = evaluate_evidence_status(
    evidence_status_candidate=runbook_output["evidence_status_candidate"],
    evidence=runbook_output["evidence"],
    claims=runbook_output["claims"],
)
```

Runbook candidate、evidence 和 claims 进入 Gate。Workflow 只转交 `gate_result["evidence_status"]`，不自行判断最终状态。

### 4. 最小规则保持集中

```python
if candidate_status == "data_quality_blocked":
    status = "data_quality_blocked"
elif candidate_status == "insufficient_data":
    status = "insufficient_data"
```

这些是 M0 的少量确定性状态规则。它们没有配置目录、registry、loader、linter、diff 或 PolicyEngine。

## 七、测试与验证

运行命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_m0_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

最终结果：

```text
20 passed in 0.17s
287 passed in 0.82s
```

测试覆盖：

- CPA_SPIKE clean case 完整进入 CPA Spike Runbook 并得到 `sufficient`；
- tracking/data-quality risk 优先进入 Tracking Health 并得到 `data_quality_blocked`；
- low sample 进入 Fallback 并得到 `insufficient_data`；
- 无相关 alert 的 supported sample 保守得到 `needs_human_review`；
- claims 和 safe actions 的 supporting IDs 都真实存在；
- safe actions 全部来自既有 allowlist；
- 合法报告通过 Report Verifier；
- 11 个 hidden/eval 字段被递归拒绝；
- 输入 runtime rows 不被修改；
- Tool、Runbook、Report 不直接输出 final `evidence_status`；
- workflow_trace 包含固定关键步骤；
- 不依赖 PolicyEngine、Rule Governance、LLM、网络或 action execution。

## 八、边界与风险

- M0 路由目前只支持 CPA spike、tracking/data-quality risk 和 fallback。
- M0 状态规则是固定少量 if/else，不包含完整冲突合并或多因素状态判断。
- `needs_human_review` 是保守降级，不表示系统确认了业务原因。
- Workflow 使用存在的唯一日期切窗，仍继承 T006 不自动补齐缺失日期的 MVP 边界。
- 没有实现 T020 Evaluation Harness，因此本轮只验证 workflow 行为，不计算跨场景评估指标。

## 九、owner 需要理解

Workflow Runner 像“总调度员”，EvidenceGate 像“最终状态盖章入口”。

owner 应能复述：

```text
Workflow 固定调用已有组件，不重写工具规则。
tracking 风险优先于 CPA 普通诊断。
Runbook 只给 candidate，EvidenceGate 才给 final status。
final status 必须带 reason_code 和 evidence IDs，便于追踪。
```

可以尝试手写的小练习：

1. 写三分支路由：tracking、CPA spike、fallback。
2. 区分 `evidence_status_candidate` 和 final `evidence_status`。
3. 从 evidence 列表提取去重后的 evidence IDs。

## 十、项目原则检查

- rules-first：全部编排和状态判断都是确定性代码。
- evidence-grounded：final status 带 supporting evidence IDs。
- leakage firewall：只接受 runtime-visible 输入，递归拒绝隐藏字段。
- safe action：只返回已有 allowlist 建议，不执行任何动作。
- single final-status entry：Tool、Runbook、Report Writer 不产出 final status。
- scope control：没有实现 T020、PolicyEngine、Rule Governance、configs/rules、LLM 或 API。

## 十一、更新记录与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：已更新四个必要术语。
- `DECISIONS.md`：未修改，本轮没有新的跨任务架构决策。
- 教学复盘：已保存到本文件。
- 下一任务：T020 M0 Evaluation Harness。

本轮在 T020 之前停止，等待 owner 验收与下一轮批准。
