# T014 教学复盘：实现 Claim Templates 与 Claim Builder

## 一、本轮任务总览

任务 ID：T014

所属阶段：M0-D Evidence / Claim / Action。

对应规格：`SPEC.md` §19.3 Claim Schema、§19.4 Claim Templates、§28 M0-Step5；`ROADMAP.md` T014。

一句话总结：把已经存在的 runtime evidence 放进预先批准的句式中，生成可追踪、不可自由发挥的结构化 claim。

## 二、为什么要做

Evidence Store 解决“证据放在哪里”，Claim Builder 解决“证据允许被说成什么”：

```text
T009/T010 runtime evidence
  -> T013 Evidence Store
  -> T014 Claim Template match
  -> 结构化 claim 或 unsupported_pattern
  -> T015 safe action（本轮未实现）
```

如果直接自由拼接自然语言，系统可能读反数值方向、引用不存在的证据，或把指标相关性升级成业务根因。模板把允许表达的范围提前固定下来。

## 三、修改文件

- `configs/claim_templates.yaml`：声明两种允许的 claim pattern、匹配条件、必需字段和固定 statement。
- `src/adops_agent/evidence/claim_templates.py`：读取并最小校验 YAML 模板。
- `src/adops_agent/evidence/claim_builder.py`：校验证据、匹配模板、读取 evidence 值、生成 claim 或安全降级。
- `tests/test_claim_builder.py`：覆盖正常 claim、unsupported、引用、方向、隐藏字段和禁止输出。
- `GLOSSARY.md`：补充 Claim Template、unsupported_pattern、supporting_evidence_ids。
- `PROGRESS.md`：记录 T013 关闭、T014 完成和 T015 未开始。
- `docs/session_reviews/T014_claim_builder_review.md`：本教学复盘。

本轮 7 个文件均由 owner 明确批准。没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入是 T009 或 T010 产生的 runtime-visible evidence 列表。例如：

```python
{
    "evidence_id": "ev_metric_driver_cvr_drop",
    "source_tool": "metric_driver_analyzer",
    "metric_driver": "CVR_DROP",
    "cpa_change_pct": 0.50,
    "cvr_change_pct": -0.40,
}
```

匹配成功时输出：

```python
{
    "claim_id": "clm_cpa_driver_cvr_drop",
    "claim_type": "metric_driver",
    "statement": "CPA increased by 50.0%, while CVR decreased by 40.0%. ...",
    "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
    "template_id": "cpa_driver_cvr_drop",
    "allowed_in_report": True,
}
```

不能安全匹配时输出：

```python
{
    "claim_type": "unsupported_pattern",
    "allowed_in_report": False,
    "unsupported_reason": "...",
}
```

## 五、核心流程

1. 检查输入是否为 evidence 序列。
2. 检查每条 evidence 的 `evidence_id` 和 `source_tool`。
3. 递归拒绝 hidden/eval metadata。
4. 加载并校验 YAML 中的模板。
5. 按 `source_tool` 和模板 `match` 条件寻找 evidence。
6. 检查模板要求的数值字段是否存在。
7. 检查 CPA 必须上升、CVR 必须下降，不接受相反方向。
8. 只把 evidence 中已有值格式化后填入固定 statement。
9. claim 只引用直接匹配且确实存在于输入中的 evidence ID。
10. 任一步不满足时返回 `unsupported_pattern`，而不是硬凑结论。

## 六、关键代码解释

### 1. 模板匹配

```python
if record.get("source_tool") != template["source_tool"]:
    return False
return all(
    record.get(field) == expected
    for field, expected in template["match"].items()
)
```

先限制 evidence 来源工具，再检查模板声明的 pattern。这样 data-quality evidence 不会误套 metric-driver 模板。

### 2. 方向保护

```python
if (
    not isinstance(value, (int, float))
    or isinstance(value, bool)
    or (direction == "increase" and value <= 0)
    or (direction == "decrease" and value >= 0)
):
    return None
```

模板虽然写着 “increased/decreased”，但只有 evidence 的变化率符号与文字一致时才允许生成。方向不一致就降级。

### 3. 引用保护

```python
"supporting_evidence_ids": [evidence_id]
```

这里只引用当前输入中直接匹配的 evidence。不会照抄 evidence 内部的下游 ID，因为那些 ID 可能没有随本次输入提供。

## 七、支持的两种 claim

### CVR driver claim

表达范围：

```text
CPA 上升在指标层面可由 CVR 下降解释。
```

它不表示 landing page、audience、creative 或其他业务因素已经被证明。

### Data-quality risk claim

表达范围：

```text
reported conversions 存在数据质量风险，不宜只基于该信号下优化结论。
```

它不表示 tracking 已确认损坏，也不输出最终 `evidence_status`。

## 八、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_claim_builder.py
```

结果：`22 passed in 0.11s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`140 passed in 0.32s`。

测试证明：

- CVR driver claim 使用 evidence 中的数值与方向。
- data-quality claim 使用保守措辞。
- 未知 pattern 和缺失字段会安全降级。
- 错误方向不会套用模板。
- claim 不引用输入中不存在的 evidence ID。
- hidden/eval metadata 被递归拒绝。
- 输出没有 root cause、final evidence_status、confidence、action 或 action_id。
- 实现没有使用 LLM。

## 九、边界与风险

- 当前只支持两个 M0 模板，不支持 CPC_INCREASE、MIXED_DRIVER 或 segment claim。
- `allowed_in_report=true` 只表示模板和输入匹配，不是最终 policy 决定。
- Builder 不判断 evidence 本身的分析是否正确；它只保证表达受模板约束。
- YAML 只是一份小型模板配置，不是 Rule Governance 或 PolicyEngine。
- claim ID 按 template ID 确定性生成；当前每次调用只返回一条 claim。

## 十、owner 需要理解

```text
Claim Builder 不是分析工具。
它不发现原因，也不选择动作。
它只把已有 evidence 放进允许的句式。
能匹配就生成可追踪 claim，不能匹配就明确拒绝。
```

建议 owner 能自己复述或手写：

1. 为什么 claim 的数值必须来自 evidence。
2. 为什么 CVR_DROP 只能叫 metric-level explanation。
3. 为什么 `supporting_evidence_ids` 必须存在。
4. 一个“匹配失败就返回 unsupported”的简单分支。

## 十一、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：已补充必要术语。
- `DECISIONS.md`：无新架构决策，不修改。
- Session review：已保存到本文件。
- 下一任务：T015 Safe Action Catalog 与 Action Selector。
- 当前状态：停止在 T015 之前，不进入 T015。
