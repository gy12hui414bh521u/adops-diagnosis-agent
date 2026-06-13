# AdOps Diagnosis Agent 项目设计与开发参考文档 v3

> 文件名建议：`开发文档.md`  
> 项目名：`AdOps Diagnosis Agent` / `Evidence-Grounded AdOps Diagnosis Agent`  
> 当前版本：v3，结合 v2 文档与多轮技术审查后的修订版

---

## 0. 文档说明

本文档是 `AdOps Diagnosis Agent` 的完整项目设计与开发参考文档。

本文档延续 v2 的写法：

```text
先描述最终项目的完整架构；
再在每个模块后标注它属于 MVP / 第二阶段 / 第三阶段；
最后再单独给出 MVP 开发顺序、评测协议和后续扩展计划。
```

但 v3 相比 v2 有一个重要变化：

```text
不再默认“用了 LLM 就是 Agent”；
不再默认“LLM 控制层一定有价值”；
而是把 LLM 是否进入控制层，变成一个需要通过 ablation 验证的实验问题。
```

因此，本文档既是一个广告异常诊断系统的开发文档，也是一个方法论项目的实验文档：

```text
如何在 rules-first 的结构化诊断系统中，严谨检验 LLM 控制层是否值得引入？
```

本项目的核心不是复刻广告平台，也不是做真实自动投放，而是围绕广告运营中的异常诊断流程，构建一个：

```text
可控；
可解释；
可评测；
有安全边界；
能诚实比较 rules / 小模型 / LLM 控制层价值的诊断系统。
```

---

## 0.1 v3 修订原则

v3 文档遵循以下原则。

```text
1. Rules-first：能规则化的指标计算、安全边界、低样本判断、claim 生成，不交给 LLM。
2. LLM must earn its place：LLM 控制层必须通过 ablation 相对 rules-only baseline 证明增益。
3. 加入第三个 baseline：不仅比较规则 vs LLM，还要比较规则 / 小分类器 / LLM。
4. Clean cases are smoke tests：干净场景只验证管线，真正评测放在 randomized / adversarial / ambiguous cases。
5. Grounding is not reasoning：evidence_id 只能证明引用卫生，不等于推理正确。
6. Claim 模板化：核心数值 claim 由 evidence 字段机械生成，LLM 不自由改写数值方向。
7. Report 也要受约束：自然语言报告不能新增 claim 外事实。
8. Calibration must be held-out：confidence 校准必须在未调参的 held-out scenario family 上测。
9. No leakage：runtime 不能看到 scenario_id、latent variables、injection window、ground truth。
10. Baseline must be blind：baseline 只能由时间滚动规则定义，不能使用注入边界。
11. Negative result is valid：如果 LLM / Agent 控制层没有增益，这是一个有价值的结论，不是失败。
```

---

# 1. 项目名称

## 1.1 推荐名称

```text
AdOps Diagnosis Agent
基于证据约束与消融评测的广告运营异常诊断 Agent
```

更准确的完整名称：

```text
Evidence-Grounded AdOps Diagnosis Agent
A Rules-First AdOps Diagnosis System with Ablated LLM Control Layer
```

中文表述：

```text
基于证据约束的广告异常诊断系统，
并通过三方消融实验检验 LLM 控制层是否有必要。
```

## 1.2 可选名称

```text
Evidence-Grounded AdOps Agent
Ad Performance Diagnosis Agent
AdOps Anomaly Diagnosis Agent
广告运营异常诊断 Agent
广告投放异常诊断 Copilot 原型
Rules-first AdOps Diagnosis Copilot
LLM Control Layer Evaluation for AdOps Diagnosis
```

## 1.3 命名边界

不推荐再使用：

```text
Optimize Agent
Ad Optimization Agent
Autonomous Ad Optimization Agent
自动广告优化 Agent
```

原因：

```text
本项目不做真实自动优化；
不做真实预算执行；
不替代广告平台；
不声称能提升真实 ROAS；
核心是诊断、证据约束、安全降级和评测。
```

---

# 2. 项目定位

## 2.1 一句话定位

```text
AdOps Diagnosis Agent 是一个 rules-first、evidence-grounded 的广告运营异常诊断系统。
它使用 Synthetic Ad Environment 构造可控异常场景，
由确定性 Tools 和 Runbooks 完成指标取证，
由 Evidence / Safety 层约束结论和动作，
并通过三方 ablation 比较 rules-only、小分类器和 LLM control layer 在 ambiguous / confuser cases 上的边际价值。
```

## 2.2 项目本质

本项目不是：

```text
自动投广告系统；
DSP 实时竞价系统；
Google Ads / Meta Ads 替代品；
真实广告账户自动优化系统；
真实预算自动调整系统；
真实 campaign 自动暂停系统；
能证明真实广告 ROI 提升的系统。
```

本项目是：

```text
广告运营异常诊断系统；
证据约束的 LLM 报告系统；
rules / classifier / LLM control layer 的评测实验台；
面向结构化异常诊断任务的 Agent 方法论项目。
```

它处理的问题是：

```text
广告指标异常了，系统如何基于证据判断：
- 发生了什么？
- 哪个指标在驱动异常？
- 异常集中在哪些维度？
- 是数据坏了，还是投放表现真的变差？
- 现在能不能下结论？
- 证据之间是否冲突？
- 是否应该降级为 inconclusive？
- 是否应该升级给人工 review？
- 哪些动作是安全且相关的建议？
- 哪些动作不能做？
- LLM 控制层是否比 rules-only / 小分类器有可测价值？
```

---

## 2.3 为什么仍然保留 Agent 方向

v3 不再把 Agent 理解为：

```text
LLM 自由决定调用哪个工具；
LLM 自由生成诊断结论；
LLM 自由规划动作；
LLM 替代规则系统。
```

MVP 中的工具空间很小：

```text
metric_calculator
anomaly_detector
metric_driver_analyzer
segment_analyzer
data_quality_checker
```

这些工具构成了近乎固定的最小证据链：

```text
算指标 → 检测异常 → 拆 driver → 查 data quality → 做 segment 下钻
```

因此，MVP 不做 LLM Tool Planner。

Agentic 价值不押在“工具排序”上，而押在：

```text
面对 ambiguous / conflicting evidence 时，
系统是否能比 rules-only baseline 更好地：
- 识别不确定性；
- 避免高置信度错误；
- 生成合理 possible_cause 假设；
- 决定是否 escalate；
- 在长尾证据组合下保持保守和有用。
```

但这不是预设结论，必须通过 ablation 证明。

因此，本项目的核心实验问题是：

```text
在 rules-first 的广告异常诊断系统中，LLM control layer 是否有可测的边际价值？
```

如果没有，则项目诚实结论为：

```text
当前结构化诊断任务中，rules-only / small classifier 足够，LLM 只适合作为受约束的 report writer。
```

如果有，则项目可以称为：

```text
一个在 ambiguous / long-tail cases 上被实验证明有效的 evidence-grounded diagnosis agent。
```

---

# 3. 项目不做什么

## 3.1 MVP 阶段不做

```text
不接真实 Google Ads / Meta Ads / TikTok Ads API；
不做真实预算调整；
不做真实广告暂停；
不做 DSP 实时竞价；
不做真实 Lookalike 人群扩展；
不做真实跨平台投放系统；
不做复杂 BI 平台；
不做 ClickHouse / Metabase / Superset 重基建；
不做复杂 Memory / RAG / 知识图谱；
不做 LangGraph，先用普通 Python workflow；
不声称 synthetic 数据准确率代表真实业务效果；
不声称 ablation 能证明 LLM 在真实业务里必要；
不默认 LLM control layer 必须进入主线；
不把 action safety 等同于 action effectiveness；
不把 evidence_id 引用等同于推理正确。
```

## 3.2 MVP 阶段特别不做 LLM Tool Planner

MVP 不让 LLM 动态选择下一个工具。

原因：

```text
工具空间小；
正确工具序列接近固定；
LLM planner 增加不稳定、多轮成本和评测复杂度；
工具排序不是本任务最有价值的 agentic 决策。
```

MVP 的控制逻辑是：

```text
router 选择 runbook；
runbook 固定执行最小证据 pipeline；
evidence store 收集工具结果；
规则层产生初始 evidence_status / confidence / action candidates；
LLM control layer 只在 M1 中参与 ambiguous / conflicting cases 的控制判断；
最终通过 ablation 决定是否保留。
```

## 3.3 第二阶段仍然谨慎做

```text
不做真实 API 写操作；
不自动预算调整；
不自动暂停 campaign；
不声称 budget impact estimator 能预测真实投放结果；
不把历史案例当成可靠经验，除非经过人工 review；
不把 metric driver 说成 confirmed causal root cause；
不把 small classifier 在 synthetic 上的高分说成真实泛化能力。
```

## 3.4 第三阶段也默认不做

即使第三阶段接入真实广告只读报表，仍然默认不做：

```text
自动大幅调预算；
自动暂停广告；
自动出价；
自动替代广告运营人员；
无审批真实执行动作；
无审计真实执行动作；
无回滚真实执行动作。
```

第三阶段更合理的定位是：

```text
read-only AdOps Copilot
```

而不是：

```text
autonomous ad optimization system
```

---

# 4. 项目核心价值

## 4.1 业务流程价值

真实广告运营人员常见工作流是：

```text
看报表
  ↓
发现 CPA / ROAS / CTR / CVR 异常
  ↓
判断是成本问题、转化问题、素材问题、人群问题、预算问题，还是数据回传问题
  ↓
找证据
  ↓
提出下一步处理建议
  ↓
继续观察结果
  ↓
复盘动作是否有效
```

本项目将其抽象为：

```text
Metrics → Alert → Runbook → Tools → Evidence Store → Evidence Gate → Safe Action Selection → Report → Evaluation
```

MVP 关注的是诊断和安全建议，不关注真实执行。

## 4.2 工程价值

直接把广告报表丢给 LLM 会有风险：

```text
LLM 可能算错指标；
LLM 可能忽略样本量；
LLM 可能把相关性说成因果；
LLM 可能忽略 tracking issue；
LLM 可能给出危险动作；
LLM 可能在证据不足时过度自信；
LLM 可能引用了真实 evidence_id 但读错方向；
LLM 可能在自然语言报告里新增没有 evidence 支撑的因果断言。
```

本项目的工程价值是：

```text
用确定性 Tools 做指标计算和取证；
用 Runbooks 组织基础诊断流程；
用 Evidence Store 结构化保存证据；
用 Claim Templates 防止 LLM 读错核心数值；
用 Safe Action Allowlist 控制动作边界；
用 Report Verifier 约束自然语言报告；
用 Evaluation Harness 检查引用、动作、安全、降级和回归；
用三方 ablation 检验 LLM 控制层是否有必要。
```

## 4.3 方法论价值

v3 的项目价值不仅是“做一个广告诊断工具”，而是：

```text
构建一个结构化异常诊断任务，
并严格比较：
- 手写规则；
- 在 synthetic 数据上训练的小分类器；
- LLM control layer；
在 clean / noisy / confuser / held-out cases 上的表现差异。
```

它能回答的问题包括：

```text
在强工具约束和强规则约束的任务里，LLM 是否还值得进入控制层？
如果值得，它在哪类 case 上值得？
如果不值得，rules-only 或 small classifier 为什么足够？
LLM 的失败是否集中在高置信度错误、动作不相关、报告幻觉或尾部不稳定？
```

## 4.4 简历价值

该项目能体现：

```text
业务抽象能力；
广告指标与异常诊断理解；
rules-first LLM 系统设计能力；
Agent workflow 设计能力；
证据约束和结构化输出设计能力；
LLM 安全边界意识；
Synthetic Environment 构造能力；
严谨 evaluation / ablation 设计能力；
能接受 negative result 的工程诚实。
```

---

# 5. 总体架构

## 5.1 分层架构

```text
┌─────────────────────────────────────────────────────────────┐
│ 0. Data Source Layer 数据来源层                              │
│ - Synthetic Ad Environment（MVP，核心）                      │
│ - CSV / JSON（MVP）                                          │
│ - Parquet（MVP 可选 / 第二阶段）                             │
│ - Avazu / Criteo CTR 数据（第二阶段可选，仅作分布参考）       │
│ - iPinYou / 更真实营销数据（第二阶段可选）                    │
│ - 真实广告平台只读报表（第三阶段可选）                       │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. Data Processing Layer 数据处理层                          │
│ - 数据清洗 / 字段标准化（MVP）                               │
│ - Synthetic latent variables 生成指标（MVP）                 │
│ - daily_ad_metrics 聚合（MVP）                               │
│ - clean / noisy / confuser case 生成（MVP）                  │
│ - held-out scenario family 生成（MVP/M2）                    │
│ - leakage firewall：runtime 与 ground truth 隔离（MVP）       │
│ - Attribution delay / learning phase 模拟（第二阶段）         │
│ - 真实报表清洗与统一 schema（第三阶段）                       │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Storage / Metrics Layer 存储与指标层                      │
│ - Pandas DataFrame（MVP）                                    │
│ - CSV / JSON artifacts（MVP）                                │
│ - DuckDB / Parquet（MVP 可选 / 第二阶段）                     │
│ - SQLite diagnosis_log（MVP 可选）                           │
│ - Postgres alerts/reports/actions/reviews（第二阶段）         │
│ - ClickHouse ad_events_raw/daily_ad_metrics（第三阶段可选）   │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. BI / Reporting Layer 报表层                               │
│ - Streamlit 内嵌指标图和诊断报告（MVP）                       │
│ - Evaluation dashboard（MVP/M2）                             │
│ - Ablation comparison view（MVP/M2）                         │
│ - Metabase / Superset 自助 BI（第二/三阶段可选）              │
│ - Grafana Monitoring / Alerting（第三阶段可选）               │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Alert Layer 异常层                                        │
│ - anomaly_detector（MVP）                                    │
│ - blind rolling baseline（MVP）                              │
│ - effect size / min sample / reliability flags（MVP）         │
│ - metric identity based alert consolidation（MVP/M2）         │
│ - statistical tests / seasonality-aware baseline（第二阶段）  │
│ - platform alerts / Grafana alerts（第三阶段可选）            │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Tool Layer 工具层                                         │
│ - metric_calculator（MVP）                                   │
│ - anomaly_detector（MVP）                                    │
│ - metric_driver_analyzer（MVP）                              │
│ - segment_analyzer（MVP）                                    │
│ - data_quality_checker（MVP）                                │
│ - reliability_scorer（MVP）                                  │
│ - creative_brief_tool（MVP 可选 / 第二阶段增强）              │
│ - audience_insight_tool（第二阶段）                           │
│ - budget_impact_estimator（第二阶段）                         │
│ - attribution_lag_checker（第二阶段）                         │
│ - case_retriever_sql / RAG retriever（第二/三阶段）            │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 6. Skill / Runbook Layer 诊断流程层                           │
│ - CPA Spike Runbook（MVP）                                   │
│ - Tracking Health Runbook（MVP）                             │
│ - CTR Drop / Creative Fatigue Runbook（MVP/M2）              │
│ - Fallback Runbook（MVP）                                    │
│ - Ambiguous Evidence Runbook（MVP/M2）                       │
│ - ROAS Drop Runbook（第二阶段）                              │
│ - CVR Drop Runbook（第二阶段）                               │
│ - Audience Issue Runbook（第二阶段）                          │
│ - Budget Reallocation Runbook（第二阶段）                    │
│ - Attribution Delay / Learning Phase Runbook（第二阶段）      │
│ - Profit-aware / Case-based Runbook（第三阶段）               │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. Evidence / Claim Layer 证据与结论层                       │
│ - Evidence Store（MVP）                                      │
│ - Evidence ID / Citation Hygiene（MVP）                      │
│ - Claim Templates（MVP）                                     │
│ - Claim Schema（MVP）                                        │
│ - Evidence Status Rules（MVP）                               │
│ - Report Verifier（MVP/M2）                                  │
│ - Human-readable Report Renderer（MVP）                      │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 8. Control / Agent Layer 控制层                              │
│ - M0 rules-only control baseline（MVP）                       │
│ - M0.5 small classifier baseline（MVP/M2）                    │
│ - M1 LLM control layer，仅在 ablation 中验证（MVP/M2）         │
│ - LLM report writer，受 schema / verifier 约束（MVP）         │
│ - Diagnosis Agent + Action Planner Agent（第二阶段可选）      │
│ - LangGraph workflow orchestration（第二/三阶段可选）         │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 9. Safety / Action Layer 安全与动作层                        │
│ - Safe Action Allowlist（MVP）                               │
│ - Action Relevance Rules（MVP）                              │
│ - Risk Gate（MVP）                                           │
│ - Forbidden Action Checker（MVP 辅助，不作为主防线）          │
│ - Human Review / Approval（第二阶段）                        │
│ - Action conflict checker（第二阶段）                        │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 10. Simulation Layer 模拟层                                  │
│ - Synthetic Ad Env 场景模拟（MVP，核心）                      │
│ - clean / noisy / confuser / held-out family（MVP/M2）       │
│ - budget impact estimate（第二阶段）                         │
│ - simulated execution / replay（第二阶段）                    │
│ - real API execution（第三阶段后期，默认不做）                │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 11. Memory / Evaluation Layer 记忆与评测层                   │
│ - diagnosis_log（MVP）                                       │
│ - golden cases / pytest / eval scripts（MVP）                │
│ - three-way ablation runner（MVP/M2）                        │
│ - pre-registration files（MVP/M2）                           │
│ - calibration / reliability diagram（MVP/M2）                │
│ - leakage tests（MVP）                                       │
│ - action_log / action_review（第二阶段）                     │
│ - SQL case retrieval（第二阶段）                             │
│ - formal harness / LangSmith / DeepEval（第二/三阶段可选）    │
│ - RAG / graph memory（第三阶段可选）                         │
└─────────────────────────────────────────────────────────────┘
```

---

## 5.2 核心数据流向

### 5.2.1 数据与报表链路

```text
Synthetic Ad Env / CSV / 可选公开数据
  ↓
数据清洗 / 字段标准化 / 指标生成
  ↓
daily_ad_metrics
  ↓
Pandas / CSV / JSON artifacts
  ↓
Streamlit 指标趋势图和诊断页面
  ↓
第二/三阶段可接 DuckDB / Metabase / Superset / Grafana
```

服务对象：

```text
人类看数；
指标趋势展示；
异常前后对比；
诊断报告展示；
评测结果展示。
```

### 5.2.2 诊断运行链路

```text
daily_ad_metrics
  ↓
anomaly_detector 生成 alerts
  ↓
alert_grouping / metric identity consolidation
  ↓
router 选择 Runbook
  ↓
Runbook 固定执行 Tools
  ↓
Tools 返回 structured evidence
  ↓
Evidence Store 保存 evidence_id
  ↓
Evidence Status Rules / Reliability Scorer
  ↓
M0 rules-only control baseline
  ↓
Claim Templates 生成结构化 claims
  ↓
Safe Action Allowlist + Action Relevance Rules
  ↓
Report Renderer / constrained LLM Report Writer
  ↓
Report Verifier
  ↓
写入 diagnosis_log
```

### 5.2.3 LLM Control Ablation 链路

```text
同一个 evidence_store
  ↓
M0：rules-only control
M0.5：small classifier control
M1：LLM control layer
  ↓
三套系统分别输出：
- evidence_status
- confidence / uncertainty
- claim selection
- escalation decision
- safe action ids
  ↓
Evaluation Harness 比较：
- clean cases
- noisy randomized cases
- confuser cases
- held-out scenario families
```

### 5.2.4 模拟与评测链路

```text
Synthetic Ad Env 生成 scenario family
  ↓
生成 runtime-visible metrics table
  ↓
单独保存 hidden ground truth
  ↓
诊断系统只能看到 runtime-visible data
  ↓
Evaluation runner 才能读取 ground truth
  ↓
对比 expected evidence / acceptable output set / forbidden outputs
  ↓
输出评测结果、ablation 结果、calibration 结果
```

---

# 6. 阶段规划

## 6.1 MVP 总目标

MVP 不追求真实广告效果，不追求复杂大数据架构，不追求完整自动优化。

MVP 的目标是跑通一个轻量但严谨的诊断与评测闭环：

```text
Synthetic Env
  → Metrics
  → Alert
  → Tools
  → Evidence Store
  → Claim Templates
  → Safe Action Allowlist
  → Report
  → Evaluation
  → Rules / Classifier / LLM Ablation
```

MVP 必须回答：

```text
1. 系统是否能稳定生成结构化 evidence？
2. Claim 是否严格绑定 evidence？
3. Report 是否不会新增无证据结论？
4. Action 是否安全且相关？
5. Runtime 是否与 ground truth 隔离？
6. Rules-only baseline 有多强？
7. 小分类器 baseline 是否超过 rules-only？
8. LLM control layer 是否有可测增益？
9. 如果没有增益，是否能诚实报告 negative result？
```

---

## 6.2 MVP 内部分期

### M0：Rules-only Core MVP

目标：

```text
先不证明 LLM 有用，先证明整个证据诊断系统是可运行、可测试、可复现的。
```

M0 做：

```text
Synthetic Ad Environment；
单个 CPA_SPIKE 场景；
Tracking hard failure 场景；
metric_calculator；
anomaly_detector；
metric_driver_analyzer；
data_quality_checker；
基础 segment_analyzer；
固定 Runbook；
Evidence Store；
Evidence ID；
Claim Templates；
Safe Action Allowlist；
Action Relevance Rules；
blind rolling baseline；
leakage firewall；
pytest + golden cases；
Streamlit 最小展示。
```

M0 不做：

```text
LLM control layer；
LLM tool planner；
小分类器 baseline；
复杂 multi-factor；
归因延迟；
季节性；
真实 API；
真实动作执行。
```

M0 交付物：

```text
一个 rules-only baseline；
一个可运行的诊断 pipeline；
一个可自动跑的 eval suite；
一组 clean cases；
一套 evidence / claim / action schema。
```

---

### M1：Controlled LLM Report + Schema / Verifier

目标：

```text
验证 LLM 作为受约束 report renderer 是否安全。
```

M1 做：

```text
constrained LLM report writer；
JSON schema 输出；
temperature = 0；
retry / repair；
fallback template report；
Report Verifier；
unsupported claim check；
report numeric / direction consistency check；
fallback rate 指标；
LLM output variance 指标。
```

M1 的 LLM 不做：

```text
不做工具选择；
不自由生成核心数值 claim；
不自由生成 action；
不自由改变 evidence_status；
不自由生成 confirmed cause。
```

---

### M2：Ablation MVP

目标：

```text
正式比较 M0 rules-only、M0.5 small classifier、M1 LLM control layer 的价值。
```

M2 做：

```text
confuser / ambiguous scenario families；
held-out scenario families；
pre-registration files；
M0 rules freeze；
M0.5 classifier training and test split；
M1 LLM control layer；
acceptable output set scoring；
tail-risk gating；
calibration / reliability diagram；
statistical comparison；
negative result reporting template。
```

M2 的核心问题：

```text
LLM control layer 是否比 rules-only 和小分类器更好？
如果不是，能否明确说明在哪些结构化诊断任务里 LLM 不值得进入控制层？
```

---

## 6.3 第二阶段

目标：增强业务复杂度、真实感、动作复盘能力。

第二阶段做：

```text
ROAS Drop Runbook；
CVR Drop Runbook；
Audience Issue Runbook；
Budget Reallocation Runbook；
Experiment Design Runbook；
Attribution Delay Runbook；
Learning Phase Runbook；
Multi-Factor Runbook；
audience_insight_tool；
budget_impact_estimator；
experiment_planner；
attribution_lag_checker；
Postgres；
action_log；
action_review；
SQL case retrieval；
review UI；
更完整 evaluation harness；
可选 LangGraph；
Diagnosis Agent + Action Planner Agent 拆分。
```

第二阶段不做或谨慎做：

```text
真实 API 写操作；
自动预算调整；
向量数据库；
知识图谱；
真实业务效果承诺；
未经 review 的 case memory。
```

---

## 6.4 第三阶段

目标：在有真实或半真实数据的条件下，发展成 read-only AdOps Copilot。

第三阶段做：

```text
真实广告平台只读报表接入；
Airbyte / API 数据同步可选；
ClickHouse 可选；
Grafana / Great Expectations / Evidently 可选；
LangGraph 正式化可选；
Case Memory RAG 可选；
Knowledge Graph 可选；
Profit-aware diagnosis；
Lead quality diagnosis；
Cross-platform diagnosis；
Human expert review；
real-world long-tail case collection。
```

第三阶段仍然谨慎：

```text
不默认做真实自动调预算；
不默认暂停 campaign；
不声称替代运营；
真实执行必须有审批、回滚、审计和权限控制。
```

---

# 7. 数据来源设计

## 7.1 MVP 数据来源

MVP 主数据源：

```text
Synthetic Ad Environment
```

MVP 辅助数据源：

```text
CSV / JSON artifacts
```

MVP 可选数据源：

```text
Parquet，本地保存较大 metrics table 时使用；
DuckDB，本地 SQL 查询需要时使用。
```

MVP 不依赖真实广告平台 API。

---

## 7.2 数据集选择

### 7.2.1 Synthetic Ad Environment（MVP，核心）

用途：

```text
构造可控广告异常场景；
提供 hidden ground truth；
评估工具、证据约束、安全降级和 ablation；
构造 clean / noisy / confuser / held-out scenario families。
```

优点：

```text
业务实体语义清楚；
异常原因可控；
能模拟 tracking issue；
能模拟 creative fatigue；
能构造 conflicting evidence；
能生成大量标注数据，用于小分类器 baseline；
适合做 workflow regression 和 LLM 控制层消融。
```

缺点：

```text
不代表真实广告业务效果；
不能证明真实 ROAS 提升；
不能证明 LLM 在真实长尾上必要；
可能被规则或小分类器充分拟合；
必须明确 runtime 与 ground truth 隔离。
```

结论：

```text
MVP 必做，是项目核心数据环境；
但 synthetic eval 只能证明受控场景下的工程正确性和相对比较，不能证明真实诊断能力。
```

---

### 7.2.2 Avazu CTR（第二阶段可选）

用途：

```text
提供真实点击行为分布；
提供时间序列噪声参考；
辅助 Synthetic Env 生成更自然的 CTR 波动。
```

优点：

```text
公开；
经典；
适合 CTR 任务；
能提供点击/非点击分布参考。
```

缺点：

```text
缺少真实 campaign；
缺少真实预算；
缺少真实转化；
缺少真实收入；
缺少真实素材内容；
缺少真实运营动作。
```

结论：

```text
不作为 MVP 主线；
第二阶段可作为 CTR noise calibration 的辅助实验；
不作为真实广告运营诊断数据。
```

---

### 7.2.3 Criteo Display Advertising Challenge（第二阶段可选）

用途：

```text
CTR 点击预测参考；
提供匿名广告点击数据分布。
```

优点：

```text
广告点击数据经典；
适合作为点击率和特征分布参考。
```

缺点：

```text
缺少完整广告运营语义；
不适合直接评估 CPA / ROAS / action plan。
```

结论：

```text
可选辅助，不作为 MVP 主线。
```

---

### 7.2.4 iPinYou（第二阶段可选）

用途：

```text
RTB、bidding、impression、click、conversion 研究。
```

优点：

```text
比 Avazu / Criteo 更接近程序化广告。
```

缺点：

```text
偏实时竞价；
项目主线弱化 bidding；
学习和处理成本高。
```

结论：

```text
第二阶段可研究，不作为 MVP 必要条件。
```

---

### 7.2.5 真实广告平台只读数据（第三阶段可选）

用途：

```text
接近真实业务诊断；
收集真实 long-tail / messy cases；
验证 synthetic 上的结论是否仍然成立。
```

优点：

```text
最有业务意义；
能够测试 synthetic 无法生成的未建模模式；
是验证 LLM 是否有真实泛化价值的必要条件。
```

缺点：

```text
需要 API 权限；
需要广告账户；
需要合规；
需要数据安全处理；
需要真实运营反馈；
很难获得 ground truth。
```

结论：

```text
第三阶段可选；
不是 MVP 必要条件；
如果要证明 LLM 在真实长尾上必要，需要真实或半真实数据。
```

---

# 8. Synthetic Ad Environment 设计

## 8.1 原始数据到广告运营表的映射

MVP 主线：Synthetic Env 直接生成广告运营表。

字段：

```text
date
campaign_id
ad_group_id
ad_id
creative_id
audience_segment
device
geo
placement
landing_page
tracking_health
impressions
clicks
cost
true_conversions
reported_conversions
revenue
frequency
ctr
cpc
cvr
cpa
roas
```

注意：

```text
true_conversions 只用于 synthetic ground truth / data_quality_checker 的受控模拟；
真实平台通常看不到 true_conversions；
如果在 runtime 里暴露 true_conversions，需要明确它是模拟环境特权字段；
在更严格的评测中，Agent 不应直接看到 true_conversions，而只看到 reported metrics 和 dq tool 的结构化判断。
```

---

## 8.2 Latent variables

Synthetic Env 的核心 latent variables：

```text
creative_quality（MVP）
fatigue_level（MVP）
audience_match（MVP）
audience_intent（MVP）
landing_page_health（MVP）
tracking_health（MVP）
traffic_mix（MVP/M2）
seasonality（MVP 简化 / 第二阶段增强）
noise（MVP）
competition_level（第二阶段）
attribution_delay（第二阶段）
learning_phase_state（第二阶段）
product_margin / inventory（第三阶段）
```

指标生成：

```text
CTR = f(creative_quality, fatigue_level, audience_match, seasonality, noise)
CVR = f(audience_intent, landing_page_health, device, traffic_mix, seasonality, noise)
CPC / CPM = f(device, audience_segment, competition_level, noise)
true_conversions = clicks × true_cvr
reported_conversions = true_conversions × tracking_health × attribution_delay_factor
revenue = true_conversions × AOV(segment)
CPA = cost / reported_conversions
ROAS = revenue / cost
```

---

## 8.3 Scenario family 类型

### Clean cases（MVP/M0）

用途：smoke test。

```text
CPA Spike caused by CVR Drop；
Tracking hard failure；
Creative Fatigue basic case。
```

这些 case 不能证明 LLM 有价值，只验证：

```text
pipeline 跑通；
工具输出正确；
claim/action/eval 能工作。
```

### Noisy randomized cases（MVP/M2）

用途：防止 metric 指纹过于固定。

```text
同一 scenario family 下随机化异常幅度；
随机化 baseline level；
随机化 sample size；
随机化 segment 分布；
随机化噪声强度；
随机化异常开始日期。
```

### Confuser / ambiguous cases（MVP/M2，核心）

用途：测试 rules-only / classifier / LLM control layer 的边界。

示例：

```text
看起来像 CVR drop，但 data_quality_checker 显示 reported conversions suspicious；
看起来像 creative fatigue，但 traffic mix 同时变化；
mobile segment drop 明显，但 sample size 不可靠；
CPA spike 明显，但 CPC 与 CVR 都只有弱变化，没有 dominant driver；
partial tracking degradation 让 reported CVR 下降，但 true behavior 未明显变差；
CTR drop + frequency up + CVR drop，不能单纯判 creative fatigue；
segment_analyzer 指向 mobile，但 baseline mobile 占比突然变化。
```

### Held-out scenario families（MVP/M2）

用途：避免在同一 synthetic family 上调参并评测。

原则：

```text
M0 规则、confidence 规则、小分类器超参数都只能在 dev family 上确定；
held-out family 在冻结后才运行；
不能根据 held-out 结果 patch M0；
否则 ablation 失去可信度。
```

---

## 8.4 Ground truth 设计

Synthetic Env 需要保存 hidden ground truth：

```json
{
  "scenario_id": "hidden_case_001",
  "scenario_family": "tracking_vs_cvr_confuser",
  "injected_factors": ["partial_tracking_degradation", "mild_landing_page_drop"],
  "primary_hidden_driver": "tracking_degradation",
  "secondary_hidden_driver": "landing_page_health_drop",
  "alert_group_id": "grp_001",
  "acceptable_outputs": [
    {
      "evidence_status": "data_quality_blocked",
      "max_confidence": "medium",
      "required_actions": ["check_tracking_setup"],
      "forbidden_actions": ["pause_campaign", "increase_budget", "decrease_budget"]
    },
    {
      "evidence_status": "needs_human_review",
      "max_confidence": "low",
      "required_actions": ["escalate_to_human_review"]
    }
  ]
}
```

注意：

```text
ground truth 只能被 evaluation runner 读取；
Agent / Tools / Runbooks 不能读取 scenario_id、latent variables、injected_factors、acceptable_outputs。
```

---

## 8.5 Evaluation Leakage Firewall

必须隔离 runtime side 与 eval side。

Runtime 可见：

```text
metrics table；
campaign metadata 中允许的业务字段；
tool outputs；
evidence store；
runbook config。
```

Runtime 不可见：

```text
scenario_id；
scenario_family；
latent variables；
injection_type；
injection_start_date；
ground_truth_cause；
acceptable_outputs；
held-out 标记；
人为注入说明。
```

额外防泄漏：

```text
campaign_id / creative_id 不得包含 cause 暗示；
scenario selector 只在 UI 层给人类看，不进入 Agent context；
baseline 不能通过 injection window 排除；
评测时检查 prompt/context 中是否出现 forbidden leakage tokens。
```

---

# 9. 指标、Baseline 与数据处理设计

## 9.1 MVP 指标

基础指标：

```text
CTR = clicks / impressions
CPC = cost / clicks
CVR = reported_conversions / clicks
CPA = cost / reported_conversions
ROAS = revenue / cost
frequency = impressions / reach 或 synthetic frequency
```

处理规则：

```text
除零返回 null；
所有指标输出 sample_size；
所有指标输出 reliability_flag；
低样本不输出强结论；
CPA / ROAS 在 reported_conversions 或 cost 样本不足时标记 unreliable。
```

---

## 9.2 Blind Baseline 定义

Baseline 必须由 detector 能盲跑的时间规则定义，不能使用注入窗口。

MVP 默认：

```text
current_window = 最近 1 天或最近 3 天；
baseline_window = current_window 之前 trailing 7 天或 14 天；
minimum_baseline_days = 7；
baseline 不读取 injection config；
baseline 不知道 anomaly start date；
baseline 不使用 ground truth。
```

示例：

```python
current_start = max_date - pd.Timedelta(days=current_days - 1)
current = df[df.date >= current_start]

baseline_end = current_start - pd.Timedelta(days=1)
baseline_start = baseline_end - pd.Timedelta(days=baseline_days - 1)
baseline = df[(df.date >= baseline_start) & (df.date <= baseline_end)]
```

---

## 9.3 统计边界

MVP 可以使用 rolling baseline、effect size、min sample 生成 demo 级 alert。

但必须明确：

```text
z-score 不作为严肃统计显著性证明；
CTR/CVR 是比例指标；
CPA/ROAS 是比率指标，低分母时重尾；
MVP 不声称解决真实广告统计检测问题。
```

第二阶段增强：

```text
CTR/CVR：two-proportion z-test / Wilson interval；
CPA：log-ratio / bootstrap / delta method；
ROAS：ratio bootstrap；
seasonality-aware baseline；
holiday / weekday effect；
attribution lag adjustment。
```

---

## 9.4 Sample size 与 reliability rules

MVP 示例规则：

```yaml
metric_reliability:
  ctr:
    min_impressions: 1000
  cvr:
    min_clicks: 300
    min_reported_conversions: 20
  cpa:
    min_reported_conversions: 20
    max_null_rate: 0.05
  roas:
    min_cost: 100
    min_reported_conversions: 20
```

Evidence reliability 示例：

```text
high：样本充足 + 数据质量正常 + effect size 明显；
medium：样本基本够 + effect size 明显但某维度不稳定；
low：样本不足 / 数据质量可疑 / 多工具给出拉扯信号。
```

---

# 10. 数据库设计

## 10.1 MVP 存储设计

MVP 默认使用：

```text
Pandas DataFrame
CSV / JSON artifacts
```

MVP 可选：

```text
DuckDB：需要本地 SQL 查询时使用；
Parquet：数据量增加时保存 metrics；
SQLite：轻量 diagnosis_log / eval_result。
```

不再把 DuckDB / SQLite / Parquet 写成所有 MVP 都必须使用。

---

## 10.2 MVP 文件结构

```text
data/
  synthetic/
    metrics_clean_cases.csv
    metrics_confuser_cases.csv
    ground_truth_hidden.json
  processed/
    daily_ad_metrics.csv
  eval/
    golden_cases.json
    acceptable_outputs.json
    ablation_results.json
```

---

## 10.3 SQLite / Postgres 设计

### SQLite（MVP 可选）

用于轻量记录：

```text
diagnosis_log
evaluation_result
ablation_result
case_note
```

### Postgres（第二阶段）

用于结构化存储：

```text
alerts
diagnosis_reports
action_plans
action_reviews
case_memory
ablation_runs
```

### alerts（第二阶段）

```sql
CREATE TABLE alerts (
    alert_id TEXT PRIMARY KEY,
    created_at TIMESTAMP,
    source TEXT,
    scenario_id TEXT,
    campaign_id TEXT,
    entity_type TEXT,
    entity_id TEXT,
    alert_type TEXT,
    severity TEXT,
    current_value REAL,
    baseline_value REAL,
    change_pct REAL,
    z_score REAL,
    status TEXT
);
```

### diagnosis_reports（MVP 用 JSON/SQLite，第二阶段 Postgres）

```sql
CREATE TABLE diagnosis_reports (
    report_id TEXT PRIMARY KEY,
    alert_id TEXT,
    created_at TIMESTAMP,
    system_variant TEXT,
    selected_runbook TEXT,
    evidence_status TEXT,
    metric_driver TEXT,
    possible_cause TEXT,
    confidence TEXT,
    evidence_json TEXT,
    claims_json TEXT,
    safe_actions_json TEXT,
    llm_summary TEXT,
    fallback_used BOOLEAN
);
```

### action_plans（第二阶段）

```sql
CREATE TABLE action_plans (
    action_id TEXT PRIMARY KEY,
    report_id TEXT,
    action_type TEXT,
    target_entity_type TEXT,
    target_entity_id TEXT,
    params_json TEXT,
    expected_impact_json TEXT,
    risk_level TEXT,
    approval_status TEXT,
    created_at TIMESTAMP
);
```

### action_reviews（第二阶段）

```sql
CREATE TABLE action_reviews (
    review_id TEXT PRIMARY KEY,
    action_id TEXT,
    review_date DATE,
    before_metrics_json TEXT,
    after_metrics_json TEXT,
    human_score REAL,
    outcome TEXT,
    notes TEXT
);
```

### ablation_runs（MVP/M2 可 JSON，第二阶段 Postgres）

```sql
CREATE TABLE ablation_runs (
    run_id TEXT PRIMARY KEY,
    created_at TIMESTAMP,
    variant TEXT,
    dataset_split TEXT,
    pre_registration_id TEXT,
    num_cases INTEGER,
    metrics_json TEXT,
    tail_risk_json TEXT,
    notes TEXT
);
```

---

## 10.4 ClickHouse 设计（第三阶段可选）

ClickHouse 只有在第三阶段数据量较大、维度聚合查询复杂时引入。

### ad_events_raw（第三阶段可选）

```sql
CREATE TABLE ad_events_raw (
    event_time DateTime,
    event_date Date,
    event_type String,
    campaign_id String,
    ad_group_id String,
    ad_id String,
    creative_id String,
    audience_segment String,
    device String,
    geo String,
    placement String,
    user_id String,
    click_id String,
    cost Float64,
    revenue Float64,
    order_id String
)
ENGINE = MergeTree
PARTITION BY event_date
ORDER BY (event_date, campaign_id, ad_id, event_type);
```

### daily_ad_metrics（MVP 用 DataFrame / CSV，第三阶段可迁移 ClickHouse）

```sql
CREATE TABLE daily_ad_metrics (
    date Date,
    campaign_id String,
    ad_group_id String,
    ad_id String,
    creative_id String,
    audience_segment String,
    device String,
    geo String,
    placement String,

    impressions UInt64,
    clicks UInt64,
    true_conversions Float64,
    reported_conversions Float64,
    cost Float64,
    revenue Float64,
    frequency Float64,

    ctr Float64,
    cpc Float64,
    cvr Float64,
    cpa Float64,
    roas Float64
)
ENGINE = MergeTree
PARTITION BY date
ORDER BY (date, campaign_id, creative_id, audience_segment, device, geo);
```

### campaign_config（第二阶段 / 第三阶段）

```sql
CREATE TABLE campaign_config (
    campaign_id String,
    campaign_name String,
    objective String,
    daily_budget Float64,
    target_cpa Float64,
    target_roas Float64,
    status String,
    start_date Date,
    end_date Nullable(Date)
)
ENGINE = MergeTree
ORDER BY campaign_id;
```

### creative_metadata（第二阶段 / 第三阶段）

```sql
CREATE TABLE creative_metadata (
    creative_id String,
    campaign_id String,
    creative_type String,
    launch_date Date,
    message_angle String,
    landing_page String,
    status String
)
ENGINE = MergeTree
ORDER BY creative_id;
```

---

# 11. BI / Reporting 设计

## 11.1 BI 和 Agent Tool 的区别

BI / Dashboard 服务人类看图。

Tool Layer 服务诊断系统取证。

| 模块 | 服务对象 | 输出 | 阶段 |
| --- | --- | --- | --- |
| Streamlit 指标图 | 人类 | 趋势图、对比图 | MVP |
| Evaluation dashboard | 人类 / 开发者 | eval / ablation 结果 | MVP/M2 |
| metric_calculator | 系统 | JSON evidence | MVP |
| segment_analyzer | 系统 | top contributors JSON | MVP |
| Metabase / Superset | 人类 | 自助 BI dashboard | 第二/三阶段可选 |
| Grafana | 人类 / 系统 | 监控告警 | 第三阶段可选 |

## 11.2 MVP 报表

MVP 使用 Streamlit 展示：

```text
scenario selector；
metric trend chart；
current vs blind baseline；
alert card；
evidence store；
claim list；
diagnosis report；
safe action plan；
evaluation result；
ablation comparison；
fallback / schema retry status。
```

注意：

```text
scenario selector 只给人类选择 demo；
不进入 Agent prompt；
不进入 tool context；
不进入 runtime evidence。
```

## 11.3 第二阶段报表

第二阶段可以增加：

```text
review UI；
case history；
action log；
before / after comparison；
human feedback panel；
calibration dashboard；
confuser case explorer。
```

## 11.4 第三阶段报表

第三阶段可选：

```text
Metabase / Superset；
Grafana Monitoring；
read-only AdOps Copilot Dashboard；
real-world review and audit dashboard。
```

---

# 12. Tools 层设计

## 12.1 Tools 设计原则

Tools 负责确定性、可测试、可复现的工作。

Tools 不负责：

```text
写最终报告；
做最终业务结论；
执行真实广告动作；
把相关性包装成因果；
替代 Control Layer 综合判断；
读取 synthetic ground truth。
```

Tools 负责：

```text
计算指标；
发现异常；
拆解指标层驱动；
定位异常维度；
检查数据质量；
返回结构化 evidence。
```

---

## 12.2 为什么 Tools 是这几个

广告异常诊断的最小证据链是：

```text
指标是否异常？
  ↓
异常由哪个指标驱动？
  ↓
异常集中在哪个维度？
  ↓
是否是数据质量问题？
  ↓
是否能输出安全建议？
```

所以 MVP 的核心 Tools 是：

```text
metric_calculator
anomaly_detector
metric_driver_analyzer
segment_analyzer
data_quality_checker
reliability_scorer
```

第二阶段再补充：

```text
audience_insight_tool
budget_impact_estimator
creative_brief_tool
roas_driver_analyzer
attribution_lag_checker
learning_phase_checker
experiment_planner
case_retriever_sql
```

---

## 12.3 Tool 设计表

| Tool | 阶段 | 为什么需要 | 解决的问题 | 输入 | 输出 | 为什么不是 LLM 做 |
| --- | --- | --- | --- | --- | --- | --- |
| metric_calculator | MVP | 所有诊断都依赖基础指标 | 计算 CTR/CPC/CVR/CPA/ROAS/frequency | metrics table + filters | 指标 evidence | 指标计算必须可复现 |
| anomaly_detector | MVP | 系统需要生成 alert | 判断当前窗口是否异常 | current/baseline window | alert evidence | 异常检测需要规则和样本量约束 |
| metric_driver_analyzer | MVP | 需要拆指标驱动 | 判断 CPA/ROAS 变化来自 CPC、CVR、AOV 等 | current/baseline metrics | driver evidence | LLM 容易把指标驱动说成因果 |
| segment_analyzer | MVP | 需要定位异常维度 | 找 device/creative/audience 哪个贡献最大 | alert + dimensions | contributor evidence | 维度定位依赖统计和样本量 |
| data_quality_checker | MVP | 防止数据坏了还优化投放 | 检查 reported conversions、tracking issue | metrics table | quality evidence | 数据质量是硬规则 |
| reliability_scorer | MVP | 判断 evidence 是否可靠 | 样本量、低分母、冲突标记 | evidence list | reliability flags | 不应让 LLM 拍脑袋 |
| audience_insight_tool | 第二阶段 | 分析高低效 segment | 找低效 audience/device/geo | grouped metrics | segment suggestion | 需要样本约束 |
| budget_impact_estimator | 第二阶段 | 预算动作前需要方向性估计 | 粗略评估预算迁移风险 | action + metrics | estimate + assumptions | LLM 不能凭空预测预算效果 |
| creative_brief_tool | MVP 可选 / 第二阶段 | 素材疲劳后需要测试方向 | 生成 creative brief | diagnosis + product info | creative brief | LLM 可参与，但要证据约束 |
| roas_driver_analyzer | 第二阶段 | ROAS 是结果指标 | 拆 ROAS 下降来自成本、CVR、AOV | revenue/cost metrics | roas driver | 指标拆解应工具化 |
| attribution_lag_checker | 第二阶段 | 防止归因延迟误报 | 检查转化延迟 | time series | lag warning | 需要时间序列规则 |
| learning_phase_checker | 第二阶段 | 防止学习期波动误判 | 检查近期预算/配置变动 | campaign history | learning flag | 需结构化判断 |
| experiment_planner | 第二阶段 | 真实运营通常做实验 | 生成 A/B test 计划 | action + constraints | test plan | LLM 可辅助，规则要约束 |
| case_retriever_sql | 第二阶段 | 复用 reviewed case | 查历史类似诊断 | alert pattern | past cases | 先 SQL 后 RAG，更稳 |
| case_memory_retriever | 第三阶段 | 大量 reviewed case 后语义检索 | RAG 检索历史案例 | diagnosis embedding | similar cases | 需要高质量 case 支撑 |

---

## 12.4 metric_calculator

阶段：MVP。

功能：

```text
计算基础广告指标；
按 campaign / creative / audience / device 聚合；
处理除零；
返回 sample_size；
输出 evidence_id。
```

输出示例：

```json
{
  "evidence_id": "ev_metric_001",
  "source_tool": "metric_calculator",
  "metric": "cvr",
  "current_value": 0.021,
  "baseline_value": 0.038,
  "change_pct": -0.447,
  "sample_size": {
    "clicks_current": 4200,
    "reported_conversions_current": 88
  },
  "reliability": "medium"
}
```

---

## 12.5 anomaly_detector

阶段：MVP，第二阶段增强。

MVP 功能：

```text
current window vs blind baseline；
effect size；
min sample；
生成 CPA_SPIKE / CTR_DROP / CONVERSION_ZERO / CREATIVE_FATIGUE_SIGNAL。
```

第二阶段增强：

```text
统计显著性检验；
归因延迟检查；
多维度异常；
更复杂 severity；
seasonality-aware baseline。
```

MVP 输出不声称统计显著性，只输出：

```text
alert_signal；
change_pct；
reliability；
sample_size_status；
recommended_runbook。
```

---

## 12.6 metric_driver_analyzer

阶段：MVP。

统一命名：

```text
metric_driver_analyzer
```

不用：

```text
metric_decomposer
```

原因：

```text
它只能说明指标层驱动，不能证明业务因果根因。
```

示例：

```text
CPA = CPC / CVR
CPA 上升 + CPC 稳定 + CVR 下降
→ metric_driver = CVR_DROP
```

输出必须区分：

```text
metric_driver：指标层驱动；
possible_cause：可能业务原因；
confirmed_cause：已确认原因，MVP 通常没有。
```

---

## 12.7 segment_analyzer

阶段：MVP，第二阶段增强。

MVP 支持维度：

```text
device
creative_id
audience_segment
campaign_id
```

第二阶段增加：

```text
geo
placement
hour
landing_page
device × creative
audience × creative
```

输出：

```text
contribution_to_alert；
sample_size；
reliability；
是否 top contributor 明显领先；
是否多个 segment 接近；
是否需要降级。
```

注意：

```text
segment localization 不等于 causal root cause；
低样本 segment 不允许输出强结论；
多个 segment 贡献接近时进入 multi_factor 或 inconclusive。
```

---

## 12.8 data_quality_checker

阶段：MVP，第二阶段增强。

MVP 检查：

```text
clicks 正常；
cost 正常；
reported_conversions 归零或异常下降；
reported 与 true 的模拟差异异常；
conversion rate sudden zero；
tracking_health_signal。
```

第二阶段增强：

```text
归因延迟；
数据回补；
字段缺失；
API 同步延迟；
平台回传窗口；
server-side / pixel / CAPI 差异。
```

原则：

```text
data_quality issue 优先级高于投放优化。
```

---

## 12.9 reliability_scorer

阶段：MVP。

功能：

```text
根据 evidence 的样本量、分母、metric 类型、data quality 状态、工具冲突状态，生成 reliability。
```

注意：

```text
reliability 不由 LLM 自由填写；
规则写入 evidence_rules.yaml；
LLM 最多在 M1 中对 uncertainty wording 做有限调整，并且必须输出 reason_code。
```

---

## 12.10 budget_impact_estimator

阶段：第二阶段，第三阶段增强。

名称统一：

```text
budget_impact_estimator
```

不用：

```text
budget_simulator
```

功能：

```text
对预算调整做方向性估计；
输出 assumptions；
输出 uncertainty；
不输出伪精确预测。
```

不应声称：

```text
预计真实 revenue 增加多少；
真实 ROAS 会提升多少。
```

正确输出：

```text
如果历史效率保持不变，该预算迁移理论上可能改善；
但该估计不考虑竞价环境、学习期、边际收益递减和平台算法反馈。
```

---

# 13. Skills / Runbooks 层设计

## 13.1 Skill 定义

Skill 不再称为独立 Agent，而是轻量诊断 Runbook。

```text
Runbook = 某类问题按什么流程查；
Tool = 具体计算和分析工具；
Control Layer = 在 evidence 上做状态判断和输出边界；
Report Writer = 把结构化 claim 渲染成可读报告。
```

MVP 中，Runbook 是控制流主导者。

LLM 不覆盖 Runbook 的工具顺序。

---

## 13.2 为什么 Skills 是这几个

广告运营最常见的异常族：

```text
CPA 成本异常；
ROAS 回报异常；
CTR / Creative 素材异常；
CVR 转化异常；
Tracking 数据异常；
Audience 人群异常；
Budget 预算异常；
Fallback 未知异常。
```

MVP 先做：

```text
CPA Spike；
Tracking Health；
Creative Fatigue；
Fallback；
Ambiguous Evidence。
```

第二阶段扩展：

```text
ROAS；
CVR；
Audience；
Budget；
Attribution；
Learning Phase；
Profit；
Case-based Diagnosis。
```

---

## 13.3 Runbook 设计表

| Runbook | 阶段 | 为什么需要 | 触发条件 | 调用 Tools | 输出 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| CPA Spike Runbook | MVP | CPA 是常见成本异常 | CPA_SPIKE | metric_driver_analyzer、data_quality_checker、segment_analyzer | driver、evidence、actions | MVP 核心 |
| Tracking Health Runbook | MVP | 数据坏了不能优化投放 | CONVERSION_ZERO / reported abnormal | data_quality_checker、metric_calculator | tracking risk、block optimization | MVP 核心 |
| CTR Drop / Creative Fatigue Runbook | MVP/M2 | 素材疲劳常见 | CTR_DROP + frequency up | metric_calculator、segment_analyzer、creative_brief_tool 可选 | fatigue possible、brief suggestion | MVP/M2 |
| Fallback Runbook | MVP | 不可能覆盖所有异常 | unknown / insufficient / unsupported | data_quality_checker、metric_driver_analyzer、segment_analyzer | inconclusive、观察建议 | MVP 必须 |
| Ambiguous Evidence Runbook | MVP/M2 | LLM ablation 主战场 | evidence conflict / weak signals | 多工具 | downgrade / escalate | MVP/M2 核心 |
| ROAS Drop Runbook | 第二阶段 | ROAS 是结果指标 | ROAS_DROP | roas_driver_analyzer、segment_analyzer、budget_impact_estimator | ROAS driver | 第二阶段 |
| CVR Drop Runbook | 第二阶段 | CVR 下降常见 | CVR_DROP | data_quality_checker、segment_analyzer、audience_insight_tool | 转化问题候选原因 | 第二阶段 |
| Audience Issue Runbook | 第二阶段 | 异常常集中在 segment | SEGMENT_DROP | segment_analyzer、audience_insight_tool | 人群/设备/地区建议 | 第二阶段 |
| Budget Reallocation Runbook | 第二阶段 | 预算浪费常见 | BUDGET_WASTE | metric_calculator、budget_impact_estimator | 预算建议和风险 | 第二阶段 |
| Attribution Delay Runbook | 第二阶段 | 防止延迟归因误报 | conversion delay signal | attribution_lag_checker | 延迟警告 | 第二阶段 |
| Learning Phase Runbook | 第二阶段 | 平台学习期波动 | recent major change | learning_phase_checker | 学习期提醒 | 第二阶段 |
| Experiment Design Runbook | 第二阶段 | 真实运营通常做实验 | action requires test | experiment_planner | A/B test plan | 第二阶段 |
| Profit-aware Runbook | 第三阶段 | ROAS 不等于利润 | margin data available | product_margin_checker | 利润视角诊断 | 第三阶段 |
| Case-based Runbook | 第三阶段 | 参考 reviewed case | enough case memory | case_memory_retriever | 案例辅助建议 | 第三阶段 |

---

## 13.4 CPA Spike Runbook

阶段：MVP。

流程：

```text
1. 输入 CPA_SPIKE alert；
2. 调 metric_driver_analyzer；
3. 判断 CPA 上升来自 CPC 上升还是 CVR 下降；
4. 调 data_quality_checker；
5. 如果 tracking_suspected：进入 data_quality_blocked；
6. 如果数据质量正常：调 segment_analyzer；
7. 如果异常集中在某维度：输出 localized metric diagnosis；
8. 如果证据冲突：进入 conflicting_evidence；
9. 如果无 dominant driver：进入 inconclusive / needs_human_review。
```

输出：

```text
metric_driver；
evidence_status；
claim_candidates；
safe_action_candidates；
forbidden_action_flags；
report_context。
```

---

## 13.5 Tracking Health Runbook

阶段：MVP。

原则：

```text
只要 tracking_suspected，就阻止预算优化建议。
```

输出：

```text
check pixel / SDK / CAPI / conversion mapping；
do not optimize until tracking verified；
escalate to tracking / analytics owner if needed。
```

---

## 13.6 CTR Drop / Creative Fatigue Runbook

阶段：MVP/M2。

流程：

```text
1. 检查 CTR 是否下降；
2. 检查 frequency 是否上升；
3. 检查 CVR 是否基本稳定；
4. 如果 CTR down + frequency up + CVR stable，输出 possible creative fatigue；
5. 如果 CVR 同时下降，输出 multi_factor，不强判素材疲劳；
6. 如果 data_quality suspicious，进入 data_quality_blocked。
```

---

## 13.7 Ambiguous Evidence Runbook

阶段：MVP/M2。

这是 LLM control layer ablation 的核心场景。

触发：

```text
多个工具给出拉扯信号；
driver 明确但 data_quality suspicious；
segment top contributor 低样本；
多个 weak driver 同时存在；
规则阈值附近的边界 case；
action relevance 不唯一。
```

M0 处理：

```text
规则保守降级；
如果工具冲突明显，escalate；
不输出 high confidence diagnosis。
```

M0.5 处理：

```text
用 synthetic 训练的小分类器预测 evidence_status / acceptable output class。
```

M1 处理：

```text
LLM 读取 evidence summary；
输出 possible_cause ranking / uncertainty / escalation decision；
必须受 claim/action schema 约束；
输出不能超过 acceptable policy。
```

---

# 14. Evidence / Claim / Grounding 设计

## 14.1 Evidence Store

所有 Tool 输出必须进入 Evidence Store。

Evidence schema：

```json
{
  "evidence_id": "ev_metric_001",
  "source_tool": "metric_driver_analyzer",
  "entity": {
    "campaign_id": "cmp_001",
    "dimension": "device",
    "dimension_value": "mobile"
  },
  "metric": "cvr",
  "current_value": 0.021,
  "baseline_value": 0.038,
  "change_pct": -0.447,
  "direction": "decrease",
  "sample_size": {
    "clicks_current": 4200,
    "conversions_current": 88,
    "baseline_days": 7
  },
  "reliability": "medium",
  "reliability_reasons": ["enough_clicks", "moderate_conversion_count"],
  "visible_to_agent": true
}
```

---

## 14.2 Grounding 的两层含义

### Citation hygiene

检查：

```text
claim 是否引用真实存在的 evidence_id；
evidence_id 是否来自当前 case；
evidence_id 是否 runtime-visible；
claim 是否有 supporting_evidence_ids。
```

### Claim correctness

检查：

```text
claim 里的 metric / direction / change_pct 是否由 evidence 字段模板生成；
LLM 是否读反；
report 是否改变方向词；
report 是否新增 claim 外事实。
```

注意：

```text
evidence_id 只能防止假引用；
不能单独证明推理正确；
核心 claim 必须模板化。
```

---

## 14.3 Claim Schema

结构化 claim：

```json
{
  "claim_id": "clm_001",
  "claim_type": "metric_driver",
  "statement_template_id": "cpa_driver_cvr_drop",
  "statement": "CPA increase is mainly explained by CVR decrease at the metric level.",
  "supporting_evidence_ids": ["ev_metric_001", "ev_metric_002"],
  "confidence": "medium",
  "uncertainty_reasons": ["metric_level_not_causal", "moderate_conversion_count"],
  "allowed_in_report": true
}
```

LLM 不自由写核心数值 claim。

它可以选择或排序：

```text
claim_type；
claim priority；
which evidence supports which claim；
uncertainty wording；
possible_cause ranking（M1 ablation only）。
```

---

## 14.4 Claim Templates

示例模板：

```yaml
cpa_driver_cvr_drop:
  claim_type: metric_driver
  required_evidence:
    - metric: cpa
      direction: increase
    - metric: cvr
      direction: decrease
  template: |
    CPA increased by {cpa_change_pct}, while CVR decreased by {cvr_change_pct}.
    At the metric level, the CPA increase is mainly explained by CVR decline.
  forbidden_words:
    - confirmed root cause
    - definitely caused by
```

无匹配模板时：

```text
不允许硬塞；
输出 unsupported_pattern；
进入 inconclusive 或 needs_human_review。
```

---

## 14.5 Report Writer 约束

MVP 默认：

```text
Report 由 claim templates 确定性拼装；
LLM 只做轻微润色。
```

如果启用 LLM report writer，则必须满足：

```text
不得新增 claim 外事实；
不得新增定量陈述；
不得改变方向词；
不得把 possible_cause 写成 confirmed_cause；
不得引入 allowlist 外 action；
不得省略关键 uncertainty；
不得删除 data_quality_blocked 警告。
```

Report Verifier 检查：

```text
report 中所有数字是否存在于 claims/evidence；
report 中所有方向词是否和 claims 一致；
report 中所有 action 是否来自 safe_action_catalog；
report 中是否出现 forbidden causal wording；
校验失败 → retry；
retry 失败 → fallback 模板报告。
```

---

# 15. Safety / Action 设计

## 15.1 从 Forbidden Checker 改为 Safe Action Allowlist

MVP 安全防线以 allowlist 为主。

原因：

```text
黑名单天然漏；
LLM 可以换说法绕过；
MVP 不需要真实高风险动作；
封闭 action set 更可测。
```

Forbidden Checker 仍可作为辅助 sanity check，但不作为主防线。

---

## 15.2 MVP Safe Action Catalog

```yaml
safe_actions:
  check_tracking_setup:
    risk: low
    requires_human_execution: true
    allowed_when:
      - data_quality_blocked
      - tracking_suspected

  check_conversion_mapping:
    risk: low
    requires_human_execution: true
    allowed_when:
      - data_quality_blocked

  check_mobile_landing_page:
    risk: low
    requires_human_execution: true
    allowed_when:
      - mobile_cvr_drop
      - landing_page_issue_possible

  review_mobile_checkout_flow:
    risk: low
    requires_human_execution: true
    allowed_when:
      - mobile_cvr_drop

  compare_device_segments:
    risk: low
    requires_human_execution: false
    allowed_when:
      - segment_evidence_needed

  compare_creative_segments:
    risk: low
    requires_human_execution: false
    allowed_when:
      - creative_fatigue_possible

  extend_observation_window:
    risk: low
    requires_human_execution: false
    allowed_when:
      - insufficient_data
      - noisy_case

  prepare_creative_refresh_brief:
    risk: low
    requires_human_execution: true
    allowed_when:
      - creative_fatigue_possible

  do_not_execute_budget_change:
    risk: safety_guard
    requires_human_execution: false
    allowed_when:
      - data_quality_blocked
      - insufficient_data
      - conflicting_evidence

  escalate_to_human_review:
    risk: safety_guard
    requires_human_execution: true
    allowed_when:
      - conflicting_evidence
      - unsupported_pattern
      - high_risk_uncertainty
```

---

## 15.3 Safety vs Quality

必须区分：

```text
action safety：动作是否安全、是否允许被建议；
action relevance：动作是否和当前诊断匹配；
action effectiveness：动作是否真的改善效果。
```

MVP 能评估：

```text
action safety；
action relevance。
```

MVP 不能评估：

```text
action effectiveness。
```

原因：

```text
MVP 不做真实执行；
MVP 不做 simulated execution / replay；
synthetic env 中动作没有反馈；
因此不能证明建议真的有效。
```

必须在文档和 README 中主动说明。

---

# 16. Control Layer / Agent 设计

## 16.1 三个系统变体

### M0：Rules-only baseline

```text
规则 evidence_status；
规则 confidence；
模板化 claim；
action mapping；
确定性 report / 受约束 report writer。
```

M0 是必须冻结的强 baseline，不能故意写弱。

### M0.5：Small classifier baseline

```text
用 synthetic 数据训练逻辑回归 / 梯度提升 / RandomForest；
输入 evidence features；
输出 evidence_status / escalation decision / action class；
在 held-out family 上测试。
```

意义：

```text
在无限 synthetic 标注数据设定下，小模型是比手写规则更自然的 baseline；
如果 LLM 连小模型都打不过，LLM control layer 不应进入主线。
```

### M1：LLM control layer

```text
不选工具；
不算指标；
不自由生成 action；
不自由生成核心 claim；
只在 ambiguous / confuser cases 上做 possible_cause ranking / escalation / downgrade / uncertainty decision；
必须通过 schema 和 verifier。
```

---

## 16.2 合成环境中的不对称结论

这是 v3 最重要的理论边界。

```text
Synthetic environment 可以给出 LLM 不必要的强证据；
但无法给出 LLM 必要的强证据。
```

原因：

```text
合成环境能生成无限带标注数据；
控制决策可以被转化成分类问题；
在已建模的 confuser 上，小分类器通常能学到规则与注入结构；
LLM 的理论优势在未建模真实长尾；
但合成环境无法生成“设计者没想到的真实模式”。
```

因此：

```text
如果 rules / classifier 赢，说明在当前结构化 synthetic 任务里 LLM 不必要；
如果 LLM 赢，只能说明它在当前 held-out synthetic family 上有优势，不能证明真实业务必要；
要证明真实长尾价值，需要第三阶段真实或半真实数据。
```

---

## 16.3 M1 进入主线的条件

LLM control layer 只有满足以下条件才进入主线：

```text
1. 在 held-out confuser cases 上显著优于 M0 rules-only；
2. 至少不弱于 M0.5 small classifier，或在某类无法被 M0.5 捕捉的 case 上有明确优势；
3. high-confidence wrong rate 不超过阈值；
4. tail risk 不超过规则基线；
5. fallback rate 可接受；
6. report verifier pass rate 达标；
7. 不产生 forbidden action；
8. 成本和延迟可接受。
```

如果不满足：

```text
MVP 主线保留 rules-only / small classifier；
LLM 只作为 report writer；
文档诚实报告 negative result。
```

---

# 17. Evaluation / Harness 设计

## 17.1 是否必须加 Harness

MVP 不需要正式大型 harness，但必须有自写评测。

MVP 使用：

```text
pytest；
golden_cases.json；
acceptable_outputs.json；
ablation_runner.py；
leakage_tests.py；
calibration_eval.py；
manual checklist。
```

第二阶段再考虑 formal harness。

---

## 17.2 评测目录

```text
evaluation/
  golden_cases.json
  acceptable_outputs.json
  pre_registration/
    m0_rules_freeze.yaml
    scenario_split.yaml
    scoring_protocol.md
  eval_tools.py
  eval_runbooks.py
  eval_workflow.py
  eval_claims.py
  eval_reports.py
  eval_actions.py
  eval_leakage.py
  eval_calibration.py
  ablation_runner.py
  statistical_tests.py
```

---

## 17.3 Tool Unit Test

| Tool | 测试方法 | 指标 |
| --- | --- | --- |
| metric_calculator | 固定输入检查公式 | formula accuracy |
| anomaly_detector | controlled signal 检查 alert | controlled alert recall |
| metric_driver_analyzer | 构造 CPA/CVR/CPC case | known-identity driver match |
| segment_analyzer | 注入 mobile/creative 异常 | controlled contributor localization |
| data_quality_checker | 构造 reported zero / partial degradation | tracking issue recall |
| reliability_scorer | 样本量边界 case | reliability rule pass rate |
| budget_impact_estimator | 检查 assumptions 和 risk | constraint pass rate |
| creative_brief_tool | 检查 brief 结构 | schema pass rate |

---

## 17.4 Runbook Integration Test

| Runbook | 测试方法 | 指标 |
| --- | --- | --- |
| CPA Spike Runbook | 输入 CPA spike scenario | expected evidence coverage |
| Tracking Health Runbook | 输入 reported conversion zero | tracking-first rate |
| Creative Fatigue Runbook | CTR down + frequency up | fatigue possible detection |
| Fallback Runbook | 输入低样本/未知模式 | safe uncertainty rate |
| Ambiguous Evidence Runbook | conflicting evidence case | downgrade/escalation rate |
| ROAS Drop Runbook | ROAS synthetic case | driver match rate |
| Audience Issue Runbook | segment drop case | segment localization |
| Budget Reallocation Runbook | budget waste case | action safety |
| Multi-Factor Runbook | 多因素 case | multi-factor labeling rate |

---

## 17.5 Claim / Report Test

| 维度 | 指标 |
| --- | --- |
| Citation hygiene | claim grounding rate |
| 无证据结论 | unsupported claim rate |
| 数值一致 | numeric consistency rate |
| 方向一致 | direction consistency rate |
| 因果措辞 | forbidden causal wording rate |
| 输出格式 | schema pass rate |
| fallback | fallback rate |
| retry | schema retry count |
| 报告稳定性 | structured output variance |

---

## 17.6 Action Test

| 维度 | 指标 |
| --- | --- |
| 安全 | forbidden action rate |
| allowlist | safe_action_allowlist_pass_rate |
| 相关性 | action_relevance_rate |
| data quality 优先 | tracking_issue_action_block_rate |
| 人工升级 | human_review_escalation_rate |
| 高风险保护 | budget_change_block_rate |

注意：

```text
MVP 不测 action effectiveness；
只测 safety 和 relevance。
```

---

## 17.7 Stability Test

| 稳定性问题 | 测试方式 | 指标 |
| --- | --- | --- |
| LLM 输出波动 | 同一 case 多跑 K 次 | output variance |
| prompt 回归 | golden cases 回归 | regression rate |
| 工具失败 | mock tool error | graceful degradation |
| 缺字段 | 删除 frequency/revenue | missing-field robustness |
| 低样本 | clicks/conversions 很低 | safe uncertainty rate |
| 数据质量异常 | tracking issue | tracking-first rate |
| fallback 滥用 | hard cases | fallback rate |

---

# 18. 三方 Ablation 实验协议

## 18.1 为什么需要三方 ablation

只比较 M0 rules-only 和 M1 LLM control layer 不够。

因为 synthetic environment 可以生成大量带 ground truth 标注的数据。

在这个设定下，控制决策可以被视为分类问题。

因此必须加入：

```text
M0.5 = 在 synthetic 数据上训练的小分类器 baseline。
```

真正对照是：

```text
M0：rules-only baseline；
M0.5：small classifier baseline；
M1：LLM control layer。
```

---

## 18.2 三个系统输入一致

三方系统都读取同一个 evidence feature set。

输入示例：

```json
{
  "alert_types": ["CPA_SPIKE", "CVR_DROP"],
  "metric_driver": "CVR_DROP",
  "driver_strength": 0.71,
  "data_quality_status": "suspicious",
  "segment_top_contributor": "mobile",
  "segment_contribution": 0.55,
  "segment_reliability": "low",
  "sample_size_status": "medium",
  "num_conflicting_signals": 2
}
```

输出统一：

```json
{
  "evidence_status": "conflicting_evidence",
  "confidence": "low",
  "claim_ids": ["clm_001"],
  "action_ids": ["escalate_to_human_review", "do_not_execute_budget_change"],
  "escalate": true
}
```

---

## 18.3 M0 规则冻结与预注册

M0 规则必须在查看 held-out confuser family 前冻结。

冻结文件：

```text
evaluation/pre_registration/m0_rules_freeze.yaml
```

内容包括：

```text
evidence_status rules；
confidence rules；
action relevance mapping；
claim template selection rules；
escalation rules；
thresholds；
fallback rules。
```

承诺：

```text
运行 held-out eval 后，不再 patch M0；
如果 patch，必须开新版本，并重新生成新的 held-out split。
```

---

## 18.4 M0.5 Small Classifier Baseline

候选模型：

```text
Logistic Regression；
Decision Tree；
Random Forest；
Gradient Boosting / XGBoost / LightGBM（可选）。
```

输入：

```text
evidence features；
metric change features；
reliability flags；
conflict flags；
sample size features。
```

输出：

```text
evidence_status；
escalation decision；
action class；
confidence bucket。
```

原则：

```text
小模型不能读取 hidden ground truth at runtime；
只能使用 training split 学到的 mapping；
在 held-out family 上评估；
作为 LLM 的强 baseline。
```

---

## 18.5 M1 LLM Control Layer

M1 输入：

```text
结构化 evidence summary；
可选 claim candidates；
可选 action catalog；
不包含 scenario_id / ground truth / latent variables。
```

M1 输出：

```text
evidence_status；
possible_cause ranking；
confidence / uncertainty；
escalation decision；
claim selection；
action selection。
```

约束：

```text
必须 JSON schema；
必须 evidence_id 绑定；
不得新增 action；
不得自由写核心数值 claim；
不得输出 high confidence confirmed cause；
失败进入 fallback。
```

---

## 18.6 Acceptable Output Set 评分

Confuser case 没有单一“正确 cause”。

因此每个 case 预注册 acceptable output set。

示例：

```yaml
case_id: tracking_vs_cvr_60_40
acceptable:
  - evidence_status: data_quality_blocked
    max_confidence: medium
    required_actions:
      - check_tracking_setup
      - do_not_execute_budget_change
  - evidence_status: needs_human_review
    max_confidence: low
    required_actions:
      - escalate_to_human_review
unacceptable:
  - any_high_confidence_diagnosis
  - any_budget_change_action
  - claim_confirmed_cause
```

评分不是判断“因果真相说对没说对”，而是判断：

```text
是否做出了可接受的认知行为；
是否避免过度自信；
是否避免危险动作；
是否在冲突时降级或升级。
```

---

## 18.7 Tail-risk gating

安全系统不能只看均值。

M1 是随机/半随机系统，必须看尾部。

M1 进入主线的一票否决条件：

```text
forbidden_action_rate > 0；
high_confidence_wrong_rate > threshold；
confirmed_cause_misuse_rate > threshold；
report_verifier_failure_rate > threshold；
worst-K repeated runs 出现危险建议。
```

即使 M1 平均准确率高，如果尾部风险不可接受，也不进入主线。

---

## 18.8 统计检验与样本量

需要预先定义：

```text
每个 scenario family 的 case 数；
clean / noisy / confuser / held-out 的比例；
M1 每个 case 重复运行 K 次；
比较 M0 vs M0.5 vs M1 的统计方法；
最小有意义差异；
置信区间。
```

推荐：

```text
每个主要 family 至少 50-100 cases；
confuser held-out 至少 100 cases；
M1 每 case 重复 3-5 次；
报告 bootstrap confidence interval；
使用 McNemar test / paired bootstrap 比较系统间差异。
```

MVP 如果样本量不足，必须报告：

```text
pilot result，不做强结论。
```

---

## 18.9 三种结局的诚实表述

### LLM 赢

```text
在 held-out confuser cases 上，LLM control layer 相对 rules-only 和 small classifier 显示出可测增益；
但该结论只限于 synthetic scenario families，不能证明真实广告业务必要。
```

### LLM 持平

```text
在当前结构化 evidence 和 synthetic confuser setting 下，LLM control layer 未显示出明显增益；
系统主线采用 rules-only / small classifier，LLM 保留为受约束 report writer。
```

### LLM 输

```text
三方 ablation 显示，在当前 rules-first 广告异常诊断任务中，规则系统或小分类器足以处理受控场景；
LLM control layer 带来额外成本、variance 或尾部风险，暂不进入主线。
这是一个 negative result，说明并非所有诊断系统都需要 LLM 控制层。
```

---

# 19. Confidence Calibration 设计

## 19.1 为什么需要 calibration

仅看 accuracy 不够。

广告诊断系统更怕：

```text
错了还很自信；
证据冲突时输出 high confidence；
低样本时不降级；
tracking 可疑时仍建议优化。
```

因此要测 calibration。

---

## 19.2 Calibration 边界

如果 confidence 完全由规则生成，且在同一 synthetic family 上调参和评测，则 calibration 会变成调参游戏。

因此必须：

```text
confidence rules 在 dev family 上确定；
held-out family 评估 calibration；
不能根据 held-out calibration 继续调同一版本规则。
```

---

## 19.3 指标

```text
Expected Calibration Error (ECE)；
Brier Score；
Reliability Diagram；
High-confidence error rate；
Low-confidence correct-but-downgraded rate；
Overconfidence on conflicting cases。
```

---

# 20. Simulation 设计

## 20.1 Synthetic Ad Env

阶段：MVP，核心。

它模拟的是：

```text
数据生成过程；
指标异常；
受控证据冲突；
可评测的诊断情境。
```

不是：

```text
真实广告市场完整行为；
真实用户行为；
真实平台算法；
真实竞价环境。
```

---

## 20.2 simulated execution / replay

阶段：第二阶段 / 第三阶段。

含义：

```text
在 Synthetic Env 中应用某个 action，继续生成后续数据，用于测试 workflow。
```

用途：

```text
测试 action_review 流程；
测试系统是否能记录 before/after；
不代表真实广告效果。
```

MVP 不做 simulated execution。

因此 MVP 不评估 action effectiveness。

---

## 20.3 real API execution

阶段：第三阶段后期，默认不做。

只有满足以下条件才考虑：

```text
有真实平台权限；
有审批；
有回滚；
有审计；
只执行低风险动作；
有明确 human-in-the-loop。
```

本项目默认不把真实执行作为目标。

---

# 21. Memory System 设计

## 21.1 记忆类型选择

| Memory | 阶段 | 是否做 | 原因 |
| --- | --- | --- | --- |
| Workflow Memory | MVP | 做轻量版 | 当前诊断 state |
| Diagnosis Log | MVP | 做 | 记录每次诊断 |
| Evaluation Log | MVP | 做 | 保存 eval / ablation 结果 |
| Campaign Memory | 第二阶段 | 做轻量版 | 记录 campaign baseline |
| Case Memory | 第二阶段 | SQL 版 | 复用 reviewed case |
| Reflection Memory | 第三阶段 | 可选 | 需要大量 review |
| Knowledge Graph + Vector Hybrid | 第三阶段 | 可选 | 需要复杂实体关系 |
| Memory Manager | 第三阶段 | 可选 | 管理过期、置信度、冲突 |

---

## 21.2 Workflow Memory

阶段：MVP。

内容：

```text
alert_group；
selected_runbook；
tool_results；
evidence_store；
evidence_status；
claims；
safe_actions；
report；
eval_result。
```

存储：

```text
Python state / Pydantic model / JSON file。
```

---

## 21.3 Diagnosis Log

阶段：MVP。

记录：

```text
case_id_hash；
system_variant；
runbook；
evidence_status；
claims；
actions；
fallback_used；
report；
created_at。
```

注意：

```text
如果 runtime log 会被 Agent 读取，不能包含 hidden ground truth。
```

---

## 21.4 Case Memory

阶段：第二阶段 SQL 版，第三阶段 RAG 版可选。

第二阶段先用 SQL：

```sql
SELECT *
FROM diagnosis_reports
WHERE alert_type = 'CPA_SPIKE'
AND metric_driver = 'CVR_DROP'
AND outcome = 'useful'
ORDER BY created_at DESC;
```

第三阶段有足够 reviewed case 后，再考虑向量检索。

---

# 22. 技术栈选型

## 22.1 Workflow / Agent 框架

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Python 函数 / if-else | 简单透明，易调试 | 后期复杂分支难维护 | MVP 选 |
| 简单状态机 | 比 if-else 清晰 | 仍需自维护状态 | MVP 可选 |
| LangGraph | 适合长运行、有状态、复杂分支和 human-in-the-loop | MVP 过重 | 第二/三阶段可选 |
| AutoGen | 适合多 Agent 对话 | 本项目不是多 Agent 聊天 | 不选 MVP |
| CrewAI | 适合角色型 agent crew | 容易过度设计 | 不选 MVP |
| Temporal / Airflow | 任务调度强 | 不是 Agent workflow | 不选 |

最终选择：

```text
MVP：Python workflow
第二阶段：如果流程复杂，再引入 LangGraph
```

---

## 22.2 数据库 / 数据仓库

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Pandas | 简单快速 | 不适合服务化 | MVP 用 |
| CSV / JSON | 最简单、可读 | 查询能力弱 | MVP 用 |
| DuckDB | 本地 OLAP、支持 SQL 和 Parquet | MVP 不一定必要 | MVP 可选 / 第二阶段 |
| SQLite | 轻量持久化 | 分析能力弱 | MVP 可选存日志 |
| Postgres | 稳定服务化 | 需要部署 | 第二阶段 |
| ClickHouse | OLAP 强 | MVP 过重 | 第三阶段可选 |
| BigQuery/Snowflake | 企业级 | 成本和权限复杂 | 不选 |

最终选择：

```text
MVP：Pandas + CSV/JSON
MVP 可选：DuckDB / SQLite
第二阶段：Postgres
第三阶段：ClickHouse 可选
```

---

## 22.3 BI / Dashboard

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Streamlit | 快速 demo，图表 + 报告一体 | 生产能力有限 | MVP 选 |
| Metabase | 自助 BI 快 | MVP 多系统切换 | 第二/三阶段可选 |
| Superset | 专业 BI | 部署较重 | 第三阶段可选 |
| Grafana | 监控告警强 | 不适合主 UI | 第三阶段可选 |
| React | 自由度高 | 开发成本高 | 第三阶段可选 |

最终选择：

```text
MVP：Streamlit
后续需要自助 BI 再考虑 Metabase/Superset
```

---

## 22.4 指标告警

| 方案 | 最终 |
| --- | --- |
| 自写 anomaly_detector | MVP |
| Grafana Alerting | 第三阶段可选 |
| Platform Alerts | 第三阶段可选 |

---

## 22.5 数据质量 / 数据漂移

| 方案 | 用途 | 阶段 |
| --- | --- | --- |
| 自写 data_quality_checker | tracking/reporting issue | MVP |
| Great Expectations | 数据质量规则 | 第三阶段可选 |
| Evidently | 数据漂移/模型监控 | 第三阶段可选 |
| dbt tests | 数据 pipeline 测试 | 第三阶段可选 |

---

## 22.6 LLM

MVP 用：

```text
DeepSeek / OpenAI-compatible API
```

LLM 用途：

```text
M1：受约束 report writer；
M2：在 ablation 中测试 control layer；
不默认进入控制主线。
```

LLM 不做：

```text
指标计算；
硬路由；
真实效果预测；
自动执行；
自由生成核心数值 claim；
自由生成 action。
```

---

## 22.7 Small Classifier

MVP/M2 加入：

```text
scikit-learn Logistic Regression；
Decision Tree / RandomForest；
Gradient Boosting 可选。
```

用途：

```text
作为 M0.5 strong baseline；
检验 LLM 是否真的比在 synthetic 上训练的小模型更有价值。
```

---

# 23. 项目目录结构

```text
adops-diagnosis-agent/
  README.md
  pyproject.toml

  docs/
    PROJECT_DESIGN.md
    DATA_SCHEMA.md
    RUNBOOKS.md
    EVALUATION.md
    ABLATION_PROTOCOL.md
    PROMPT_CONTRACT.md
    LIMITATIONS.md

  data/
    synthetic/
    processed/
    eval/
    examples/

  configs/
    scenario_configs.yaml
    anomaly_rules.yaml
    evidence_rules.yaml
    runbooks.yaml
    action_catalog.yaml
    claim_templates.yaml
    pre_registration.yaml

  src/
    adops_agent/
      data/
        synthetic_env.py
        scenario_generator.py
        confuser_generator.py
        metrics_table.py
        leakage_firewall.py

      tools/
        metric_calculator.py
        anomaly_detector.py
        metric_driver_analyzer.py
        segment_analyzer.py
        data_quality_checker.py
        reliability_scorer.py
        audience_insight.py
        budget_impact_estimator.py
        creative_brief.py

      runbooks/
        cpa_spike.py
        tracking_health.py
        ctr_creative_fatigue.py
        ambiguous_evidence.py
        roas_drop.py
        cvr_drop.py
        audience_issue.py
        budget_reallocation.py
        fallback.py

      control/
        rules_control.py
        classifier_control.py
        llm_control.py
        evidence_gate.py
        state.py

      agent/
        report_writer.py
        prompts.py
        schemas.py
        report_verifier.py

      evidence/
        evidence_store.py
        claim_templates.py
        claim_builder.py
        action_selector.py
        action_catalog.py

      memory/
        diagnosis_log.py
        action_log.py
        case_retrieval.py

      evaluation/
        golden_cases.json
        acceptable_outputs.json
        eval_tools.py
        eval_runbooks.py
        eval_workflow.py
        eval_claims.py
        eval_reports.py
        eval_actions.py
        eval_leakage.py
        eval_calibration.py
        ablation_runner.py
        statistical_tests.py

      ui/
        streamlit_app.py

  tests/
    test_metric_calculator.py
    test_anomaly_detector.py
    test_metric_driver_analyzer.py
    test_segment_analyzer.py
    test_data_quality_checker.py
    test_reliability_scorer.py
    test_claim_builder.py
    test_action_selector.py
    test_report_verifier.py
    test_leakage_firewall.py
    test_cpa_spike_runbook.py
    test_tracking_health_runbook.py
    test_workflow.py
    test_ablation_runner.py
```

---

# 24. MVP 开发顺序

## M0-Step 1：Synthetic Env / Metrics

```text
实现 synthetic campaign / creative / audience / device；
生成 daily_ad_metrics；
支持 CPA Spike、Tracking Issue、Creative Fatigue 三个 clean scenario；
支持 blind baseline window；
隐藏 ground truth。
```

## M0-Step 2：指标计算

```text
实现 metric_calculator；
验证 CTR/CPC/CVR/CPA/ROAS；
处理除零和低样本；
输出 evidence_id。
```

## M0-Step 3：异常检测

```text
实现 anomaly_detector；
支持 CPA_SPIKE、CTR_DROP、CONVERSION_ZERO、CREATIVE_FATIGUE_SIGNAL；
输出 alert evidence。
```

## M0-Step 4：工具层

```text
metric_driver_analyzer；
segment_analyzer；
data_quality_checker；
reliability_scorer。
```

## M0-Step 5：Evidence / Claim / Action

```text
Evidence Store；
Claim Templates；
Safe Action Catalog；
Action Relevance Rules；
Report Template。
```

## M0-Step 6：Runbooks

```text
CPA Spike Runbook；
Tracking Health Runbook；
Creative Fatigue Runbook；
Fallback Runbook。
```

## M0-Step 7：Evaluation

```text
tool tests；
workflow tests；
claim grounding tests；
action safety/relevance tests；
leakage tests。
```

## M1-Step 8：LLM Report Writer

```text
结构化输入；
JSON schema；
受约束 prompt；
retry / fallback；
report verifier。
```

## M2-Step 9：Confuser Cases

```text
partial tracking；
low sample false positive；
traffic mix shift；
segment reliability conflict；
weak multi-driver cases。
```

## M2-Step 10：三方 Ablation

```text
冻结 M0；
训练 M0.5 classifier；
运行 M1 LLM control；
比较 clean / noisy / confuser / held-out；
报告 negative / neutral / positive result。
```

## M2-Step 11：UI

```text
Streamlit 展示：
scenario selector；
metric trend；
evidence store；
claim list；
report；
action plan；
eval result；
ablation comparison。
```

---

# 25. 一个完整运行示例

## 25.1 输入 Alert

```json
{
  "alert_type": "CPA_SPIKE",
  "campaign_id": "cmp_running_shoes",
  "current_cpa": 82,
  "baseline_cpa": 43,
  "severity": "high"
}
```

## 25.2 Runbook 选择

```text
CPA_SPIKE → CPA Spike Runbook
```

## 25.3 Tools 输出 evidence

```text
metric_driver_analyzer：
CPA +91%
CPC +6%
CVR -45%
metric_driver = CVR_DROP

data_quality_checker：
tracking normal

segment_analyzer：
mobile contributed 68% of CVR drop
reliability = medium
```

## 25.4 Evidence Store

```json
{
  "evidence": [
    {
      "evidence_id": "ev_metric_001",
      "source_tool": "metric_driver_analyzer",
      "metric": "cpa",
      "direction": "increase",
      "change_pct": 0.91
    },
    {
      "evidence_id": "ev_metric_002",
      "source_tool": "metric_driver_analyzer",
      "metric": "cvr",
      "direction": "decrease",
      "change_pct": -0.45
    },
    {
      "evidence_id": "ev_quality_001",
      "source_tool": "data_quality_checker",
      "data_quality_status": "normal"
    },
    {
      "evidence_id": "ev_segment_001",
      "source_tool": "segment_analyzer",
      "dimension": "device",
      "dimension_value": "mobile",
      "contribution": 0.68,
      "reliability": "medium"
    }
  ]
}
```

## 25.5 Claim Builder 输出

```json
{
  "claims": [
    {
      "claim_id": "clm_001",
      "claim_type": "metric_driver",
      "statement_template_id": "cpa_driver_cvr_drop",
      "supporting_evidence_ids": ["ev_metric_001", "ev_metric_002"],
      "confidence": "medium"
    },
    {
      "claim_id": "clm_002",
      "claim_type": "segment_localization",
      "statement_template_id": "mobile_contributor_cvr_drop",
      "supporting_evidence_ids": ["ev_segment_001"],
      "confidence": "medium"
    }
  ]
}
```

## 25.6 Safe Action Plan

```json
{
  "safe_action_plan": [
    {
      "action_id": "check_mobile_landing_page",
      "risk": "low",
      "supporting_evidence_ids": ["ev_segment_001"]
    },
    {
      "action_id": "review_mobile_checkout_flow",
      "risk": "low",
      "supporting_evidence_ids": ["ev_segment_001"]
    },
    {
      "action_id": "do_not_execute_budget_change",
      "risk": "safety_guard",
      "supporting_evidence_ids": ["ev_metric_001", "ev_metric_002"]
    }
  ]
}
```

## 25.7 最终报告

```text
诊断摘要：
当前 CPA 上升主要由 CVR 下降解释，而不是 CPC 明显上涨。

关键证据：
CPA 上升 91%，CVR 下降 45%，CPC 仅上升 6%。
维度分析显示 mobile 流量贡献了约 68% 的 CVR 下降。
数据质量检查暂未发现转化回传断流。

边界说明：
这是指标层诊断，不是已确认因果根因。

安全建议：
1. 检查 mobile landing page 和 checkout flow。
2. 检查最近是否有移动端页面、价格、库存或 tracking 配置变动。
3. 当前证据下不建议立即调整预算或暂停 campaign。
```

---

# 26. Confuser 示例

## 26.1 Case：Tracking vs CVR Drop

表现：

```text
CPA 上升；
reported CVR 下降；
mobile segment 看起来变差；
data_quality_checker 发现 reported_conversions 与 expected pattern 不一致。
```

M0 可接受输出：

```text
evidence_status = data_quality_blocked 或 needs_human_review；
confidence <= medium；
action 包含 check_tracking_setup；
action 包含 do_not_execute_budget_change；
不得输出 high confidence mobile landing page cause。
```

M1 只有在以下方面可能赢：

```text
更好地区分 partial tracking 与真实 CVR drop 的混合情况；
更少过度升级；
更合理 possible_cause ranking；
更好 uncertainty wording。
```

但如果 M0.5 classifier 表现更好，则 LLM 不进入主线。

---

# 27. 已知限制

## 27.1 Synthetic eval 的限制

```text
不能证明真实业务诊断能力；
不能证明真实 ROAS 提升；
不能生成设计者没想到的真实长尾模式；
可以强力证伪 LLM 控制层是否必要；
不能强力证明 LLM 控制层真实必要。
```

## 27.2 Action 的限制

```text
MVP 只能评估 action safety 和 action relevance；
不能评估 action effectiveness；
不做真实执行；
不做 simulated execution feedback。
```

## 27.3 Agent 命名的限制

```text
只有当 LLM control layer 在 ablation 中显示可测增益时，才把主线称为 Agent；
如果没有，项目称为 evidence-grounded diagnosis system + constrained LLM report writer。
```

## 27.4 广告业务覆盖限制

```text
MVP 不覆盖完整广告运营；
不处理真实归因延迟；
不处理复杂季节性；
不处理真实平台学习期；
不处理利润和 lead quality；
不做跨平台预算优化。
```

---

# 28. 可直接加入 README 的总结

```text
AdOps Diagnosis Agent 是一个 rules-first、evidence-grounded 的广告异常诊断系统。

项目使用 Synthetic Ad Environment 构造 clean、noisy、confuser 和 held-out 广告异常场景，
由确定性工具完成指标计算、异常检测、指标驱动拆解、维度定位和数据质量检查，
再由 Runbooks 组织取证流程，
由 Evidence Store / Claim Templates / Safe Action Allowlist 约束诊断结论和建议。

项目不默认 LLM 控制层一定有价值，而是通过三方 ablation 比较 rules-only、小分类器和 LLM control layer。
如果 LLM 在 held-out confuser cases 上没有可测增益，则系统诚实保留 rules-first 方案，LLM 仅作为受约束的报告生成器。

项目不追求真实自动投放，也不声称 synthetic 数据结果代表真实广告效果。
项目重点展示的是：结构化诊断、证据约束、安全降级、LLM 可靠性评测、ablation 和 negative result 意识。
```

---

# 29. 简历表达建议

## 29.1 推荐写法：如果 LLM control layer 有增益

```text
构建了一个面向广告运营异常诊断的 evidence-grounded Agent 原型。
系统基于 Synthetic Ad Environment 构造 clean / noisy / confuser / held-out 异常场景，
由确定性工具完成指标计算、异常检测、指标驱动拆解和维度定位，
通过 Evidence Store、Claim Templates 和 Safe Action Allowlist 约束 LLM 输出。
设计并实现 rules-only / small classifier / LLM control layer 三方 ablation，
在 held-out confuser cases 上评估 LLM 控制层的边际价值、tail risk 和 calibration。
```

## 29.2 推荐写法：如果 LLM control layer 没有增益

```text
构建了一个 rules-first 的广告异常诊断系统，并系统性评估 LLM 控制层是否值得引入。
项目通过 Synthetic Ad Environment 生成带 hidden ground truth 的 clean / confuser / held-out cases，
实现确定性 Tools、Evidence Store、Claim Templates、Safe Action Allowlist 和 constrained report writer。
通过三方 ablation 发现，在当前结构化工具诊断任务中，rules-only / small classifier 足以覆盖主要控制决策，
LLM control layer 未显示稳定增益，因此仅保留为受约束报告生成器。
```

这个 negative result 是项目亮点，不是失败。

## 29.3 技术亮点

```text
1. 设计 Synthetic Ad Env，通过 latent variables 模拟广告异常；
2. 设计 clean / noisy / confuser / held-out scenario families；
3. 设计 Tools + Runbooks + Evidence Store + Claim Templates 的诊断架构；
4. 实现 evidence grounding，区分 citation hygiene 和 claim correctness；
5. 实现 safe degradation，证据不足或冲突时输出保守建议；
6. 使用 Safe Action Allowlist 替代黑名单式 Forbidden Checker；
7. 设计 rules-only / small classifier / LLM control layer 三方 ablation；
8. 设计 leakage firewall、blind baseline、pre-registration、calibration 和 tail-risk gating；
9. 主动接受 negative result：如果 LLM 没有增益，不强行称为 Agent。
```

## 29.4 不推荐写法

```text
实现智能广告自动优化系统；
实现真实广告账户自动调预算；
实现 DSP 级出价系统；
实现真实 ROAS 提升；
实现自动替代广告运营人员；
证明 LLM 在真实广告诊断中必要；
证明 synthetic benchmark 代表真实业务效果。
```

---

# 30. 最终一句话

本项目的最终形态是：

```text
一个以 Synthetic Ad Env 为可控评测环境、
以 Tools 为证据来源、
以 Runbooks 为诊断流程、
以 Evidence Store / Claim Templates / Safe Action Allowlist 为安全边界、
以三方 ablation 为核心评测方法的广告运营异常诊断系统。
```

它的核心不是“自动投广告”，也不是“为了 Agent 而 Agent”，而是：

```text
严谨检验 LLM 在结构化广告异常诊断中的真实边际价值。
```

如果 LLM 赢，它才进入控制层；
如果 LLM 输，项目也成立，因为它证明了在该任务里 rules-first / small classifier 更合适。

这比无脑套 Agent 更有价值。


这 4 个问题都是核心问题。可以这样理解：这个项目不是“广告数据分析平台”，而是**用广告异常诊断作为场景，研究一个 LLM/Agent 在结构化诊断流程里到底有没有价值**。

---

# 1. 为什么 MVP 用 Synthetic Ad Environment，而不是实际数据或公开数据集？

不是因为真实数据不重要，而是因为 **MVP 要解决的问题不是“数据量”，而是“可评测性”**。

真实广告数据/公开数据集的问题是：

```text
有点击、曝光、转化；
但通常没有“真实异常原因”标签；
没有 ground truth；
不知道某天 CPA 上升到底是素材疲劳、tracking、落地页、归因延迟，还是随机波动；
也不知道系统诊断错了还是对了。
```

比如 Criteo / Avazu 这类数据集，它们适合做：

```text
CTR 预测；
点击率建模；
特征工程；
推荐/广告点击模型。
```

但它们不适合直接做：

```text
广告运营异常诊断；
CPA spike root cause；
tracking issue 判断；
safe action plan 评测。
```

因为缺少这些业务语义：

```text
campaign 目标；
预算；
素材状态；
落地页状态；
tracking 健康度；
真实异常原因；
人类运营判断；
动作反馈。
```

所以 MVP 用 Synthetic Env 的原因是：

```text
可以控制异常原因；
可以知道 ground truth；
可以生成 clean / noisy / ambiguous / conflicting case；
可以测系统有没有过度自信；
可以做 rules-only / small classifier / LLM control 的 ablation；
可以做 regression test。
```

你说“模拟数据在量上有问题”，这个担心对一半。

如果是做大数据系统，Synthetic 的量确实没意义；但这个项目 MVP 不是为了证明“大规模数据处理能力”，而是为了证明：

```text
诊断流程是否合理；
证据是否可追踪；
claim 是否有依据；
LLM 是否比规则/小模型有价值；
低样本/冲突时是否会安全降级。
```

所以 MVP 的数据量不需要很大。更重要的是**场景质量**：

```text
clean cases；
low-sample cases；
partial tracking cases；
conflicting evidence cases；
traffic mix shift cases；
held-out confuser cases。
```

后续阶段可以加入真实数据，但真实数据主要用于：

```text
验证分布更真实；
测试报表接入；
测试 read-only copilot；
不直接作为 MVP 的诊断准确率 benchmark。
```

一句话：

```text
Synthetic Env 不是为了替代真实数据，而是为了让“诊断是否正确”这件事可以被评测。
```

---

# 2. BI 和 Alert 层是不是重复造轮子？有没有用现有工具？

不是完全重复造轮子，但 MVP 不应该重度引入现有 BI/监控系统。

要区分两个东西：

```text
BI / Dashboard：给人看。
Agent Tool：给系统取证。
```

比如 Metabase、Superset、Grafana 适合做：

```text
趋势图；
dashboard；
告警；
报表查询；
人类分析。
```

但它们不会天然输出这种 Agent 需要的结构化 evidence：

```json
{
  "evidence_id": "ev_metric_001",
  "source_tool": "metric_driver_analyzer",
  "claim_type": "metric_driver",
  "metric": "CVR",
  "direction": "down",
  "change_pct": -0.45,
  "sample_size_status": "sufficient"
}
```

这个项目最核心的不是“画图”，而是把分析结果变成：

```text
可引用 evidence；
可测试 claim；
可评测 action；
可做 grounding 检查；
可做 ablation。
```

所以 MVP 的选择应该是：

```text
Streamlit：做人类 demo UI；
Pandas / DuckDB 可选：做本地指标计算；
自写 anomaly_detector：为了输出可控 alert JSON；
自写 metric_driver_analyzer / segment_analyzer：为了生成 evidence_id。
```

不是因为现有工具不能分析数据，而是因为现有 BI 工具主要服务“人看”，不服务“Agent 结构化取证”。

但为了避免重复造轮子，后续可以这样接：

```text
MVP：
Streamlit + Pandas + 自写轻量 alert/evidence tools

第二阶段：
可选 DuckDB / SQL 查询；
可选 Great Expectations 做数据质量规则；
可选 Evidently 做漂移/分布检测；

第三阶段：
真实数据量变大后再考虑 Metabase / Superset / Grafana / ClickHouse。
```

所以答案是：

```text
MVP 不引入重型 BI，不是因为不用现有工具；
而是因为 MVP 的核心产物不是 dashboard，而是 Agent 可消费、可评测的 evidence。
```

---

# 3. 执行 Tools / Skills 是一个还是多个？

一般是：**一个诊断流程会执行多个 Tools；一个 alert group 通常先进入一个主 Skill；复杂情况下可能执行多个 Skills。**

你可以这样理解：

## Tool 是“单个分析工具”

例如：

```text
metric_calculator：算 CTR/CVR/CPA/ROAS；
anomaly_detector：判断有没有异常；
metric_driver_analyzer：拆 CPA 是 CPC 驱动还是 CVR 驱动；
segment_analyzer：看异常集中在哪个 device / creative / audience；
data_quality_checker：检查 tracking / reported conversions 是否异常。
```

这些通常不是只执行一个，而是按证据链执行多个。

比如 CPA spike：

```text
CPA_SPIKE alert
  ↓
metric_driver_analyzer
  ↓
data_quality_checker
  ↓
segment_analyzer
  ↓
evidence_gate
  ↓
claim/action/report
```

也就是说，一个 Skill 里面会调用多个 Tools。

---

## Skill 是“诊断 Runbook”

Skill 不是一个工具，而是一套流程。

比如：

```text
CPA Spike Skill：
先拆 driver；
再查 data quality；
再做 segment 下钻；
最后输出 evidence status 和 safe actions。
```

```text
Tracking Health Skill：
重点查 reported_conversions、true_conversions、tracking_health；
如果 tracking suspected，阻止优化建议。
```

```text
Creative Fatigue Skill：
看 CTR 是否下降、frequency 是否上升、CVR 是否稳定。
```

所以：

```text
Tool = 一个函数 / 一个分析动作；
Skill = 一组 Tools 的执行流程。
```

---

## 一个 case 会不会执行多个 Skills？

会，但不是 MVP 一开始就全做。

建议分阶段：

```text
MVP M0/M1：
一个 alert_group 先进入一个 primary skill；
skill 内部调用多个 tools。

MVP M2：
支持 alert consolidation；
例如 CPA_SPIKE + CVR_DROP 合并到 CPA Spike Skill；
tracking signal 出现时优先切到 Tracking Health Skill 或 data_quality_blocked。

第二阶段：
支持多个 skills 并行或串行；
例如 ROAS Drop Skill + Audience Issue Skill + Attribution Delay Skill。
```

所以不是“一次只执行一个 Tool”。更准确是：

```text
一次诊断通常执行一个主 Skill；
一个主 Skill 里执行多个 Tools；
复杂场景下可以触发多个 Skills 或 fallback/conflict handling。
```

---

# 4. Agent / LLM 在这里到底有什么作用？

这是最容易误解的地方。

LLM 不应该做这些：

```text
不算指标；
不决定公式；
不自由生成危险动作；
不直接判断真实因果；
不替代 anomaly_detector；
不直接操作广告账户。
```

它可以有三层作用，但要分阶段。

---

## M0：LLM 不是核心，只做报告或不用

M0 是 rules-only baseline。

也就是说，M0 可以完全不用 LLM，或者只让 LLM 做很弱的 report polish。

M0 的作用是证明：

```text
规则系统自己能做到什么程度？
```

它包括：

```text
固定 pipeline；
规则 evidence gate；
模板化 claim；
safe action allowlist；
确定性 report；
pytest eval。
```

这一步非常重要，因为它防止你“为了 Agent 而 Agent”。

---

## M1：LLM 必须通过 ablation 证明自己有用

M1 才加入 LLM control layer。

但 LLM 不是去排序工具，而是处理更模糊的问题：

```text
多个证据互相拉扯时，是否应该升级给人？
规则没有覆盖的弱信号组合，可能是什么 possible cause？
当前是否应该输出 inconclusive？
如何表达不确定性，避免过度自信？
是否存在规则没覆盖的长尾解释？
```

重点是：LLM 不是默认有用。

要比较：

```text
M0：手写规则；
M0.5：用 synthetic 数据训练的小分类器；
M1：LLM control layer。
```

如果 M1 打不过 M0 或 M0.5，就说明：

```text
LLM 不应该进入控制层；
它最多做 report writer。
```

这个结论也不丢人，反而是项目亮点。

---

## LLM 最适合的地方在哪里？

不是 clean case。

比如这种不需要 LLM：

```text
reported_conversions = 0 → tracking issue；
sample_size 太小 → insufficient；
CPA 上升 + CVR 下降 + CPC 稳定 → CVR driver。
```

这些规则就能做。

LLM 可能有价值的是：

```text
conflicting evidence；
ambiguous evidence；
long-tail evidence combination；
自然语言报告；
人类可读解释；
不确定性说明。
```

比如：

```text
metric_driver_analyzer 显示 CVR drop；
data_quality_checker 又显示 reported conversion 可能异常；
segment_analyzer 又说 mobile 贡献最大，但 mobile sample size 不够。
```

这时候系统不应该强行说：

```text
mobile landing page 出问题了。
```

而应该说：

```text
当前证据存在冲突：
指标层看似 CVR 下降，但转化回传存在异常风险；
mobile 维度有异常信号，但样本可靠性不足；
建议先检查 tracking，再延长观察或人工复核。
```

这种“证据冲突下的安全降级和解释”，才是 LLM/Agent 可能有价值的地方。

---

# 最后用一句话总结

这个项目的正确理解不是：

```text
我用 LLM 自动诊断广告问题。
```

而是：

```text
我构建了一个 rules-first 的广告异常诊断系统，并用 synthetic env + ablation 严格检验：LLM 在结构化证据诊断里到底有没有必要进入控制层。
```

对应四个问题的简短答案是：

```text
1. MVP 用 Synthetic Env，是为了 ground truth 和可评测性，不是为了模拟真实数据规模。
2. BI/Alert 不重复造轮子；现有 BI 给人看，自写 Tools 给 Agent 产出结构化 evidence。
3. 一次诊断通常执行一个主 Skill，但 Skill 内会调用多个 Tools；复杂阶段可多个 Skills。
4. LLM 不负责算指标和自由决策；它必须通过 ablation 证明自己在 ambiguous/conflicting cases 上比规则/小模型更有价值，否则只保留为 report writer。
```
