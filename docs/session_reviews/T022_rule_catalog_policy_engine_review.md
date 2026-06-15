# T022 教学复盘：Rule Catalog Lite + Policy Engine Lite

## 一、本轮任务总览

任务 ID：T022

所属阶段：M1.2 — Rule Governance Foundation。

对应规格：`SPEC.md` 的 RG1-lite 规则元数据、集中规则入口和可追踪策略输出；`ROADMAP.md` T022。

一句话总结：把少量稳定的状态与动作过滤规则放进严格校验的 YAML，并提供一个尚未接入 M0 workflow 的独立 Policy Engine Lite。

## 二、为什么要做

M0 的 EvidenceGate 已能产生 final `evidence_status`，但规则仍是固定代码。T022 先验证轻量治理形态：

```text
runtime-visible summary
  -> strict rule loader
  -> deterministic priority matching
  -> policy_status + action filtering
  -> matched_rule_ids + policy_trace
```

本轮没有替换 EvidenceGate。这样既能试验规则集中化，也不会改变已验收的 M0 行为。

## 三、修改文件

- `configs/rules/evidence_status_rules.yaml`：data-quality 和 low-sample 状态规则。
- `configs/rules/action_relevance_rules.yaml`：tracking 与 insufficient-data 的 safe action 过滤规则。
- `src/adops_agent/rules/rule_loader.py`：严格加载、字段校验、ID 去重和确定性排序。
- `src/adops_agent/rules/policy_engine.py`：独立规则匹配、动作过滤和 trace 输出。
- `tests/test_rule_loader.py`：合法、重复、缺字段和 malformed rule 测试。
- `tests/test_policy_engine.py`：状态、动作、顺序、trace、泄漏和独立性测试。
- `tests/test_eval_workflow.py`：移除“`configs/rules/` 必须不存在”的旧断言，改查 evaluator 不导入 T022。
- `tests/test_m0_workflow.py`：同样移除旧目录断言，改查 workflow/EvidenceGate 不导入 T022。
- `tests/test_reliability_scorer.py`：改查 scorer 只读原配置，不依赖 loader 或 Policy Engine。
- `PROGRESS.md`、`GLOSSARY.md` 和本复盘：任务交接与教学记录。

owner 已明确批准超过 5 个文件，并追加批准三个旧回归测试文件。

没有修改 workflow、EvidenceGate、tools、runbooks、claims、actions、reports、SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入只允许 runtime-visible summary：

```python
{
    "runbook_id": "tracking_health",
    "candidate_status": "data_quality_blocked",
    "data_quality_status": "suspicious",
    "sample_size_status": "sufficient",
    "safe_action_ids": [
        "check_tracking_setup",
        "do_not_execute_budget_change",
    ],
}
```

输出：

```python
{
    "policy_status": "data_quality_blocked",
    "policy_decision": "restricted",
    "allowed_actions": ["check_tracking_setup", "do_not_execute_budget_change"],
    "blocked_actions": ["increase_budget", "..."],
    "matched_rule_ids": ["dq_tracking_blocks_budget_v1", "..."],
    "policy_trace": ["..."],
}
```

`policy_status` 只是 T022 独立模块输出，不是 T019 workflow 的 final `evidence_status`。

## 五、核心流程

1. loader 读取指定 YAML 并要求 catalog version 为 1。
2. 逐条检查 rule 必需 metadata、输入条件和输出字段。
3. 拒绝重复 `rule_id`、非法 status、非法 priority/version/required_tests。
4. action rule 只允许引用 T015 已有 safe action allowlist。
5. 所有规则按 priority 降序、`rule_id` 升序排序。
6. engine 递归拒绝 hidden/eval metadata。
7. evidence rule中最高优先级命中决定 `policy_status`。
8. action relevance rule 只过滤输入动作，不创造新动作。
9. 返回确定性的 `matched_rule_ids` 和 `policy_trace`。

## 六、关键代码理解

严格 metadata 校验：

```python
missing = REQUIRED_RULE_FIELDS.difference(rule)
if missing:
    raise ValueError(...)
```

配置缺任何规定字段都直接失败，不能悄悄忽略坏规则。

确定性排序：

```python
rules.sort(key=lambda rule: (-rule["priority"], rule["rule_id"]))
```

高 priority 先匹配；同 priority 用稳定 ID 排序，相同输入不会因文件顺序漂移。

action 只做过滤：

```python
for action_id in supplied_action_ids:
    if action_id in relevant_allowed_ids:
        allowed_actions.append(action_id)
    else:
        blocked_actions.append(action_id)
```

engine 只能处理调用方已经给出的动作，不会凭规则生成一个新动作。

owner 可以尝试手写：一个缺少 `required_tests` 的 YAML rule，以及一个断言 loader 抛出清晰错误的 pytest。

## 七、测试与验证

```text
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_rule_loader.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_policy_engine.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_m0_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_reliability_scorer.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
11 passed
18 passed
12 passed，T020 golden cases 3/3 通过
20 passed
10 passed
339 passed
```

测试证明：配置严格失败、匹配顺序确定、危险动作不被允许、hidden metadata 被拒绝、T020/M0 无回归，并且 reliability scorer 和 workflow 没有继承 T022。

## 八、边界与风险

- 规则匹配目前只支持简单字段等值或 `any`，这是 RG1-lite 的刻意限制。
- 没有 Rule Registry、Rule Linter、Rule Diff 或 governance trigger。
- 没有把 Policy Engine Lite 接入 workflow；EvidenceGate 仍是 final `evidence_status` 唯一入口。
- action relevance 不能生成动作，只能过滤已有 allowlist 动作。
- 旧测试原先把“不进入治理阶段”表达为“目录永远不存在”。T022 合法创建目录后，已改成更准确的依赖隔离断言。

## 九、owner 大白话总结

这轮建立了一个小型规则清单和一个独立规则判断器。
规则写错、重复或引用危险动作时会立即失败。
判断顺序固定，并能看到命中了哪些规则。
它只能过滤已有安全动作，不能创造或执行动作。
它没有接入 M0 workflow，也没有替换 EvidenceGate。
因此现有 final evidence_status 行为保持不变。
T020 golden cases 和全部 339 项测试均通过。

## 十、更新记录

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：补充 Rule Catalog Lite、Policy Engine Lite、rule_id、policy_trace。
- `DECISIONS.md`：未更新，本轮没有新增架构决策。
- 教学复盘：本文件。

## 十一、下一步

ROADMAP 下一项是 T023 Rule Governance Trigger Check，用来判断是否真的需要进入 RG2-full。本轮未实现、未进入 T023。
