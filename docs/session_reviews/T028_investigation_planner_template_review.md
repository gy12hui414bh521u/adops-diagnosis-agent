# T028 教学复盘：A0 Template Investigation Planner

## 一、本轮任务总览

任务 ID：T028

所属阶段：M1.5 Analyst Layer。

一句话总结：把已有 evidence 和 safe actions 按固定安全顺序整理成人能阅读的
排查步骤，不使用 LLM，也不执行任何动作。

## 二、为什么需要 A0 Planner

诊断结果只说明系统看到了什么。运营人员还需要知道接下来应先检查什么、哪些
动作暂时不要做。

在引入 LLM-assisted Planner 前，必须先有 deterministic baseline：

```text
diagnosis type + status + evidence + claims + safe actions
  -> fixed planner skeleton
  -> human-facing plan steps
  -> T026 AnalystVerifier
```

这个 baseline 既能独立使用，也能为后续 T029 提供安全和 usefulness 对照。

## 三、对应规格与路线图

- SPEC §6.2.7：排查计划链路。
- SPEC §8.6：Investigation Planner A0/A1 验收。
- SPEC §18A.5：Planner 输入输出示例。
- ROADMAP T028：A0 Template Investigation Planner。

本轮没有实现 LLM-assisted Planner。

## 四、修改文件

新增：

- `src/adops_agent/analyst/investigation_planner_template.py`
- `tests/test_investigation_planner_template.py`
- `docs/session_reviews/T028_investigation_planner_template_review.md`

修改：

- `PROGRESS.md`
- `GLOSSARY.md`

没有修改：

- T026 schema/verifier；
- workflow、control、tools、runbooks；
- EvidenceGate、Policy Engine；
- claim builder、action selector、reports、configs；
- SPEC、ROADMAP、DECISIONS。

## 五、输入和输出

### 输入

符合 T026 `InvestigationPlanInput`：

```text
diagnosis_type
evidence_status
evidence
claims
safe_actions
```

Planner 只消费 runtime-visible 数据。每条 evidence、claim、action 必须带已有
ID，且不能包含 hidden/eval metadata。

### 输出

符合 T026 `InvestigationPlanOutput`：

```text
steps
risk_notes
escalation
```

每一步包含：

```text
step
title
why
risk_notes
evidence_ids
action_id
```

`action_id=None` 只用于不代表账户动作的 evidence review step。只要 action_id
非空，就必须来自输入 safe_actions。

## 六、三类固定 Skeleton

### 1. Tracking / data-quality

固定顺序：

```text
1. check_tracking_setup
2. check_conversion_mapping
3. do_not_execute_budget_change
```

三项动作必须已经存在于 safe_actions。缺少任何一项就清晰失败，不由 Planner
补造 action。

### 2. Fallback / low sample

固定顺序：

```text
1. extend_observation_window
2. escalate_to_human_review（如果输入已有）
```

如果只有 observation action，Planner 只输出这一项，不生成不存在的 human-review
action。

### 3. CPA spike

第一步固定为 review existing CPA alert / metric-driver evidence，`action_id=None`。
如果输入已有 observation 或 human-review action，才按固定顺序追加。

Planner 不重新计算 CPA，也不重新判断 driver。

## 七、Evidence Grounding

每个 action 先尝试使用自身已有的 `supporting_evidence_ids`：

```python
grounded = [
    identifier
    for identifier in supporting_ids
    if identifier in available_evidence
]
```

引用必须与当前输入 evidence 相交。若 action 没有可用引用，则使用当前场景的
相关 evidence；如果仍没有 evidence，Planner 失败，不生成无依据步骤。

## 八、为什么还要经过 AnalystVerifier

Planner 生成 output 后调用：

```python
verify_investigation_plan_output(
    output,
    analyst_input=analyst_input,
)
```

Verifier 再次检查：

- step 字段是否完整；
- evidence_id 是否存在；
- action_id 是否来自 safe_actions；
- 是否包含 forbidden action；
- 是否出现强因果措辞；
- 是否泄漏 hidden metadata。

模板和 verifier 是两层独立保护。

## 九、安全边界

Planner 不会：

- 新增 evidence、claim 或 action；
- 修改 evidence_status 或 safe_actions；
- 调用 workflow、tools 或 runbooks；
- 规划内部 Tool 调用；
- 执行 action 或调用广告 API；
- 声明 confirmed root cause；
- 使用 LLM、DeepSeek 或 provider adapter。

输入若把 forbidden action 错误标成 safe action，Planner 仍会拒绝。

## 十、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_investigation_planner_template.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
focused: 22 passed
full suite: 432 passed in 1.86s
```

测试覆盖：

- CPA spike deterministic plan；
- tracking 三项固定顺序；
- tracking 缺必需 action 时失败；
- fallback observation + human review；
- 不生成缺失的 optional action；
- 每一步引用已有 evidence；
- action_id 来自 safe_actions；
- 全部 forbidden action；
- 无强因果语言；
- hidden/eval metadata；
- AnalystVerifier 通过；
- 输入对象不变；
- 不执行 action；
- 无 LLM/DeepSeek/workflow/control 依赖。

## 十一、已知限制

- 这是固定 skeleton，只覆盖当前三类 M1.5 baseline 场景。
- CPA review step 不执行 action，只帮助人阅读已有 evidence。
- Planner 不判断业务根因，也不预测排查步骤的效果。
- 必需 safe action 缺失时选择失败，而不是偷偷降级或补造。

## 十二、owner 应能复述

```text
Template Planner 把已有 safe actions 按固定顺序排成人类排查步骤。
每一步必须引用已有 evidence，action 也必须来自输入。
它不执行动作、不判断新原因，最后还要经过 AnalystVerifier。
```

## 十三、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：补充 plan step、risk_notes、action order。
- `DECISIONS.md`：无新决策。
- 教学复盘：已保存到本文件。

下一项 ROADMAP 是 T029 A1 LLM-assisted Q&A / Planner。本轮提交后停止，等待
owner 验收，不自动进入。
