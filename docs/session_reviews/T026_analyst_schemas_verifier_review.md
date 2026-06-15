# T026 教学复盘：Analyst Schemas + Analyst Verifier

## 一、本轮任务总览

任务 ID：T026

所属阶段：M1.5 Analyst Layer foundation。

一句话总结：先规定未来 Diagnosis Q&A 和 Investigation Planner 的输入输出
长什么样，再建立一个只做机械安全检查的 AnalystVerifier。

## 二、为什么要做

后续 T027/T028 会产生面向人的回答和排查步骤。如果没有固定契约，不同实现
可能使用不同字段，也可能引用不存在的 evidence 或不安全 action。

本轮先建立边界：

```text
runtime-visible context
  -> future Q&A / Planner implementation
  -> structured Analyst output
  -> AnalystVerifier
  -> passed or structured errors
```

Verifier 不回答问题，也不制定计划。它像门口检查员，只验证输出有没有越界。

## 三、对应规格与路线图

- SPEC §8.5：Diagnosis Q&A 输入输出与引用约束。
- SPEC §8.6：Investigation Planner 步骤、安全动作和 evidence 绑定。
- SPEC §18A.7：AnalystVerifier 的机械检查职责。
- ROADMAP T026：定义四类契约并实现 Analyst verifier。

本轮没有进入 T027 的模板 Q&A，也没有进入 T028 的模板 Planner。

## 四、修改文件

新增：

- `src/adops_agent/analyst/__init__.py`：Analyst package 的公开入口。
- `src/adops_agent/analyst/analyst_schemas.py`：四类输入输出契约和 plan step。
- `src/adops_agent/analyst/analyst_verifier.py`：机械 schema、引用和安全检查。
- `tests/test_analyst_verifier.py`：合法、非法和边界测试。
- `docs/session_reviews/T026_analyst_schemas_verifier_review.md`：本教学复盘。

修改：

- `PROGRESS.md`：记录 T026 完成状态、范围和测试结果。

没有修改：

- workflow、tools、runbooks、EvidenceGate、Policy Engine；
- T021 Controlled LLM Report Writer 和 T023.8 DeepSeek adapter；
- configs、SPEC、ROADMAP、DECISIONS；
- `GLOSSARY.md`，现有 AnalystVerifier 解释已足够。

本轮超过 5 个文件已经 owner 明确批准。

## 五、Schema 是什么

Schema 是一份结构合同。它规定字段名和字段类型，不负责生成内容。

### DiagnosisQAInput

```text
question
evidence
claims
safe_actions
runbook_trace
evidence_status
```

这些都是 runtime-visible context。输入不包含 ground truth、scenario_id 或
injection_window。

### DiagnosisQAOutput

```text
answer
answerability
supporting_evidence_ids
related_action_ids
limitations
```

`answerability` 只有三种：

- `answerable`
- `partially_answerable`
- `unanswerable`

可回答或部分可回答时必须引用 evidence。部分可回答必须说明 limitation。
不可回答时使用受控的 fact-free refusal，不允许趁拒答时塞入新事实。

### InvestigationPlanInput

```text
diagnosis_type
evidence_status
evidence
claims
safe_actions
```

### InvestigationPlanOutput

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

`action_id` 可以为空，但如果存在，必须来自输入的 safe actions。每一步都必须
绑定至少一个 evidence_id。

## 六、Verifier 核心流程

### Diagnosis Q&A

```text
1. 检查 input/output 是否是 mapping。
2. 检查 output 是否只有规定字段。
3. 从输入 evidence 和 safe_actions 建立合法 ID 集合。
4. 检查所有 evidence/action 引用是否存在。
5. 检查 answerability 与引用、limitations 是否一致。
6. 检查 hidden metadata、强因果措辞和危险动作。
7. 返回 passed/errors/warnings。
```

### Investigation Planner

```text
1. 检查顶层字段和非空 steps。
2. 逐步检查 step/title/why/risk_notes。
3. 要求每一步至少引用一个合法 evidence_id。
4. 可选 action_id 必须来自 safe_actions。
5. 拒绝危险动作、hidden metadata 和强因果措辞。
6. 返回 passed/errors/warnings。
```

Verifier 不修改、不修复、不补全传入对象。

## 七、关键代码解释

### 1. TypedDict 契约

```python
class DiagnosisQAOutput(TypedDict):
    answer: str
    answerability: Answerability
    supporting_evidence_ids: list[str]
    related_action_ids: list[str]
    limitations: list[str]
```

`TypedDict` 让开发者和类型检查工具知道普通 dict 应包含哪些字段。它不会引入
第三方 schema 库，也不会自动生成回答。

### 2. 引用检查

```python
unknown_evidence = sorted(set(referenced_evidence) - evidence_ids)
```

输出引用集合减去输入合法集合，剩余值就是不存在的引用。Verifier 只报告错误，
不会替换 ID。

### 3. 结构化结果

```python
return {
    "passed": not errors,
    "errors": deepcopy(errors),
    "warnings": deepcopy(warnings or []),
}
```

调用方能稳定判断是否通过，也能读取明确 error code。返回 defensive copy，
避免外部代码意外改写内部错误列表。

## 八、输入与输出示例

合法 Q&A output：

```python
{
    "answer": "The reported conversion signal has a documented risk.",
    "answerability": "answerable",
    "supporting_evidence_ids": ["ev_quality_001"],
    "related_action_ids": ["do_not_execute_budget_change"],
    "limitations": [],
}
```

Verifier result：

```python
{"passed": True, "errors": [], "warnings": []}
```

引用不存在的 ID 时：

```python
{
    "passed": False,
    "errors": [
        {
            "code": "unsupported_evidence_reference",
            "message": "output references unknown evidence_id: ev_missing",
        }
    ],
    "warnings": [],
}
```

## 九、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_analyst_verifier.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
focused: 14 passed
full suite: 389 passed in 1.22s
```

测试覆盖：

- 合法 Q&A 和 Planner；
- 不存在的 evidence_id/action_id；
- action 即使被错误放进 safe_actions，仍会被危险动作 denylist 拒绝；
- confirmed/tracking/device 强因果语言；
- hidden/eval metadata；
- malformed output 的结构化失败；
- fact-free unanswerable；
- Planner step 缺少 evidence；
- verifier 不修改输入；
- verifier 不依赖 LLM、workflow、tools、runbooks 或 control modules。

## 十、安全边界

本轮没有：

- 实现 Diagnosis Q&A 或 Investigation Planner；
- 调用 DeepSeek 或其他 LLM；
- 生成 evidence、claim 或 action；
- 修改 final `evidence_status` 或 safe_actions；
- 调用 workflow、tools、runbooks、EvidenceGate 或 Policy Engine；
- 读取 hidden/eval metadata；
- 进入 T024、T025、T027、T028 或 T029。

## 十一、owner 应能复述

```text
Schema 规定 Analyst 输入输出的固定格式。
AnalystVerifier 只检查引用、安全语言和结构是否合规。
它不回答问题、不制定计划，也不能改变诊断、状态或动作。
```

可以尝试自己手写的小练习：

1. 写一个 `answerability=unanswerable` 的合法 output。
2. 把 evidence_id 改成不存在的值，观察 verifier error code。
3. 给 Planner step 删除 evidence_ids，观察它被拒绝。

## 十二、更新记录与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：无需更新。
- `DECISIONS.md`：无新决策，不更新。
- 教学复盘：已保存到本文件。

下一项 ROADMAP 是 T027 Evidence Selector + A0 Template Diagnosis Q&A，但本轮
完成后停止，等待 owner 验收，不自动进入。
