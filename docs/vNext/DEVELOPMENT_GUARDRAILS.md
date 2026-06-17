# Development Guardrails — vNext

> 给 Codex / Claude / AI coding agent 的开发规则。每个任务必须遵守。

---

## 1. 通用流程

```text
1. 每次只做一个任务。
2. 必须先提交 Plan Packet，等待 owner 批准。
3. 只能修改 Plan Packet 的 allowed files。
4. 如果需要修改范围外文件，必须停止并询问。
5. 每个代码任务必须有 focused tests 和 full suite。
6. 每个任务必须更新 PROGRESS.md。
7. 每个任务必须写 docs/session_reviews/TXXX_*.md。
8. 一任务一 commit。
9. 完成后停止，等待 owner 关闭任务。
```

---

## 2. 命名边界

禁止把所有东西都叫 Agent。

```text
Adapter：不用 LLM；只做导入/字段映射。
Tool：不用 LLM；只做计算/校验/审查。
Runbook：不用 LLM；固定流程。
Router：不用 LLM；决定触发计划。
Analyzer：可用 LLM；单一语义分析能力。
Generator：可用 LLM；生成 brief/report。
Agent：编排多个 tools/analyzers，有触发/状态/验证逻辑。
```

第一版只有 `InsightOrchestratorAgent` 可以叫 Agent。

---

## 3. LLM 使用边界

LLM 可以用于：

```text
CommentInsightAnalyzer
AdCopyMessageAnalyzer
KeywordIntentAnalyzer
CreativeBriefGenerator
```

LLM 禁止用于：

```text
ReportImportAdapter
字段数值计算
baseline 选择
runbook routing
EvidenceGate
safe action approval
高风险动作决策
真实广告 API 写操作
```

LLM 输出必须经过：

```text
schema validation
allowed label check
evidence_text check
forbidden action check
overclaim check
fallback path
```

---

## 4. Data and privacy rules

```text
不得提交真实客户报表。
不得提交 API key / .env。
不得提交大规模 raw dataset。
公开数据只提交小型 fixture。
fixture 必须匿名化。
数据来源必须记录到 DATASET_SOURCE_CARDS.md。
```

---

## 5. External reuse rules

```text
默认只参考，不复制。
直接复制代码必须 license check + owner 批准。
外部 connector 必须 optional/default-off。
默认测试不能依赖网络、账号、key、外部 repo。
```

---

## 6. Safety rules

永远禁止自动执行：

```text
increase_budget
decrease_budget
pause_campaign
change_bid
change_bidding_strategy
exclude_audience
turn_off_ads
```

这些只能进入：

```text
SafeActionReviewTool → block / needs_human_review
```

---

## 7. Testing rules

每个新增模块至少覆盖：

```text
happy path
missing required field
extra unknown field
hidden metadata rejection
invalid output fallback
no external dependency
```

LLM analyzer 测试必须使用 fake LLM。

---

## 8. Documentation rules

新增术语：更新 `GLOSSARY_NEXT_PHASE.md` 或主 `GLOSSARY.md`。

新增设计取舍：更新 `DECISIONS.md`。

新增数据 fixture：更新 `DATASET_SOURCE_CARDS.md`。

新增外部参考：更新 `EXTERNAL_REUSE_AND_INTEGRATION.md`。

---

## 9. What not to claim

不要声称：

```text
production-ready
real API integration
real action execution
real ad performance lift
LLM improves diagnosis
public dataset equals real ad account
reviews prove metric root cause
creative brief guarantees better CTR/CVR
```

可以声称：

```text
workflow regression passed
trigger logic correct on designed cases
LLM output schema verified
unsafe actions blocked
tracking risk blocks content insight
```
