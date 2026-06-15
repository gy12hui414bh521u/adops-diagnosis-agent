# T027 教学复盘：Evidence Selector + A0 Template Diagnosis Q&A

## 一、本轮任务总览

任务 ID：T027

所属阶段：M1.5 Analyst Layer。

一句话总结：让系统在不使用 LLM 的情况下，从当前 case 的现有证据中挑出相关
内容，并用固定模板回答六类高频追问。

## 二、为什么要先做模板版

未来可以比较 template 与 LLM 的效果，但必须先有一个安全、确定、零 API 成本
的 baseline。否则无法判断 LLM 是否真的改善 coverage/usefulness，还是只是说得
更长。

```text
question + runtime-visible artifacts
  -> Evidence Selector
  -> A0 deterministic template
  -> T026 AnalystVerifier
  -> answer or controlled unanswerable
```

## 三、对应规格与路线图

- SPEC §6.2.6：诊断后追问链路。
- SPEC §8.5：Diagnosis Q&A 的 A0/A1 验收边界。
- ROADMAP T027：Evidence Selector + A0 Template Diagnosis Q&A。

本轮只完成 A0 baseline。没有进入 Planner 或 LLM-assisted variant。

## 四、修改文件

新增：

- `src/adops_agent/analyst/evidence_selector.py`：问题分类和上下文选择。
- `src/adops_agent/analyst/diagnosis_qa_template.py`：固定模板回答。
- `tests/test_diagnosis_qa_template.py`：高频问题、安全边界和确定性测试。
- `docs/session_reviews/T027_diagnosis_qa_template_review.md`：本复盘。

修改：

- `PROGRESS.md`：记录 T027 状态与验证结果。
- `GLOSSARY.md`：增加 `answerability` 的 owner-facing 解释。

没有修改：

- T026 schemas/verifier；
- workflow、control、tools、runbooks、EvidenceGate、Policy Engine；
- claims、actions、reports、configs；
- SPEC、ROADMAP、DECISIONS。

超过 5 个文件已由 owner 明确批准。

## 五、Evidence Selector 如何工作

### 输入

```text
question
evidence
claims
safe_actions
```

每条 evidence、claim、action 必须有已有 ID。selector 会检查 duplicate ID 和
hidden/eval metadata。

### 问题类型

```text
cpa_why
driver_comparison
data_quality
evidence_support
safe_action
answerability
unknown
```

分类使用固定英文/中文关键词，不做语义推理。

### 选择原则

- CPA 为什么上涨：选择 metric driver 和 CPA evidence。
- CPC/CVR 对比：选择 driver 及 CPA/CPC/CVR evidence。
- data quality：只选择 data_quality_checker evidence。
- evidence 支撑：选择当前全部 runtime-visible evidence。
- safe action：选择输入 actions 及其 supporting evidence。
- answerability：查看当前是否存在 runtime-visible evidence。
- unknown：不选择上下文，交给模板拒答。

返回值是 defensive copy。修改 selector 输出不会污染原始 evidence。

## 六、Template Q&A 如何工作

### Driver 问题

只识别已有：

```text
CVR_DROP
CPC_INCREASE
MIXED_DRIVER
```

如果只有 CPA 数值但没有 metric-driver evidence，模板不会自己推导原因，而是
返回 `unanswerable`。

### Data-quality 问题

只复述 evidence 已有状态：

```text
normal
suspicious
insufficient_signal
```

回答明确限制为 reported-conversion signal，不声明 tracking 已确认损坏。

### Safe-action 问题

action 必须同时满足：

```text
来自输入 safe_actions
  +
supporting_evidence_ids 指向当前真实 evidence
```

模板只返回建议结构，不执行 action。

### Unknown 或证据不足

统一输出 T026 允许的 fact-free refusal：

```text
Available evidence is insufficient to answer this question.
```

同时：

```text
answerability = unanswerable
supporting_evidence_ids = []
related_action_ids = []
```

## 七、为什么输出一定要再过 Verifier

模板是确定性代码，但仍可能因未来修改引入错误。返回前执行：

```python
verification = verify_diagnosis_qa_output(
    output,
    analyst_input=analyst_input,
)
```

如果引用不存在、出现 forbidden action、强因果语言或 hidden metadata，
`answer_diagnosis_question` 会失败，不会把输出交给调用方。

这体现了两层保护：

```text
模板尽量只生成合法内容
  +
Verifier 独立检查最终结果
```

## 八、输入输出示例

输入问题：

```text
Why did CPA increase?
```

已有 evidence：

```python
{
    "evidence_id": "ev_metric_driver_cvr_drop",
    "source_tool": "metric_driver_analyzer",
    "metric_driver": "CVR_DROP",
}
```

输出：

```python
{
    "answer": (
        "Existing metric evidence identifies CVR_DROP as the metric-level "
        "driver associated with the CPA increase."
    ),
    "answerability": "answerable",
    "supporting_evidence_ids": ["ev_metric_driver_cvr_drop"],
    "related_action_ids": [],
    "limitations": [
        "Metric-level association does not establish a business cause."
    ],
}
```

## 九、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_diagnosis_qa_template.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
focused: 21 passed
full suite: 410 passed in 1.30s
```

覆盖：

- CPA/CVR driver；
- CPC increase 与 mixed driver；
- data-quality risk；
- safe action grounding；
- evidence ID 列表；
- 缺 driver 与未知问题拒答；
- nested missing ID 不会被升级成真实引用；
- forbidden action；
- forbidden causal language；
- hidden/eval metadata；
- answerability；
- deterministic output 与输入不变；
- defensive copies；
- 无 LLM/DeepSeek/workflow/control 依赖。

## 十、安全边界

本轮没有：

- 计算新指标或诊断新 driver；
- 新增 evidence、claim 或 action；
- 修改 final evidence_status 或 safe_actions；
- 使用 LLM、DeepSeek 或 provider adapter；
- 实现 Planner；
- 修改 workflow/control/tools/runbooks；
- 进入 T024、T025、T028 或 T029。

已知限制：

- 问题分类是小型关键词 baseline，不覆盖开放式自然语言。
- 模板只覆盖高频类型，不负责长尾问答。
- `answerable` 表示当前模板有 evidence 支撑，不表示统计显著或因果确认。

## 十一、owner 应能复述

```text
Evidence Selector 只挑已有资料，不创造资料。
Template Q&A 用固定句式回答高频问题，不使用 LLM。
证据不足就 unanswerable，所有输出还要再过 AnalystVerifier。
```

可以尝试的练习：

1. 给一个 `CVR_DROP` evidence，手写对应 Q&A output。
2. 删除 driver evidence，判断为什么必须变成 `unanswerable`。
3. 给 action 填一个不存在的 supporting evidence_id，观察它不会被推荐。

## 十二、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：新增 answerability。
- `DECISIONS.md`：无新决策。
- 教学复盘：已保存到本文件。

下一项 ROADMAP 是 T028 A0 Template Investigation Planner。本轮提交后停止，
等待 owner 验收，不自动进入。
