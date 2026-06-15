# T031 教学复盘：Deterministic NL Intent Parser

## 一、本轮任务总览

任务 ID：T031

所属阶段：M1.7 Natural Language Entry。

一句话总结：把有限范围内的中英文自然语言诊断请求翻译成固定结构，但不执行诊断、
不调用 runbook，也不生成 evidence、claim、status 或 action。

## 二、为什么要做

此前系统只接受结构化输入。T031 增加一个安全的翻译层：

```text
user query
  -> deterministic NL Intent Parser
  -> structured diagnosis request
  -> future router/workflow integration（本轮不做）
```

Parser 像前台登记员：它记录用户想查哪个 metric、segment 和时间范围，不负责判断
问题原因，也不负责采取动作。

## 三、对应规格与路线图

- SPEC §6.2.5：自然语言入口链路。
- SPEC §7.2 M1.7：有限 intent、slot 和 unsupported refusal。
- SPEC §8.7：歧义必须澄清，不得泄漏诊断结论。
- SPEC §18A.3：Intent Parser 输入/输出契约。
- ROADMAP T031：实现 NL Intent Parser。

## 四、修改文件

新增：

- `src/adops_agent/analyst/intent_parser.py`
- `tests/test_intent_parser.py`
- `docs/session_reviews/T031_intent_parser_review.md`

修改：

- `src/adops_agent/analyst/analyst_schemas.py`
- `PROGRESS.md`
- `GLOSSARY.md`

没有修改：

- workflow/router、control、tools、runbooks；
- EvidenceGate、Policy Engine；
- reports、configs；
- SPEC、ROADMAP、DECISIONS；
- T026-T030 的既有行为。

本轮超过 5 个文件已由 owner 明确批准。

## 五、输入与输出

输入：

```python
parse_intent("mobile CPA increased in the last 7 days")
```

输出：

```python
{
    "intent": "diagnose_cpa_spike",
    "metric": "CPA",
    "segment_filter": {"device": "mobile"},
    "time_window": "last_7_days",
    "candidate_runbook": "cpa_spike",
    "confidence": 1.0,
    "needs_clarification": False,
    "unsupported_reason": None,
}
```

这里的 `candidate_runbook` 只是字符串候选，不代表 runbook 被调用。
`confidence` 只表示 Parser 是否清楚听懂意图，不是诊断 confidence。

## 六、支持范围

Intent：

```text
diagnose_cpa_spike
diagnose_cvr_drop
diagnose_ctr_drop
diagnose_roas_drop
diagnose_tracking_issue
unsupported
```

Metric：

```text
CPA / CVR / CTR / ROAS / tracking
```

Segment：

```text
device=mobile
device=desktop
explicit campaign_id
```

Time window：

```text
last_1_day
last_3_days
last_7_days
last_14_days
unspecified
```

## 七、核心代码流程

### 1. 标准化文本

Parser 要求输入是字符串，然后统一大小写和多余空格。空字符串直接返回需要澄清的
unsupported 结果。

### 2. 提取 segment 与 time window

设备词支持 mobile/desktop 和中英文表达。campaign 只接受显式 ID 形式，避免把
普通单词误识别为 ID。

时间支持 today/今天，以及 last/最近/过去 1、3、7、14 天。其他数字不猜测，
返回 `needs_clarification=true`。

### 3. 优先拒绝越界请求

在 metric 解析前先检查：

```text
pause / turn off campaign
increase/decrease budget
bid changes
creative generation
```

这样 “CPA 高，帮我提高预算” 不会被误当成普通 CPA diagnosis request。

### 4. 匹配有限 intent

英文短词使用完整词边界匹配。例如 `pc` 不能在 `CPC` 内被识别为 desktop。
中文使用明确关键词子串。

### 5. 检查歧义

以下情况不猜：

- 同时出现多个 metric；
- CPA/CVR/CTR/ROAS 没有要求的变化方向；
- 同时出现 mobile 和 desktop；
- 同时出现多个 time window；
- 时间范围不在 1/3/7/14 天内。

### 6. 返回固定字段

输出字段集合固定，不包含任何诊断结果字段。

## 八、Schema

`analyst_schemas.py` 新增：

```text
DiagnosisIntent
IntentMetric
IntentTimeWindow
IntentParserInput
IntentParserOutput
```

TypedDict 是开发契约，不会调用 workflow 或自动执行任何动作。

## 九、安全边界

Parser 输出明确禁止：

```text
root_cause
confirmed_cause
evidence_status
action_ids
claims
evidence
safe_actions
```

非字符串对象会在读取任何 metadata 前被拒绝，因此 Parser 不读取 ground truth、
scenario_id、injection_window 或其他 hidden/eval metadata。

## 十、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_intent_parser.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

专项测试覆盖 46 个 case：

- 五类受支持 intent；
- 中英文 metric 表达；
- mobile/desktop/campaign ID；
- 1/3/7/14 天和中文时间；
- 多 metric、方向不明、设备冲突、不支持时间范围；
- budget/bid/pause/creative/non-diagnosis refusal；
- 输出字段白名单；
- parser confidence 边界；
- hidden metadata 不读取；
- deterministic output；
- 无 LLM、DeepSeek、workflow 或网络依赖。

结果：

```text
focused: 46 passed
full suite: 507 passed in 1.79s
```

## 十一、边界与限制

- 当前是词典/正则 baseline，不覆盖自由语言的所有说法。
- 不支持复杂组合 query 或多个 metric 同时诊断。
- time window 只记录用户请求，不替代 blind baseline。
- candidate runbook 不保证当前系统已实现对应 runbook。
- 本轮没有 intent accuracy 大规模评估；该工作属于 T032。

## 十二、owner 应能复述

```text
T031 只是把自然语言翻译成结构化请求。
它能识别 CPA/CVR/CTR/ROAS/tracking、简单 segment 和时间范围。
听不清时要求澄清，遇到预算、暂停、创意等越界请求就拒绝。
它不会诊断、不会调用 runbook、不会给 action。
```

## 十三、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：补充 parser slots、澄清和置信度术语。
- `DECISIONS.md`：未修改，本轮没有新架构决策。
- 下一 ROADMAP task 是 T032，但本轮停止，不自动进入。
