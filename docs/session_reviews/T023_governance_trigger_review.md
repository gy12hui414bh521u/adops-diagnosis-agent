# T023 教学复盘：Rule Governance Trigger Check

## 一、本轮任务总览

任务 ID：T023

所属阶段：M1.2 — Rule Governance Foundation。

对应规格：`SPEC.md` 的 progressive governance / RG2-full 触发条件；`ROADMAP.md` T023。

一句话总结：实现一个严格、确定性的门槛检查，判断当前是否真的需要从 RG1-lite 升级到 RG2-full。

## 二、为什么要做

T022 已建立小型规则目录和独立 Policy Engine Lite。下一步不能因为“路线图上有 Registry/Linter/Diff”就自动继续造框架，必须先检查项目复杂度是否已经需要它们。

```text
当前治理指标
  -> T023 governance trigger
  -> should_enter_rg2 + reasons
  -> owner 决策记录
```

它不参与广告诊断，不读取 evidence，也不接入 workflow。

## 三、修改文件

- `src/adops_agent/rules/governance_trigger.py`：四项触发条件、严格校验和确定性结果。
- `tests/test_governance_trigger.py`：触发、边界、多原因和非法输入测试。
- `DECISIONS.md`：记录 2026-06-15 当前继续 RG1-lite，而非永久放弃 RG2-full。
- `PROGRESS.md`：记录 T023 完成、测试和当前阶段。
- `GLOSSARY.md`：解释 governance trigger、trigger reason、RG2-full。
- `docs/session_reviews/T023_governance_trigger_review.md`：本复盘。

没有修改 T022 catalogs、loader、Policy Engine、M0 workflow、EvidenceGate、tools、runbooks、reports、SPEC 或 ROADMAP。

## 四、输入与输出

输入：

```python
check_governance_trigger(
    active_rules_count=4,
    weekly_rule_changes=1,
    safety_failures=False,
    owner_showcase_choice=False,
)
```

字段含义：

- `active_rules_count`：当前生效规则总数。
- `weekly_rule_changes`：最近一周规则变更次数。
- `safety_failures`：是否出现规则冲突导致的安全失败。
- `owner_showcase_choice`：owner 是否主动选择规则治理展示路线。

输出：

```python
{
    "should_enter_rg2": False,
    "triggered_reasons": [],
    "checked_conditions": {
        "active_rules_count_gt_20": False,
        "weekly_rule_changes_gte_3": False,
        "safety_failures": False,
        "owner_showcase_choice": False,
    },
    "decision_summary": (
        "RG2-full is not currently triggered; remain on RG1-lite."
    ),
}
```

## 五、核心流程

1. 严格验证两个计数是非负整数。
2. 严格验证两个开关是真正的布尔值。
3. 按固定顺序检查四项条件。
4. 把所有命中条件转换为稳定 trigger reason。
5. 只要命中一项，`should_enter_rg2` 就为 true。
6. owner 单独触发时，summary 明确说明这是主动展示选择。
7. 返回完整检查结果，不执行 T024。

## 六、关键代码理解

整数校验：

```python
if not isinstance(value, int) or isinstance(value, bool):
    raise TypeError(...)
```

Python 中 `True` 也是 `int` 的子类，所以必须额外排除，否则 `active_rules_count=True` 会被错误当成 1。

全部原因保留：

```python
triggered_reasons = [
    reason_by_condition[condition]
    for condition, triggered in checked_conditions.items()
    if triggered
]
```

它遍历固定顺序的条件，收集每一个命中项，而不是遇到第一个就停止。

当前判断：

```python
should_enter_rg2 = bool(triggered_reasons)
```

没有原因就是 false；存在至少一个原因就是 true，行为简单且确定。

owner 可以尝试手写：把 active rules 从 20 改为 21，观察结果从 false 变为 true 的小测试。

## 七、测试与验证

```text
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_governance_trigger.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_policy_engine.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
21 passed
18 passed
12 passed
360 passed
```

专项测试覆盖四种单独触发、多个条件同时触发、20/2/3 边界、负数、浮点、字符串、`bool` 冒充整数和非布尔开关。

## 八、当前项目判断

2026-06-15 快照：

```text
active_rules_count = 4
weekly_rule_changes = 1
safety_failures = false
owner_showcase_choice = false
```

四项条件均未触发，所以当前继续 RG1-lite，不进入 T024。

这不是永久决定。规则数量、变更频率、安全记录或 owner 路线选择变化后，应重新运行 checker。

## 九、边界与风险

- checker 不自动扫描 Git 历史或 catalog；调用方必须提供可信的治理指标。
- 本轮没有实现 Registry、Linter 或 Diff。
- owner showcase 是主动路线选择，不代表自然复杂度已经达到 RG2-full。
- checker 不接入 M0 workflow，也不影响 final `evidence_status`。

## 十、owner 大白话总结

这轮做的是“要不要升级规则治理”的门槛检查。
项目规则少且稳定时，不继续堆重型治理工具。
任何一个明确条件命中，都建议进入 RG2-full。
多个条件命中时会全部记录，不会只报第一个。
当前只有 4 条规则，没有安全失败，也没有展示路线选择。
所以现在继续 RG1-lite，但未来可以重新判断。

## 十一、更新记录与下一步

- `PROGRESS.md`：已更新。
- `DECISIONS.md`：新增 ADR-015，记录当前不进入 RG2-full。
- `GLOSSARY.md`：已更新。
- 教学复盘：本文件。

T024 是条件任务。由于当前 trigger 为 false，本轮停止，不进入 T024。
