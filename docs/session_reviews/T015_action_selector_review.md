# T015 教学复盘：实现 Safe Action Catalog 与 Action Selector

## 一、本轮任务总览

任务 ID：T015

所属阶段：M0-D Evidence / Claim / Action。

对应规格：`SPEC.md` §20.1 Allowlist 为主、§20.2 MVP Safe Action Catalog、§28 M0-Step5；`ROADMAP.md` T015。

一句话总结：建立一个封闭的安全动作清单，并让选择器只根据 runtime-visible signals 返回低风险建议，绝不执行真实广告操作。

## 二、为什么要做

T014 已经能生成受证据约束的 claim，但诊断系统还需要把“下一步建议”限制在安全范围内：

```text
runtime evidence
  -> template-backed claims
  -> T015 Safe Action Selector
  -> allowlisted recommendations only
  -> T016 Runbook（本轮未实现）
```

allowlist 是主防线。只写 forbidden list 不够，因为未来可能出现新的危险动作名称；封闭清单意味着“没有明确批准的动作一律不能输出”。

## 三、修改文件

- `configs/action_catalog.yaml`：5 个允许的调查或安全保护动作。
- `src/adops_agent/evidence/action_catalog.py`：读取并严格校验 catalog。
- `src/adops_agent/evidence/action_selector.py`：根据 claims/evidence 选择建议。
- `tests/test_action_selector.py`：覆盖 allowlist、forbidden actions、data quality、unsupported、追踪和 leakage。
- `GLOSSARY.md`：补充 Safe Action、Action Selector、forbidden action。
- `PROGRESS.md`：记录 T014 关闭、T015 完成和 T016 未开始。
- `docs/session_reviews/T015_action_selector_review.md`：本教学复盘。

7 个文件均由 owner 明确批准。没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入可以是 T014 claim：

```python
{
    "claim_id": "clm_reported_conversion_data_quality_risk",
    "claim_type": "data_quality_risk",
    "supporting_evidence_ids": ["ev_data_quality_suspicious"],
}
```

也可以直接包含 T010 runtime evidence：

```python
{
    "evidence_id": "ev_data_quality_suspicious",
    "source_tool": "data_quality_checker",
    "data_quality_status": "suspicious",
    "candidate_status": "data_quality_blocked",
}
```

输出只是建议记录：

```python
{
    "action_id": "check_tracking_setup",
    "action_type": "investigation",
    "risk": "low",
    "requires_human_execution": True,
    "description": "Check the reported-conversion tracking setup.",
    "supporting_claim_ids": ["clm_reported_conversion_data_quality_risk"],
    "supporting_evidence_ids": ["ev_data_quality_suspicious"],
}
```

没有执行函数、API endpoint、账户 ID 或执行结果。

## 五、核心流程

1. 校验 claims/evidence 是 runtime-visible mappings。
2. 递归拒绝 hidden/eval metadata。
3. 加载 YAML catalog。
4. 用代码内固定 allowlist 再校验所有 action IDs。
5. data-quality risk/blocked 优先选择 tracking 检查和预算保护。
6. unsupported/insufficient signal 选择延长观察窗口。
7. 普通受支持 claim 若没有 T015 明确映射，则返回空列表，不发明动作。
8. 输出 catalog 字段及真实的 claim/evidence 来源 ID。

## 六、关键代码解释

### 1. 封闭 allowlist

```python
APPROVED_ACTION_IDS = frozenset(
    {
        "check_tracking_setup",
        "check_conversion_mapping",
        "do_not_execute_budget_change",
        "extend_observation_window",
        "escalate_to_human_review",
    }
)
```

YAML 不是自由扩展入口。配置中的每个 action ID 仍必须出现在这组代码批准值中。

### 2. Data-quality 优先映射

```python
DATA_QUALITY_ACTION_IDS = (
    "check_tracking_setup",
    "check_conversion_mapping",
    "do_not_execute_budget_change",
)
```

数据质量可疑时先检查 tracking 和 conversion mapping，并明确不基于当前信号调整预算。

### 3. 建议结构，不是执行

```python
actions.append(
    {
        "action_id": action_id,
        "action_type": action["action_type"],
        "risk": action["risk"],
        "requires_human_execution": action["requires_human_execution"],
        "description": action["description"],
    }
)
```

代码只组装字典。它不导入广告 SDK，不发送 HTTP 请求，也没有 `execute` 方法。

## 七、允许与禁止

允许：

- `check_tracking_setup`
- `check_conversion_mapping`
- `do_not_execute_budget_change`
- `extend_observation_window`
- `escalate_to_human_review`

禁止：

- `pause_campaign`
- `increase_budget`
- `decrease_budget`
- `change_bid`
- `change_bid_strategy`
- `exclude_audience`
- `turn_off_ads`

“不要改预算”是安全保护建议，不是预算执行动作。

## 八、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_action_selector.py
```

结果：`28 passed in 0.14s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`168 passed in 0.41s`。

测试证明：

- catalog 只加载固定 allowlist。
- 7 个明确 forbidden actions 全部被拒绝。
- 未知动作即使标为 low risk 也被拒绝。
- data-quality risk 返回三个优先安全动作。
- unsupported/insufficient signal 返回延长观察窗口。
- 普通 claim 不会触发未定义动作。
- action IDs 和顺序确定可复现。
- 输出不含 final evidence_status 或 policy decision。
- 11 个 hidden/eval 字段被递归拒绝。
- selector 不包含 HTTP、LLM、Analyst 或执行依赖。

## 九、边界与风险

- 当前选择器只实现 T015 明确要求的两类映射，不覆盖所有未来 claim 类型。
- `escalate_to_human_review` 已在 catalog 中，但本轮没有新增自动升级规则。
- catalog 是安全动作清单，不是 Rule Catalog，也没有 rule_id、priority 或 policy trace。
- `requires_human_execution` 只是元数据，不会触发执行。
- 当前函数每次重新加载小型 YAML；M0 数据量很小，可接受。

## 十、owner 需要理解

```text
Action Catalog 决定哪些建议有资格出现。
Action Selector 只能从 Catalog 里挑选。
选择动作不等于执行动作。
data quality 可疑时先查 tracking，并保护预算不被误调。
证据不足时先多观察，不硬给优化建议。
```

建议 owner 能自己复述或手写：

1. 为什么 allowlist 比 blacklist 更安全。
2. data-quality risk 对应哪三个动作。
3. unsupported pattern 为什么映射到延长观察窗口。
4. 一个“action_id 不在 allowlist 就抛错”的判断。

## 十一、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：已补充必要术语。
- `DECISIONS.md`：无新架构决策，不修改。
- Session review：已保存到本文件。
- 下一任务：T016 CPA Spike Runbook。
- 当前状态：停止在 T016 之前，不进入 T016。
