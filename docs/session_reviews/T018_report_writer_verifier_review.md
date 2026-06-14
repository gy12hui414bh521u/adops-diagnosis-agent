# T018 教学复盘：实现 Report Writer 与 Report Verifier

## 一、本轮任务总览

任务 ID：T018

所属阶段：M0-E Runbooks / Workflow / Evaluation。

对应规格：`SPEC.md` Report 约束、Report Writer / Verifier；`ROADMAP.md` T018。

一句话总结：把已有 evidence、claims 和 safe actions 按固定模板排成可读报告，再用机械校验器阻止悬空引用、强因果结论、危险动作和隐藏信息泄漏。

## 二、为什么要做

T014-T017 已经能产生结构化诊断产物，但人需要一个可读出口：

```text
Runbook output
  -> deterministic Report Writer
  -> structured readable report
  -> Report Verifier
  -> valid / errors
```

报告层最容易把“候选”写成“确认”，或引用不存在的 ID。T018 的目标是让报告忠实转述，而不是重新分析。

## 三、修改文件

- `src/adops_agent/agent/report_writer.py`：固定模板报告渲染。
- `src/adops_agent/agent/report_verifier.py`：机械引用、安全措辞和泄漏检查。
- `tests/test_report_writer.py`：CPA、data quality、fallback、确定性和输入隔离测试。
- `tests/test_report_verifier.py`：合法报告、悬空引用、强因果、危险动作和泄漏测试。
- `GLOSSARY.md`：补充 deterministic report、Report Verifier、unsupported reference、forbidden claim。
- `PROGRESS.md`：记录 T017 关闭、T018 完成和 T019 未开始。
- `docs/session_reviews/T018_report_writer_verifier_review.md`：本教学复盘。

7 个文件均在 owner 明确批准范围内。没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

Report Writer 输入：

```python
write_report(
    evidence=[...],
    claims=[...],
    safe_actions=[...],
    runbook_trace=[...],
    evidence_status_candidate="sufficient",
)
```

输出：

```python
{
    "report_id": "rpt_deterministic_template_v1",
    "report_type": "deterministic_template",
    "summary": "...",
    "claim_sections": [...],
    "action_sections": [...],
    "evidence_references": [...],
    "runbook_trace": [...],
    "evidence_status_candidate": "...",
    "boundary_note": "...",
}
```

Verifier 输入报告和三组来源记录，输出：

```python
{
    "valid": True,
    "errors": [],
    "checked_evidence_ids": [...],
    "checked_claim_ids": [...],
    "checked_action_ids": [...],
}
```

## 五、核心代码流程

### Report Writer

1. 验证输入都是 mapping 序列，并递归拒绝 hidden/eval metadata。
2. defensive copy 输入，避免报告生成污染上游对象。
3. supported claims 的 statement 原样组成摘要。
4. 无 supported claim 时使用固定 unsupported 摘要。
5. 复制允许的 claim/action 字段和全部输入 evidence IDs。
6. 原样保留 runbook trace 与 evidence_status_candidate。
7. 调用 Report Verifier；未通过则拒绝返回报告。

### Report Verifier

1. 建立输入 evidence_id、claim_id、action_id 集合。
2. 递归收集报告中的全部引用 ID。
3. 拒绝来源集合中不存在的引用。
4. 拒绝危险 action ID 和危险动作措辞。
5. 拒绝 confirmed/root-cause/caused 等强因果措辞。
6. 拒绝 final evidence_status 字段或自由文本表达。
7. 拒绝 hidden/eval metadata key 或字段名文本泄漏。
8. 返回确定性的 error codes，不产生新诊断。

## 六、关键实现解释

### 1. 摘要只来自已有 claim

```python
supported_statements = [
    claim.get("statement")
    for claim in claims
    if claim.get("allowed_in_report") is True
]
```

Writer 不读取 evidence 数值重新写结论，只使用 Claim Builder 已批准的 statement。

### 2. unsupported 时不硬写诊断

```python
return (
    "No supported diagnostic claim is available from the supplied "
    "runtime artifacts."
)
```

如果没有可报告 claim，模板明确说没有受支持结论，不猜原因。

### 3. 引用必须来自输入

```python
unsupported_evidence = sorted(report_evidence_ids - evidence_ids)
```

报告引用集合减去输入集合，如果还有 ID，就说明出现悬空引用。

### 4. candidate 不能升级成 final

```python
if _contains_key(report, "evidence_status"):
    errors.append(...)
```

Verifier 允许 `evidence_status_candidate`，但拒绝 final `evidence_status`，自由文本中的最终状态表达也会被拒绝。

## 七、测试与验证

运行命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_report_writer.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_report_verifier.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

最终结果：

```text
17 passed in 0.07s
27 passed in 0.09s
267 passed in 0.73s
```

专项测试覆盖：

- CPA Spike 正常报告；
- data-quality risk 报告及安全 action IDs；
- fallback/unsupported 保守报告；
- evidence_id、claim_id、action_id 保留；
- 合法报告通过；
- 不存在的 evidence/action/claim 引用被拒绝；
- confirmed root cause、tracking broken、device caused decline 被拒绝；
- 危险动作 ID 和自由文本被拒绝；
- final evidence_status 的 key 和文本表达被拒绝；
- 11 个 hidden/eval 字段的结构和文本泄漏被拒绝；
- Writer 不修改输入、不新增 artifact、不使用 LLM/prompt；
- Verifier 不做诊断决策。

## 八、边界与风险

- Verifier 是机械检查，不证明 claim 推理正确。
- 禁止措辞当前使用 M0 固定词组，后续语言变体增加时需要扩展测试。
- 报告是结构化模板，不追求自然语言丰富度。
- `evidence_status_candidate` 仍不是最终 evidence status。
- 没有实现 T019 workflow、EvidenceGate、PolicyEngine 或 Rule Governance。

## 九、owner 需要理解

Report Writer 像“排版员”，Report Verifier 像“出稿前的机械审校”。

owner 应能复述：

```text
Writer 只能转述已有 claim 和 action。
Verifier 检查引用与越界，不重新判断诊断。
candidate 不能在报告里升级成 final。
报告里不能出现隐藏答案或危险动作。
```

可以尝试手写的小练习：

1. 写一个集合差检查，找出不存在的 evidence IDs。
2. 解释为什么 Writer 不应直接读取 evidence 数值写新结论。
3. 区分 `evidence_status_candidate` 与 final `evidence_status`。

## 十、项目原则检查

- rules-first：模板与校验均为确定性代码。
- evidence-grounded：全部引用必须来自输入。
- claim-controlled：摘要只来自 allowed claim statement。
- safe action：只渲染输入 safe_actions，不生成或执行动作。
- leakage firewall：结构和自由文本都检查 hidden/eval metadata。
- scope control：未实现 T019、EvidenceGate、PolicyEngine、Rule Governance 或 LLM。

## 十一、下一步

ROADMAP 下一任务是 T019 M0 Workflow Runner。

本轮停止在 T019 之前，等待 owner 验收和下一轮批准。
