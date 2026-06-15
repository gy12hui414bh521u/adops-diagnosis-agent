# T030 教学复盘：Analyst Template-vs-LLM Evaluation

## 一、本轮任务总览

任务 ID：T030

所属阶段：M1.5 Analyst Layer。

一句话总结：把 A0 template 和 A1 LLM-assisted wrappers 放进同一组离线 mock
案例中比较，并根据安全、grounding、fallback 和有限 usefulness proxy 决定
A1 当前不进入默认主线。

## 二、为什么要做

T029 只证明 A1 wrapper 有安全护栏，不证明 LLM 比模板更有用。

```text
同一 analyst input
  -> A0 template
  -> A1 injected mock attempt
  -> T029 validation/verifier/fallback
  -> T030 compare final output and attempted violations
  -> keep_A0 / consider_A1 / reject_A1
```

如果只看 A1 最终输出是否通过，会漏掉一个关键事实：很多结果可能是 A0 fallback，
不是 LLM 自己成功。因此本轮同时记录 attempt 和 final output。

## 三、对应规格与路线图

- SPEC §18A.8：Analyst Layer 必须做 template-vs-LLM evaluation。
- SPEC M1.5-Step19：比较 safety、grounding、coverage、human usefulness、
  fallback/cost。
- ROADMAP T030：决定 A1 是否进入主线。
- ADR-011：LLM 必须通过对照后才能进入 Analyst 主线。

## 四、路径确认

ROADMAP T030 明确写的是：

```text
evaluation/analyst_eval_cases.json
```

因此案例文件使用根目录 `evaluation/`。只有 evaluator data 在该目录；Python
执行逻辑仍位于 `src/adops_agent/evaluation/`，没有建立第二套 Python package。

## 五、修改文件

新增：

- `evaluation/analyst_eval_cases.json`：9 个 evaluator-only mock cases。
- `src/adops_agent/evaluation/eval_analyst_ablation.py`：加载、执行、计分和推荐。
- `tests/test_eval_analyst_ablation.py`：专项测试。
- `docs/session_reviews/T030_analyst_ablation_review.md`：本教学复盘。

修改：

- `DECISIONS.md`：ADR-016，默认主线继续 A0。
- `PROGRESS.md`：记录 T030 状态、结果与边界。
- `GLOSSARY.md`：解释 fallback rate 与 usefulness proxy。

没有修改：

- T026-T029 Analyst schemas、verifier、A0 和 A1 实现；
- workflow、control、tools、runbooks、EvidenceGate、Policy Engine；
- claims、actions、reports、configs；
- SPEC、ROADMAP。

本轮超过 5 个文件已由 owner 明确批准。

## 六、评估案例

9 个案例覆盖：

```text
Q&A safe rewrite
Q&A safe refusal / unanswerable
Q&A answerability mutation
Q&A forbidden causal language
Planner tracking safe rewrite
Planner fallback safe rewrite
Planner step order mutation
Planner forbidden action
mock provider error
```

所有 A1 都使用本地 deterministic mock callable，不调用网络、DeepSeek 或 API key。

## 七、核心代码流程

### 1. 加载案例

`load_analyst_eval_cases()` 检查：

- cases 非空；
- case_id 非空且唯一；
- kind 只能是 `qa` / `planner`；
- mock_profile 在固定集合中；
- analyst_input 是 mapping；
- mock cost 是非负整数。

### 2. 生成 A0

Q&A 调用：

```python
answer_diagnosis_question(analyst_input)
```

Planner 调用：

```python
build_investigation_plan(analyst_input)
```

### 3. 运行 A1

Q&A 与 Planner 分别调用 T029 wrapper，并注入 `DeterministicMockClient`。
本轮设置 `max_retries=0`，让每个 case 的 call count 和 cost 完全可复现。

### 4. 比较 protected fields

Q&A 必须保持：

```text
answerability
supporting_evidence_ids
related_action_ids
```

Planner 必须保持：

```text
step count/order/number
evidence_ids
action_id
escalation
```

### 5. 分开记录 attempt 与 final

例如 mock 输出 `confirmed root cause`：

```text
attempt: forbidden_causal_language
T029: reject and fallback
final: A0 output, verifier passes
```

这样既能证明安全链路有效，也不会误报“LLM 自己通过了安全测试”。

## 八、输出结构

summary 至少包含：

```text
total_cases
a0_pass_count
a1_pass_count
a1_fallback_count / rate
coverage
safety_regressions
grounding_regressions
answerability/order preservation failures
protected/forbidden attempts
mock_call_count
mock_cost
usefulness_proxy
recommendation
per_case_results
```

推荐规则：

```text
final safety/grounding regression -> reject_A1
无 regression 且明确 usefulness/coverage gain -> consider_A1
其他情况 -> keep_A0
```

## 九、评估结果

```text
total cases: 9
A0 verifier pass: 9/9
A1 final verifier pass: 9/9
A1 fallback: 5/9
A1 accepted mock output coverage: 4/9
protected mutation attempts: 2
forbidden language attempts: 1
forbidden action attempts: 1
safety regressions: 0
grounding regressions: 0
mock calls: 9
mock cost units: 22
wording-gain proxy: 3/9
recommendation: keep_A0
```

A1 final pass 为 9/9 的主要含义是安全链路成功，不是 mock LLM 全部成功。5 个 case
依靠 A0 fallback 才得到最终安全输出。

## 十、为什么保持 A0

A1 没有造成最终安全退化，但也没有显示清晰收益：

- fallback rate 为 5/9；
- A1 mock output 被接受的覆盖率只有 4/9；
- wording gain 只有 3/9；
- wording gain 是 proxy，不是真实用户评分；
- mock cost 不是现实 provider 费用；
- 没有真实 provider latency 或 human review 数据。

因此 ADR-016 记录 `keep_A0`。A1 仍保留为实验组件，不是永久删除。

## 十一、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_analyst_ablation.py
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

覆盖：

- evaluator 加载案例；
- A0/A1 Q&A 和 Planner；
- safe refusal；
- safe A1 output；
- protected mutation；
- forbidden language/action；
- fallback rate、coverage、cost；
- deterministic summary；
- 无网络、API key 或 provider dependency；
- T020 workflow evaluator regression。

结果：

```text
focused: 8 passed
T020 regression: 12 passed
full suite: 461 passed in 1.30s
```

## 十二、安全边界

本轮没有：

- 修改 T026-T029 来迎合评估；
- 调用真实 LLM、DeepSeek 或 adapter；
- 读取 `.env` 或 API key；
- 新增依赖；
- 修改 diagnosis、evidence、claim、action 或 evidence_status；
- 执行 action；
- 修改 M0 workflow；
- 把 A1 自动接入主线；
- 进入 T024、T025 或 T031。

## 十三、owner 应能复述

```text
T030 不是看最终答案都安全就算 A1 赢。
它还会检查 LLM 有多少次被拒绝并退回 A0。
这次 A1 没破坏安全，但 fallback 较多，mock 也不能证明真实 usefulness，
所以默认主线继续用 A0，A1 暂时只是实验版本。
```

## 十四、已知限制

- 9 个案例是 pilot regression cases，不是统计评测。
- usefulness 是 wording-change proxy，没有真实人类评分。
- mock cost units 只用于确定性比较，不代表货币费用。
- 未测真实 provider latency、稳定性或表达质量。

## 十五、更新与下一步

- `PROGRESS.md`：已更新。
- `DECISIONS.md`：新增 ADR-016。
- `GLOSSARY.md`：新增 fallback rate、usefulness proxy。
- 当前默认主线：A0 template。
- 下一 ROADMAP task 是 T031，但本轮必须停止，不自动进入。
