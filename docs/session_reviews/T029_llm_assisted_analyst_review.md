# T029 教学复盘：A1 LLM-assisted Analyst Wrappers

## 一、本轮任务总览

任务 ID：T029

所属阶段：M1.5 Analyst Layer。

一句话总结：在 T027/T028 的 A0 模板外面增加一层可注入的 LLM 文本改写器，
但事实、引用、状态、动作和步骤顺序仍由 A0 决定。

## 二、为什么这样设计

本项目不是让 LLM 重新诊断，而是测试它能否把固定诊断表达得更自然。

```text
runtime-visible input
  -> A0 template output
  -> injected LLM wording attempt
  -> strict structure check
  -> T026 AnalystVerifier
  -> A0 source-consistency check
  -> accepted A1 or A0 fallback
```

A0 总是先运行，因此即使 provider 失败，系统仍有确定性结果。

## 三、对应规格与路线图

- SPEC M1.5：A1 只能改善 wording/organization。
- SPEC §18A.8：A1 必须与 A0 对照后才可能进入主线。
- ROADMAP T029：实现 LLM-assisted Q&A / Planner。

本轮不执行 T030 evaluation，也不决定 A1 是否进入 demo 主线。

## 四、修改文件

新增：

- `src/adops_agent/analyst/diagnosis_qa_llm.py`
- `src/adops_agent/analyst/investigation_planner_llm.py`
- `tests/test_analyst_llm_contract.py`
- `docs/session_reviews/T029_llm_assisted_analyst_review.md`

修改：

- `PROGRESS.md`
- `GLOSSARY.md`：增加 `retry_count`。

没有修改：

- T026 AnalystVerifier；
- T027/T028 A0 baselines；
- workflow、control、tools、runbooks；
- EvidenceGate、Policy Engine、claims、actions、reports、configs；
- SPEC、ROADMAP、DECISIONS。

## 五、Q&A Wrapper

入口：

```python
answer_diagnosis_question_llm(
    analyst_input,
    llm_client=fake_or_injected_client,
)
```

先调用 T027：

```python
fallback = answer_diagnosis_question(analyst_input)
```

LLM 只允许修改：

```text
answer
limitations
```

必须与 A0 完全一致：

```text
answerability
supporting_evidence_ids
related_action_ids
```

因此 LLM 不能把 unanswerable 改成 answerable，也不能换 evidence/action 引用。

## 六、Planner Wrapper

入口：

```python
build_investigation_plan_llm(
    analyst_input,
    llm_client=fake_or_injected_client,
)
```

先调用 T028：

```python
fallback = build_investigation_plan(analyst_input)
```

LLM 只允许修改：

```text
steps[].title
steps[].why
steps[].risk_notes
顶层 risk_notes
```

必须与 A0 完全一致：

```text
step count
step order
step number
evidence_ids
action_id
escalation
```

因此 LLM 不负责 action ordering，也不能插入或删除步骤。

## 七、三层校验

### 1. 结构检查

输出必须是 mapping 或 JSON object，且字段集合完全符合 T026 schema。

### 2. AnalystVerifier

检查：

- evidence/action 引用；
- forbidden actions；
- confirmed causal language；
- hidden metadata；
- schema 的基本类型和字段。

### 3. A0 Source Consistency

即使输出通过 AnalystVerifier，只要它与 A0 的 immutable fields 不一致，也会失败。

例如把一个合法 evidence_id 换成另一个合法 evidence_id，Verifier 可能认为 ID
存在，但 source-consistency 会拒绝，因为 LLM 没有权改变 A0 的引用选择。

## 八、Fallback 与 Retry

默认：

```text
max_retries = 1
```

允许范围：

```text
0 到 2
```

失败包括：

- malformed JSON/structure；
- provider exception；
- AnalystVerifier failure；
- source consistency failure。

最终结果暴露：

```text
fallback_used
retry_count
verifier_errors
source = llm | template_fallback
```

`verifier_errors` 会进入下一次 repair prompt，方便 fake/provider 尝试修复，但不会
放宽规则。

## 九、Hidden Metadata 防护

wrapper 在 client 调用前递归检查全部 `analyst_input`。这额外覆盖 Q&A 的
`runbook_trace`，防止其中的 ground truth/scenario metadata 被发给 provider。

发现 hidden/eval 字段时：

```text
立即失败
client calls = 0
```

## 十、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_analyst_llm_contract.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
focused: 21 passed
full suite: 453 passed in 1.54s
```

覆盖：

- 合法 Q&A/Planner；
- malformed output；
- provider error；
- answerability/reference/order/action 修改；
- confirmed root cause；
- forbidden action；
- status/claims/safe_actions 注入；
- retry repair 与 bounded retry；
- metadata 字段可观察；
- 输入不变；
- hidden metadata 在 client 前拒绝；
- 无网络、API key、DeepSeek/provider adapter 依赖。

## 十一、安全边界

本轮没有：

- 调用真实 LLM 或 DeepSeek；
- 读取 `.env` 或 API key；
- 新增依赖；
- 修改 diagnosis、evidence、claim、action 或 evidence_status；
- 选择或执行 action；
- 规划内部 Tool；
- 修改 workflow/control；
- 决定 A1 进入主线。

## 十二、owner 应能复述

```text
A1 先拿到 A0 的答案或计划，只能润色文字。
所有 ID、状态和步骤顺序都锁死，输出还要过 Verifier。
LLM 出错或越界就返回 A0，T030 才判断 A1 是否值得进入主线。
```

## 十三、已知限制

- 本轮只用 fake/mock 验证 contract，没有真实 provider quality 数据。
- “更自然”尚未量化，必须由 T030 evaluation 判断。
- 两个 wrapper 有少量独立的解析/retry 代码，当前规模下保持模块隔离更直观。

## 十四、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：新增 retry_count。
- `DECISIONS.md`：无新决策。
- 教学复盘：已保存到本文件。

下一项 ROADMAP 是 T030 Analyst Template-vs-LLM Evaluation。本轮提交后停止，
等待 owner 验收，不自动进入。
