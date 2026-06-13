# SPEC.md — AdOps Diagnosis Agent 权威规格文档

> 本文件是本项目唯一权威规格。AI 开发、任务拆分、代码评审、测试验收和后续文档拆分均以本文件为准。  
> 旧版设计稿只作为归档材料，不作为开发依据。  
> 本文件保留正文规格与“附录 B：初学者五问五答解释版”，并将 Rule Governance Layer 与 LLM Analyst Layer 正式集成进原有分层架构、阶段规划、模块设计、开发顺序和评测协议。
> 本版目标是：后续 AI coding / 人工开发可以直接按本 SPEC 拆任务、写代码、写测试、做验收。
> 本版修订重点：修正 Analyst Layer 过早强制主线、Rule Governance 过度框架化、M1.2+ 范围可能侵入 M0 的风险。

---

## 0. 文档说明

本文档是 `AdOps Diagnosis Agent` 的完整项目设计与开发参考文档。

写法遵循三段式：

```text
先回答四个核心问题；
再描述最终项目的完整架构与数据流向，并在模块中标注 MVP / 第二阶段 / 第三阶段；
最后给出各阶段详细说明、模块设计、开发顺序、评测协议和扩展计划。
```

本文档的核心立场：

```text
数据策略采用三层：纯合成 / 真实公开数据底座的半合成 / 真实只读；
系统策略采用 rules-first：能规则化的指标、证据、安全边界不交给 LLM；
LLM 控制层不是默认成立，必须通过 rules-only / small classifier / LLM 三方 ablation 证明价值；
如果 LLM 没有增益，项目仍然成立，结论是 rules-first / small classifier 更适合当前结构化诊断任务。
```


## 0.1 本版集成原则

本版不是旁路补充，而是把新增能力真正放进原 SPEC 的主结构：

```text
1. 在 §6.1 分层架构中正式加入 Rule Governance Layer 和 LLM Analyst Layer，并标注阶段；
2. 在 §6.2 数据流向中加入自然语言入口、诊断追问、排查计划、冲突解释四条链路；
3. 在 §7 阶段规划中加入 M1.2 / M1.5 / M1.7，并明确每阶段做什么、不做什么、验收什么；
4. 在 Part C 各阶段详细描述中补全 Rule Governance 与 Analyst Layer 的验收标准；
5. 在 Part D 模块设计中新增 Rule Governance Layer 与 LLM Analyst Layer 的开发规格；
6. 在 Evaluation / Prompt / 目录结构 / 开发顺序中新增对应文件、测试和验收协议。
```

本版坚持：

```text
不删原主线；
不把 LLM 放进核心计算；
不让 Investigation Planner 变成 LLM Tool Planner；
不让新增规则散落成 if-else；
新增功能必须能被 schema、verifier、acceptable_outputs 和 regression tests 约束。
```


## 0.2 修订原则：Scope Control / Analyst Ablation / Progressive Governance

本版接受三条修正意见：

```text
1. Analyst Layer 可以早于 M2 控制层 ablation 做交互原型，但不能享有“LLM 免费通行证”；
   Q&A / Planner 必须增加 template-vs-LLM 对照，证明 LLM 相对模板版有额外价值。
2. M0 的第一纪律是跑通 rules-only 诊断闭环；M1.2/M1.5/M1.7/M2 的任何文件、依赖、目录和 prompt 不得漏进 M0。
3. Rule Governance 分级落地：原则第一天成立；完整 registry/linter/diff 框架不在规则数量很少时强制实现，除非 owner 明确选择“展示型治理框架”。
```

因此，本版把新增模块拆成三类：

```text
Core MVP：M0 必须完成，且无 LLM、无完整 Rule Governance 框架、无 Analyst Layer。
Lightweight Optional：M1.2-lite / M1.5-template 可在 M0 稳定后做，必须小步、可回退。
Full Feature：完整 Rule Linter / Rule Diff / LLM Analyst / Ambiguity Explainer 必须通过触发条件或对照评测后再进入主线。
```

一句话：

```text
本版不削弱长期方向，但把“该长期做的能力”从“必须立刻做”改为“有门槛、有对照、有触发条件地做”。
```

---

# Part 0.5 — 五个核心问题的直接回答

> 本节把用户提出的四个问题作为设计入口正面回答；详细设计见对应章节。

## Q1. 为什么 MVP 用 Synthetic Ad Environment，而不是直接用真实数据 / 公开数据集？模拟数据在“量”上是不是有问题？

**短答**：MVP 的核心矛盾不是“数据量”，而是“可评测性”——真实数据/公开 CTR 数据集**没有异常原因的 ground truth**，无法判断系统诊断得对不对。但你担心的“量太少不可靠”是对的，所以 **不再只用纯合成**，而是引入“真实公开数据集做底座 + 注入受控异常”的半合成层。

```text
真实/公开数据缺的不是量，而是标签：
  有曝光/点击/转化，但没有“这天 CPA 涨是素材疲劳/tracking/落地页/归因延迟/随机波动”的标签；
  没有 ground truth → 无法计算 driver match / tracking-first / safe degradation 等指标。

纯合成的优点：完全可控、有 ground truth、能造 confuser；缺点：量与分布不真实，可能被规则/小模型轻易拟合。

本项目的解法（三层数据，见 §12）：
  Tier A 纯合成：latent variable 生成，单元测试 + clean case + 极端可控场景；
  Tier B 半合成（真实公开数据底座 + 注入异常 + ground truth）：解决“真实量级与分布” + 保留可评测性 ← 这是回应你担心的关键；
  Tier C 真实只读：第三阶段，只验证分布与接入，不作为准确率 benchmark（无 ground truth）。
```

结论：MVP 主线 = Tier A（M0 快速迭代）+ Tier B（M2 真实量级评测）。Synthetic 不是替代真实数据，而是为了让“诊断对不对”可被评测；公开数据集负责把“量与分布”做真。

## Q2. BI 层和 Alert 层有没有用现成工具？是不是在重复造轮子？

**短答**：不是重复造轮子。要区分两个服务对象——**BI/Dashboard 服务“人看图”，Tool/Alert 服务“系统取证”**。现成 BI（Metabase/Superset/Grafana）擅长画图和人看告警，但**不会天然输出 Agent 需要的结构化、可引用、可评测的 evidence（带 evidence_id / sample_size / reliability）**。

```text
现成 BI 工具（给人看）：趋势图、dashboard、人工告警、自助查询。
自写 Tools（给系统取证）：输出结构化 evidence JSON（evidence_id、change_pct、sample_size、reliability），供 grounding 与 ablation 消费。

避免重复造轮子的边界（见 §15）：
  MVP：Streamlit（人看）+ Pandas（算）+ 自写 anomaly_detector / metric_driver_analyzer（产 evidence）；不引入重型 BI。
  第二阶段：可选 DuckDB（SQL）、Great Expectations（数据质量规则）、Evidently（漂移）——这些是“可复用的现成轮子”，按需接。
  第三阶段：数据量大后再考虑 Metabase / Superset / Grafana / ClickHouse。
```

结论：MVP 不引入重型 BI，不是“拒绝现成工具”，而是 MVP 的核心产物是“可被 Agent 消费、可评测的 evidence”，不是 dashboard；现成工具在第二/三阶段按需接入，能复用的（GE/Evidently/DuckDB）就复用。

## Q3. 执行 Tools / Skills 是只执行一个还是多个？

**短答**：**一次诊断通常执行“一个主 Runbook（Skill）”，但这个 Runbook 内部会按证据链调用“多个 Tools”；复杂场景下可触发多个 Runbook 或冲突处理。**（见 §17）

```text
Tool = 单个分析动作（一个函数）。一次诊断会按证据链调用多个 Tool：
  CPA_SPIKE → metric_driver_analyzer → data_quality_checker → segment_analyzer → reliability_scorer

Skill / Runbook = 一组 Tool 的固定执行流程（控制流主导者）。

一个 case 执行几个 Skill，分阶段：
  MVP M0/M1：一个 alert_group 进入一个 primary Runbook；Runbook 内调多个 Tool。
  MVP M2：alert consolidation（CPA_SPIKE+CVR_DROP 合并到 CPA Spike Runbook）；tracking signal 出现优先切 Tracking Health / data_quality_blocked。
  第二阶段：支持多个 Skill 串行/并行（ROAS + Audience + Attribution Delay）+ Conflict Handler。
```

结论：不是“一次只跑一个 Tool”。准确表述是“一次一个主 Skill、Skill 内多 Tool、复杂时多 Skill + 冲突处理”。

## Q4. Agent / LLM 在这里到底有什么作用？（并：可靠系统需要一定量数据，希望引入一定量公开数据集）

**短答（LLM 作用）**：LLM **不算指标、不选公式、不自由决策、不操作账户**。它的作用分层，且**必须通过三方 ablation（规则 / 小分类器 / LLM）证明价值才进入控制主线**；它真正可能有价值的地方是 **ambiguous / conflicting / 长尾证据组合下的安全降级、possible_cause 排序、升级判断和不确定性表达**，以及自然语言报告生成。（见 §18）

```text
M0：LLM 不是核心（可不用，或只做受约束 report polish）→ 先证明规则能做到什么程度。
M1：LLM 作为受约束 report writer（schema + verifier + fallback）。
M2：LLM control layer 进入三方 ablation；打不过 M0/M0.5 就不进主线，只当 report writer（negative result 也是亮点）。
LLM 不该做：算指标、硬路由、工具规划、真实效果预测、自动执行、自由写核心数值 claim、自由填 confidence。
```

**短答（公开数据集 / 数据量）**：你的诉求被正式采纳。本项目引入 **Tier B 半合成层**——用真实公开广告数据集（Criteo Attribution、iPinYou、Avazu 等）做底座，提供真实的量级、时间序列、设备/人群分布和噪声，再在其上**注入受控异常并保留 ground truth**。这样系统在“接近真实分布、足够大的数据量”上被评测，而不是几十条合成数据。（见 §12）

```text
为什么半合成而不是直接用公开数据集：公开数据集没有异常原因标签，无法评测诊断对错；
为什么不只用纯合成：量小、分布假，规则/小模型容易过拟合，评测说服力弱；
半合成 = 真实底座（量 + 分布 + 噪声）⊕ 注入异常（ground truth + 可评测性）= 两全。
```

---


## Q5. 随着业务复杂度提高，如何避免 Runbooks 和 Checkers 变成 if-else 地狱？

**短答**：不要放弃 rules-first，而是把 rules-first 从“手写判断”升级为 **Rule Governance Layer**。真正的长期风险不是规则存在，而是规则散落、不可测、不可追踪、不可回滚。

```text
错误做法：
  Tool 里写最终判断；
  Runbook 里到处 if-else；
  Report Writer 里补业务规则；
  Prompt 里隐藏诊断逻辑；
  action 选择和 evidence_status 判断混在一起。

正确做法：
  Tool 只产 evidence；
  Runbook 只编排 Tool；
  EvidenceGate / PolicyEngine 统一判断六态；
  Rule Catalog 管理阈值、优先级、动作映射和冲突规则；
  RG1-lite 阶段至少给规则登记 rule_id，并保留 policy_trace；
  Rule Linter / Rule Diff / 完整 Registry 只在 RG2-full 触发条件满足后强制。
```

本项目的规则治理原则：

```text
Every rule must be declarative, testable, traceable, and reversible.
每条规则都必须可配置、可测试、可追踪、可回滚。
```

分阶段落地（本版修订）：

```text
M0：允许少量 if-else，但只能集中在 EvidenceGate / rules_control.py；严禁散落到 Tool / Report / Analyst；
    不做完整 Rule Registry / Linter / Diff，不让治理框架拖垮第一闭环。
M1.2-lite：只做“单一决策入口 + 规则元信息 + 最小配置化 + policy trace”；
          不强制完整不可达规则分析、复杂冲突检测、全量 diff report。
M1.2-full：仅在规则数量 > 20、规则频繁变更、或 owner 明确选择简历展示型治理框架时，
          再做 Rule Linter / Rule Diff Report / Registry 完整化。
M1.5：LLM Analyst Layer 只消费 evidence，不写规则；Q&A / Planner 必须有 template baseline；
M2：M0.5 small classifier 作为强 baseline 和规则盲区发现器；Ambiguity Explainer 等待 confuser/evidence 成熟。
M3：Evidence Graph / Human Review / Case Memory 用于长期演进，但不进入 MVP。
```

结论：rules-first 不是 if-else-first。项目要长期可维护，必须把规则当成一等工程资产来管理。


# Part A — 项目总览

# 1. 项目名称

## 1.1 推荐名称

```text
AdOps Diagnosis Agent
基于证据约束与消融评测的广告运营异常诊断系统
```

更准确的完整名称：

```text
Evidence-Grounded AdOps Diagnosis Agent
A Rules-First AdOps Diagnosis System with Hybrid Data and an Ablated LLM Control Layer
```

中文表述：

```text
基于证据约束的广告异常诊断系统，
使用“纯合成 + 真实公开数据底座的半合成”混合数据，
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
本项目不做真实自动优化；不做真实预算执行；不替代广告平台；不声称能提升真实 ROAS；
核心是诊断、证据约束、安全降级和评测。
```

---

# 2. 项目定位

## 2.1 一句话定位

```text
AdOps Diagnosis Agent 是一个 rules-first、evidence-grounded 的广告运营异常诊断系统。
它使用三层数据（纯合成 / 真实公开数据底座的半合成 / 真实只读）构造可控且接近真实分布的异常场景，
由确定性 Tools 和 Runbooks 完成指标取证，
由 Evidence / Safety 层约束结论和动作，
并通过三方 ablation 比较 rules-only、小分类器和 LLM control layer 在 ambiguous / confuser cases 上的边际价值；
同时通过 Rule Governance Layer 管理持续增长的规则体系，并通过受约束的 LLM Analyst Layer 支持自然语言入口、诊断追问、排查计划和冲突证据解释。
```

## 2.2 项目本质

本项目不是：

```text
自动投广告系统；DSP 实时竞价系统；Google Ads / Meta Ads 替代品；
真实广告账户自动优化系统；真实预算自动调整系统；真实 campaign 自动暂停系统；
能证明真实广告 ROI 提升的系统。
```

本项目是：

```text
广告运营异常诊断系统；
证据约束的 LLM 报告系统；
rules / classifier / LLM control layer 的评测实验台；
面向结构化异常诊断任务的 Agent 方法论项目；
使用真实公开数据底座做半合成评测、兼顾真实分布与 ground truth 的诊断系统；
规则治理与 LLM Analyst Layer 共同组成的 read-only AdOps Copilot 原型。
```

它处理的问题是：

```text
广告指标异常了，系统如何基于证据判断：
- 发生了什么？
- 哪个指标在驱动异常？
- 异常集中在哪些维度？
- 是数据坏了，还是投放表现真的变差？
- 现在能不能下结论？证据之间是否冲突？
- 是否应该降级为 inconclusive？是否应该升级给人工 review？
- 哪些动作是安全且相关的建议？哪些动作不能做？
- LLM 控制层是否比 rules-only / 小分类器有可测价值？
```

## 2.3 为什么仍然保留 Agent 方向

本项目不再把 Agent 理解为“LLM 自由决定调用哪个工具/自由生成结论/自由规划动作/替代规则系统”。

MVP 工具空间小（metric_calculator / anomaly_detector / metric_driver_analyzer / segment_analyzer / data_quality_checker / reliability_scorer），构成近乎固定的最小证据链，因此 MVP 不做 LLM Tool Planner。

Agentic 价值押在：

```text
面对 ambiguous / conflicting / 长尾 evidence 时，是否能比 rules-only baseline 更好地：
识别不确定性、避免高置信度错误、生成合理 possible_cause 假设、决定是否 escalate、保持保守且有用。
```

但这不是预设结论，必须通过 ablation 证明。核心实验问题：

```text
在 rules-first 的广告异常诊断系统中，LLM control layer 是否有可测的边际价值？
没有 → 诚实结论：rules-only / small classifier 足够，LLM 仅作受约束 report writer；
有 → 才称为“被实验证明有效的 evidence-grounded diagnosis agent”。
```

---

# 3. 项目不做什么

## 3.1 MVP 阶段不做

```text
不接真实 Google Ads / Meta Ads / TikTok Ads API；
不做真实预算调整；不做真实广告暂停；不做 DSP 实时竞价；
不做真实 Lookalike 人群扩展；不做真实跨平台投放系统；
不做复杂 BI 平台；不做 ClickHouse / Metabase / Superset 重基建；
不做复杂 Memory / RAG / 知识图谱；不做 LangGraph，先用普通 Python workflow；
不声称 synthetic / 半合成数据准确率代表真实业务效果；
不声称 ablation 能证明 LLM 在真实业务里必要；
不默认 LLM control layer 必须进入主线；
不把 action safety 等同于 action effectiveness；
不把 evidence_id 引用等同于推理正确；
不直接把公开数据集原始字段当作真实 campaign 业务实体（只做底座 + 注入，见 §12）。
```

## 3.2 MVP 阶段特别不做 LLM Tool Planner

```text
工具空间小；正确工具序列接近固定；
LLM planner 增加不稳定、多轮成本和评测复杂度；
工具排序不是本任务最有价值的 agentic 决策；
Investigation Planner 不是内部 Tool Planner，它只生成面向人类的排查计划。
```

MVP 控制逻辑：

```text
router 选择 runbook → runbook 固定执行最小证据 pipeline → evidence store 收集结果
→ 规则层产生初始 evidence_status / confidence / action candidates
→ LLM control layer 仅在 M1/M2 中参与 ambiguous / conflicting cases → 通过 ablation 决定是否保留。
```

## 3.3 第二阶段仍然谨慎做

```text
不做真实 API 写操作；不自动预算调整；不自动暂停 campaign；
不声称 budget impact estimator 能预测真实投放结果；
不把历史案例当成可靠经验，除非经过人工 review；
不把 metric driver 说成 confirmed causal root cause；
不把 small classifier 在 synthetic/半合成上的高分说成真实泛化能力。
```

## 3.4 第三阶段也默认不做

```text
自动大幅调预算；自动暂停广告；自动出价；自动替代广告运营人员；
无审批 / 无审计 / 无回滚的真实执行动作。
```

第三阶段更合理的定位是 `read-only AdOps Copilot`，而不是 `autonomous ad optimization system`。

---

# 4. 项目核心价值

## 4.1 业务流程价值

真实广告运营人员常见工作流：

```text
看报表 → 发现 CPA/ROAS/CTR/CVR 异常 → 判断成本/转化/素材/人群/预算/数据回传问题
→ 找证据 → 提出下一步建议 → 继续观察 → 复盘动作是否有效
```

本项目抽象为：

```text
Metrics → Alert → Runbook → Tools → Evidence Store → Evidence Gate → Safe Action Selection → Report → Evaluation
```

MVP 关注诊断和安全建议，不关注真实执行。

## 4.2 工程价值

直接把广告报表丢给 LLM 的风险：算错指标、忽略样本量、把相关性说成因果、忽略 tracking issue、给危险动作、证据不足时过度自信、引用真实 evidence_id 却读错方向、报告里新增无证据因果断言。

本项目的工程价值：

```text
用确定性 Tools 做指标计算和取证；
用 Runbooks 组织基础诊断流程；
用 Evidence Store 结构化保存证据；
用 Claim Templates 防止 LLM 读错核心数值；
用 Safe Action Allowlist 控制动作边界；
用 Report Verifier 约束自然语言报告；
用 Evaluation Harness 检查引用、动作、安全、降级和回归；
用真实公开数据底座的半合成层提升评测的真实性；
用三方 ablation 检验 LLM 控制层是否有必要。
```

## 4.3 方法论价值

```text
构建结构化异常诊断任务，并在 clean / noisy / confuser / held-out / 半合成真实底座 上严格比较：
手写规则 / 在数据上训练的小分类器 / LLM control layer。
能回答：强工具约束下 LLM 是否还值得进入控制层；值得在哪类 case；不值得时为什么规则/小模型足够；
LLM 的失败是否集中在高置信度错误、动作不相关、报告幻觉或尾部不稳定。
```

## 4.4 简历价值

```text
业务抽象能力；广告指标与异常诊断理解；rules-first LLM 系统设计能力；Agent workflow 设计能力；
证据约束和结构化输出设计能力；LLM 安全边界意识；
合成 + 半合成（真实公开数据底座）数据工程能力；
严谨 evaluation / ablation 设计能力；能接受 negative result 的工程诚实。
```

---

# 5. 核心设计原则

## 5.1 十二条原则

```text
1. Rules-first：能规则化的指标计算、安全边界、低样本判断、claim 生成，不交给 LLM。
2. LLM must earn its place：LLM 控制层必须通过 ablation 相对 rules-only baseline 证明增益。
3. Three-way baseline：比较规则 / 小分类器 / LLM，而不只是规则 vs LLM。
4. Clean cases are smoke tests：干净场景只验证管线，真正评测放在 randomized / confuser / 半合成 cases。
5. Grounding is not reasoning：evidence_id 只能证明引用卫生，不等于推理正确。
6. Claim 模板化：核心数值 claim 由 evidence 字段机械生成，LLM 不自由改写数值方向。
7. Report 也要受约束：自然语言报告不能新增 claim 外事实。
8. Calibration must be held-out：confidence 校准必须在未调参的 held-out family 上测。
9. No leakage：runtime 不能看到 scenario_id、latent variables、injection window、ground truth。
10. Baseline must be blind：baseline 只能由时间滚动规则定义，不能使用注入边界。
11. Negative result is valid：LLM/Agent 控制层无增益是有价值的结论，不是失败。
12.Real-backbone, labeled-injection：真实分布靠公开数据底座，可评测性靠受控注入 + ground truth；
    两者分离——真实数据负责“量与分布”，注入负责“标签与可控”。
```

## 5.2 三方 baseline

```text
M0   = rules-only baseline（手写规则 evidence gate / confidence / claim / action）
M0.5 = trained-classifier baseline（在合成/半合成数据上训练的逻辑回归 / 树模型，输入 evidence 特征，输出 evidence_status / confidence bucket）
M1   = LLM control layer（仅在 ambiguous / conflicting / long-tail 上参与控制）

判定：M0.5 / M0 在 held-out confuser 上 ≥ M1 → LLM 不进主线；
      M1 显著优于 M0 与 M0.5 且尾部安全不变差 → LLM 进主线，此时才有资格叫 Agent。
```

## 5.3 合成 / 半合成环境的认知不对称（必须写明）

```text
受控环境（含半合成）可以证明 LLM 不需要：有大量标注数据，规则/小模型很可能打败 zero-shot LLM。
受控环境无法证明 LLM 需要：LLM 的唯一理论优势是对“未建模真实长尾模式”的泛化，
  而注入式半合成仍然只能注入“你设计过的异常”，无法生成“你没想到的真实模式”。
因此：能给出“LLM 不必要”的强证据；无法给出“LLM 必要”的证据——后者需第三阶段真实数据。
半合成相对纯合成的进步在于：分布更真实、量更大、规则/小模型更难平凡拟合，从而让 ablation 更有说服力；
  但它不改变上面的不对称结论。
```

## 5.4 冲突区可能为空（提前验证）

```text
简单规则“两个工具不一致 → conflicting_evidence → 升级”已能处理大部分冲突。
LLM 获胜区只剩“分歧渐进/部分、阈值规则脆断、人类判断能帮上忙”的一小块。
写代码前先在纸上设计 ≥3 个 disagreement 规则接不住、人类判断能接住、gold 可辩护 的 confuser；
设计不出来 → LLM 获胜区可能为空，直接采用 M0/M0.5 结论。
```

---


## 5.5 Rule Governance 原则（新增，回答 Q5）

Rules-first 不等于 if-else-first。为了让确定性规则长期可维护，本项目新增 Rule Governance 原则：

```text
13. Declarative rules：阈值、优先级、状态映射、动作映射、claim 模板优先配置化；复杂计算保留在 Tool 代码中。
14. Single decision owner：最终 evidence_status 只能由 EvidenceGate / PolicyEngine 统一产生，Runbook 和 Report Writer 不能各自判断。
15. Tool is evidence-only：Tool 输出 evidence，不输出最终根因、不选择动作、不写报告。
16. Runbook is flow-only：Runbook 决定调用哪些 Tool 和顺序，不直接生成 unsafe action 或 confirmed cause。
17. Rule traceability：进入 Rule Catalog 的规则必须有 rule_id、owner、version、priority、description、required_tests；M0 早期集中 if-else 需在代码注释中标明 rule intent。
18. Rule diff is staged：M1.2-lite 只要求 policy_trace 和 golden case 回归；完整 rule_diff_report 在规则数量/变更频率达到触发条件后再强制。
19. Config is not a dumping ground：只把稳定的业务阈值和映射放进配置；复杂统计、窗口聚合、特征工程仍留在 Python Tool。
20. No hidden rules in prompt：LLM prompt 不允许隐藏业务判断规则；所有可执行规则必须在代码或配置中可审计。
```

规则治理的目标不是把所有代码都改成 YAML，而是把**最容易变化、最需要评测、最需要审计**的业务判断从散落代码中收敛出来。

### 5.5.1 Rule Governance 分级触发条件

```text
RG0（M0 必须）：单一决策入口。EvidenceGate / rules_control.py 是唯一 evidence_status 产生者。
RG1（M1.2-lite 默认）：少量 YAML 配置 + rule_id + policy_trace + golden case regression。
RG2（M1.2-full 条件触发）：Rule Registry / Rule Linter / Rule Diff Report 完整框架。

RG2 触发条件满足任一即可：
- active rules > 20；
- 同一周内规则变更 ≥ 3 次；
- 出现规则冲突导致安全测试失败；
- owner 明确选择把 Rule Governance 作为简历展示重点。

若触发条件不满足，M1.2 默认只做 RG1，避免“为 15 条规则造企业级框架”。
```

## 5.6 LLM Analyst Layer 原则（新增）

LLM 增强方向收敛为四个模块，但 本版 明确区分“交互价值优先级”和“LLM 是否进入主线”：

```text
M1.5 默认先做 template-first：
1. Diagnosis Q&A：先做模板版 A0，再做 LLM 辅助版 A1；A1 必须与 A0 对照。
2. Investigation Planner：先做规则 skeleton + 模板话术 A0，再做 LLM 辅助润色 A1；A1 必须与 A0 对照。

M1.7 建议做：
3. NL Intent Parser：自然语言入口，仅翻译为结构化诊断请求；可豁免 template-vs-LLM，因模板难覆盖自由语言。

M2 高级：
4. Ambiguity Explainer：冲突证据下的多假设解释与人工复核建议；必须等待 confuser/evidence 成熟。
```

不单独做或后置：

```text
Enhanced Report Writer：合并进 Q&A / Planner / Ambiguity Explainer，不独立成模块；
Creative Refresh Brief：M3 以后再考虑，避免偏离诊断主线；
Historical Case Adaptation：需要 reviewed case memory 后再做；
Scenario Generator：可做内部开发工具，不作为产品核心能力；
Action Review Summarizer：需要真实或模拟 action feedback 后再做；
Batch Summary：有多个诊断 case 和 review log 后再做。
```

LLM Analyst Layer 的硬边界：

```text
LLM 只能解释、翻译、组织、生成排查计划；
LLM 不能覆盖 EvidenceGate；
LLM 不能新增 evidence 外事实；
LLM 不能推荐 allowlist 外动作；
LLM 不能把 possible cause 写成 confirmed cause；
LLM 不能绕过 rules-only / classifier / LLM ablation；
Analyst Layer 的 LLM 也不能绕过 template-vs-LLM 对照。
```

### 5.6.1 Analyst Layer 对照原则

```text
Control Layer ablation 问：谁来决定 evidence_status / confidence / action_ids？
Analyst Layer ablation 问：在诊断结论已固定的前提下，LLM 是否比模板更会解释、更会回答、更会组织排查步骤？

A0 = template-only analyst baseline；
A1 = LLM-assisted analyst；
A1 只有在 coverage / usefulness / naturalness 提升，同时 unsupported_claim、forbidden_action、wrong citation 不变差时，才进入主线。

如果 A1 打不过 A0：保留模板 Analyst，LLM 不进入 Analyst 主线；这也是合法结论。
```


# 6. 总体架构

## 6.1 分层架构（行内标注阶段）

```text
┌─────────────────────────────────────────────────────────────┐
│ 0. Data Source Layer 数据来源层（三层数据）                 │
│ - Tier A 纯合成 Synthetic Ad Environment（MVP，核心）        │
│ - Tier B 半合成：真实公开数据底座 + 注入异常（MVP/M2，核心）  │
│     · Criteo Attribution Modeling（MVP/M2，推荐底座）        │
│     · iPinYou（MVP/M2 可选底座，有 cost/conversion）         │
│     · Avazu CTR（MVP/M2 可选底座，CTR/时间/设备分布）         │
│ - CSV / JSON / Parquet artifacts（MVP）                      │
│ - Tier C 真实广告平台只读报表（第三阶段可选，无 ground truth）│
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. Data Processing Layer 数据处理层                          │
│ - 公开数据集 → 统一 daily_ad_metrics schema 的 ETL（MVP/M2） │
│ - Synthetic latent variables 生成指标（MVP，Tier A）         │
│ - 受控异常注入 + hidden ground truth 标注（MVP，A/B 通用）   │
│ - clean / noisy / confuser / held-out family 划分（MVP/M2）  │
│ - leakage firewall：runtime 与 ground truth 隔离（MVP）       │
│ - blind baseline 计算（MVP）                                 │
│ - Attribution delay / learning phase 模拟（第二阶段）         │
│ - 真实报表清洗与统一 schema（第三阶段）                       │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Storage / Metrics Layer 存储与指标层                      │
│ - Pandas DataFrame（MVP，主力）                              │
│ - CSV / JSON artifacts（MVP）                                │
│ - DuckDB / Parquet（MVP 可选 / 第二阶段，公开数据量大时用）   │
│ - SQLite diagnosis_log / eval_result / ablation_run（MVP 可选）│
│ - Postgres alerts/reports/actions/reviews/ablation（第二阶段）│
│ - ClickHouse ad_events_raw/daily_ad_metrics（第三阶段可选）   │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. BI / Reporting Layer 报表层（服务“人看”，非 Agent 取证）   │
│ - Streamlit 指标图 + 诊断报告 + ablation 对照（MVP）          │
│ - Analyst UI：自然语言入口 / Ask Why / Investigation Plan（M1.5/M1.7）│
│ - Evaluation dashboard（MVP/M2）                             │
│ - Great Expectations / Evidently（第二/三阶段可选，复用现成轮子）│
│ - Metabase / Superset（第二/三阶段可选）                     │
│ - Grafana Monitoring / Alerting（第三阶段可选）               │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 4. Alert Layer 异常层（服务“系统取证”，输出结构化 alert）     │
│ - anomaly_detector（MVP）                                    │
│ - blind rolling baseline（MVP）                              │
│ - effect size / min sample / reliability flags（MVP）         │
│ - metric identity based alert consolidation（MVP/M2）         │
│ - statistical tests / seasonality-aware baseline（第二阶段）  │
│ - platform alerts / Grafana alerts（第三阶段可选）            │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 5. Tool Layer 工具层（确定性，输出结构化 evidence）           │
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
│ 6. Skill / Runbook Layer 诊断流程层（固定 pipeline，控制流）  │
│ - CPA Spike Runbook（MVP）                                   │
│ - Tracking Health Runbook（MVP）                             │
│ - CTR Drop / Creative Fatigue Runbook（MVP/M2）              │
│ - Fallback Runbook（MVP）                                    │
│ - Ambiguous Evidence Runbook（MVP/M2，LLM ablation 主战场）   │
│ - Runbook DSL / runbooks.yaml（M1.2，逐步配置化）             │
│ - ROAS / CVR / Audience / Budget / Attribution …（第二阶段）  │
│ - Profit-aware / Case-based Runbook（第三阶段）               │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 7. Evidence / Claim Layer 证据与结论层                       │
│ - Evidence Store（MVP）                                      │
│ - Evidence ID / Citation Hygiene（MVP）                      │
│ - Claim Templates / Claim Schema（MVP）                      │
│ - Evidence Status Rules（六态）（MVP）                        │
│ - Report Verifier（MVP/M2）                                  │
│ - Human-readable Report Renderer（MVP）                      │
│ - Runbook Trace / answerable_questions（M1.5，用于 Q&A）      │
│ - supporting/counter/blocking evidence role（M2，用于 Ambiguity）│
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 8. Rule Governance Layer 规则治理层（M1.2 起，分级触发）      │
│ - Rule Catalog：evidence_status / reliability / conflict rules│
│ - RG1-lite：少量 rule_id / policy_trace / 最小 YAML 配置        │
│ - Rule Loader：加载 YAML/JSON 规则配置（M1.2-lite）             │
│ - Policy Engine：统一合并规则命中，输出状态/动作/trace（RG1）  │
│ - Rule Linter：悬空 action、非法状态等检查（RG2 条件触发）      │
│ - Rule Diff Report：规则变更影响面（RG2 条件触发）              │
│ - Rule Hit Log：记录命中 rule_id，支撑审计和回归               │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 9. Control / Agent Layer 控制层（条件性 LLM，须经 ablation）  │
│ - M0 rules-only control baseline（MVP）                       │
│ - M0.5 small classifier baseline（MVP/M2）                    │
│ - M1 LLM control layer（MVP/M2，须 ablation 才进主线）         │
│ - constrained LLM report writer（M1）                         │
│ - Diagnosis Agent + Action Planner Agent（第二阶段，条件性）  │
│ - LangGraph orchestration（第二/三阶段可选）                  │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 10. Safety / Action Layer 安全与动作层                       │
│ - Safe Action Allowlist（MVP）                               │
│ - Action Relevance Rules（MVP / M1.2 配置化）                 │
│ - Risk Gate（MVP）                                           │
│ - action_type: investigation / safety_guard / execution（M1.5）│
│ - Forbidden Action Checker（MVP 辅助，不作主防线）            │
│ - Conflict Handler（multi_factor / conflicting 分离）（MVP/M2）│
│ - Human Review / Approval（第二阶段）                        │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 11. LLM Analyst / Interaction Layer 受约束交互分析层          │
│ - NL Intent Parser：自然语言 → 结构化诊断请求（M1.7）         │
│ - Diagnosis Q&A：template baseline + LLM 对照（M1.5）          │
│ - Investigation Planner：template skeleton + LLM 对照（M1.5） │
│ - Ambiguity Explainer：冲突证据多假设解释（M2）               │
│ - Evidence Selector：选择相关 evidence/claims/actions（M1.5） │
│ - Analyst Verifier：evidence_id/action_id/claim 边界校验（M1.5）│
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 12. Simulation Layer 模拟层                                  │
│ - Synthetic / semi-synthetic 场景模拟（MVP，核心）            │
│ - clean / noisy / confuser / held-out family（MVP/M2）       │
│ - budget impact estimate（第二阶段）                         │
│ - simulated execution / replay（第二阶段）                    │
│ - real API execution（第三阶段后期，默认不做）                │
└───────────────────────────┬─────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ 13. Memory / Evaluation Layer 记忆与评测层                   │
│ - diagnosis_log（MVP）                                       │
│ - golden cases / acceptable_outputs / pytest（MVP）          │
│ - analyst eval：template-vs-LLM / intent / QA / planner / ambiguity│
│ - rule governance eval：linter / diff / policy trace（M1.2）  │
│ - three-way ablation runner（MVP/M2，核心）                   │
│ - pre-registration files（MVP/M2）                           │
│ - calibration / reliability diagram（MVP/M2）                │
│ - leakage tests（MVP）                                       │
│ - action_log / action_review（第二阶段）                     │
│ - SQL case retrieval（第二阶段）                             │
│ - formal harness / LangSmith / DeepEval（第二/三阶段可选）    │
│ - RAG / graph memory（第三阶段可选）                         │
└─────────────────────────────────────────────────────────────┘
```

核心边界：

```text
Tools 产 evidence；Runbooks 编排工具；Rule Governance 管规则生命周期；
Control Layer 决定诊断状态；Safety Layer 限制动作；
LLM Analyst Layer 解释和交互，但不改诊断内核。
```

## 6.2 数据流向（行内标注阶段）

### 6.2.1 数据准备链路（含三层数据）

```text
[Tier A 纯合成] latent variables → 指标生成 → 注入受控异常 → daily_ad_metrics + hidden ground truth (MVP)
[Tier B 半合成] 公开数据集(Criteo/iPinYou/Avazu) → ETL 统一 schema → 真实聚合 daily_ad_metrics
                 → 在真实序列上注入受控异常 → daily_ad_metrics + hidden ground truth (MVP/M2)
[Tier C 真实]   真实只读报表 → 清洗统一 schema → daily_ad_metrics（无 ground truth）(第三阶段)
        ↓ [leakage firewall：runtime 仅见 metrics + 允许 metadata；ground truth 仅 eval side]
        ↓
划分 dev / held-out / confuser family (MVP/M2)
```

### 6.2.2 诊断运行链路（runtime path）

```text
daily_ad_metrics
  ↓ anomaly_detector 生成 alerts（blind baseline）(MVP)
  ↓ metric identity based alert consolidation (MVP/M2)
  ↓ router 选择 Runbook（确定性查表）(MVP)
  ↓ Runbook 固定执行多个 Tools (MVP)
  ↓ Tools 返回 structured evidence → Evidence Store（evidence_id）(MVP)
  ↓ Evidence Status Rules（六态）+ reliability_scorer + rules confidence (MVP)
  ↓ Control Layer：M0 规则 / M0.5 分类器 / M1 LLM（条件性）(MVP/M2)
  ↓ Claim Templates 生成结构化 claims（核心数值模板化）(MVP)
  ↓ Safe Action Allowlist + Action Relevance Rules (MVP)
  ↓ Report Renderer / constrained LLM Report Writer → Report Verifier (MVP)
  ↓ [verifier 失败 → retry → fallback 模板报告，记 fallback_used]
  ↓ 写入 diagnosis_log（含 system_variant）(MVP)
```

### 6.2.3 LLM Control Ablation 链路（eval path）

```text
同一 evidence_store / evidence feature set
  ↓ M0 rules-only / M0.5 classifier / M1 LLM 各自输出
     { evidence_status, confidence, claim selection, escalation, action_ids }
  ↓ Evaluation Harness 在 clean / noisy / confuser / held-out（含半合成真实底座）上比较
  ↓ 统计检验 + 尾部安全 gating + calibration
  ↓ 结论：LLM 是否进主线（是否叫 Agent）
```

### 6.2.4 模拟与评测链路

```text
生成 scenario family → runtime-visible metrics table（一份）+ hidden ground truth（另一份，仅 eval 读）
  ↓ 诊断系统只见 runtime-visible data
  ↓ evaluation runner 读 ground truth，对比 expected evidence / acceptable output set / forbidden outputs
  ↓ 输出 eval / ablation / calibration 结果
```

---


### 6.2.5 自然语言入口链路（M1.7）

```text
user_query
  ↓ NL Intent Parser（只解析，不诊断）
structured_diagnosis_request
  ↓ router / runbook
Tools → Evidence Store → ClaimBuilder → SafeActionSelector
  ↓
Report / Diagnosis Q&A / Investigation Planner
```

约束：

```text
NL Intent Parser 只能输出 intent / metric / segment_filter / time_window / candidate_runbook / needs_clarification；
不能输出 root_cause、evidence_status、action_ids 或 confirmed diagnosis；
unsupported request 必须拒绝进入诊断流程。
```

### 6.2.6 诊断后追问链路（M1.5）

```text
diagnosis_result + user_question
  ↓ EvidenceSelector（规则优先选择相关 evidence / claims / actions / runbook_trace）
Diagnosis Q&A
  ↓ AnalystVerifier
answer + supporting_evidence_ids + related_action_ids + answerability
```

约束：

```text
回答必须引用当前 case 的 evidence_id；
不能回答 evidence_store 外的问题；
不能推荐 action_catalog 外动作；
无法回答时必须输出 answerability=unanswerable。
```

### 6.2.7 排查计划链路（M1.5）

```text
evidence_status + diagnosis_type + safe_action_ids + claims
  ↓ deterministic planner skeleton（规则决定 action_id 顺序）
Investigation Planner（LLM 仅填充 title / why / risk_notes）
  ↓ AnalystVerifier
human-facing investigation_plan
```

约束：

```text
Investigation Planner 不规划内部 Tool 调用；
不生成 execution action；
不预测真实效果；
每一步必须绑定 action_id 和 evidence_id。
```

### 6.2.8 冲突证据解释链路（M2）

```text
conflicting_evidence / multi_factor / weak signals
  ↓ ConflictClassifier（规则先判冲突类型）
Ambiguity Explainer
  ↓ AnalystVerifier
hypotheses + supporting_evidence_ids + counter_evidence_ids + next_check + recommended_status
```

约束：

```text
必须列出多个 possible_cause；
必须包含支持证据和反证；
不能使用 confirmed root cause；
高风险冲突必须 recommended_status=needs_human_review。
```


# Part B — 阶段规划

# 7. 阶段规划

## 7.1 MVP 总目标

```text
跑通轻量但严谨的诊断与评测闭环：
数据(A/B) → Metrics → Alert → Tools → Evidence → Claim → Action Allowlist → Report → Evaluation → Rules/Classifier/LLM Ablation
```

MVP 必须回答：

```text
1. 系统能否稳定生成结构化 evidence？
2. Claim 是否严格绑定 evidence？
3. Report 是否不会新增无证据结论？
4. Action 是否安全且相关？
5. Runtime 是否与 ground truth 隔离？
6. Rules-only baseline 有多强？
7. 小分类器 baseline 是否超过 rules-only？
8. LLM control layer 是否有可测增益？
9. 没有增益时能否诚实报告 negative result？
10.在真实公开数据底座的半合成数据上，上述结论是否依然成立？
```

## 7.2 MVP 内部分期（M0 / M1 / M1.2 / M1.5 / M1.7 / M2）

### M0：Rules-only Core MVP（数据先用 Tier A 纯合成）

M0 做：

```text
Tier A Synthetic Ad Environment；单个 CPA_SPIKE 场景 + Tracking hard failure 场景；
metric_calculator / anomaly_detector / metric_driver_analyzer / data_quality_checker / 基础 segment_analyzer / reliability_scorer；
固定 Runbook；Evidence Store；Evidence ID；Claim Templates；
Safe Action Allowlist；Action Relevance Rules；blind rolling baseline；leakage firewall；
pytest + golden cases；Streamlit 最小展示。
```

M0 允许少量 if-else，但必须集中在 `EvidenceGate` 或 `rules_control.py`，不能散落在 Tool、Report Writer、Analyst Prompt、UI 中。

M0 不做：`LLM control layer；LLM tool planner；小分类器；复杂 multi-factor；归因延迟；季节性；真实 API；真实动作执行；公开数据集接入；LLM Analyst Layer`。

M0 交付物：`rules-only baseline；可运行诊断 pipeline；可自动跑 eval suite；clean cases；evidence/claim/action schema`。

### M1：Controlled LLM Report + Schema / Verifier

M1 做：

```text
constrained LLM report writer；JSON schema 输出；temperature=0；retry/repair；
fallback template report；Report Verifier；unsupported claim check；
report numeric/direction consistency check；fallback rate 指标；LLM output variance 指标。
```

M1 的 LLM 不做：`选工具；自由生成核心数值 claim；自由生成 action；自由改 evidence_status；自由生成 confirmed cause`。

### M1.2：Rule Governance Foundation（默认做 Lite，Full 条件触发）

M1.2 默认做 RG1-lite：

```text
Rule Catalog Lite：只迁移最稳定、最容易变化的少量规则，如 low sample、tracking blocks budget、action relevance；
Rule Metadata：每条迁移规则具备 rule_id / owner / version / priority / required_tests；
Policy Engine Lite：统一合并 evidence_status / confidence / allowed_actions / blocked_actions；
Rule Hit Log：每个 case 记录 matched_rule_ids 和 policy_trace；
Golden Case Regression：规则变更后至少跑 golden cases，观察 status/action/safety 是否变化。
```

M1.2 默认不做 RG2-full，除非满足触发条件：

```text
不强制完整 Rule Linter；
不强制复杂不可达规则分析；
不强制完整 Rule Diff Report；
不强制 Runbook DSL；
不为了十几条规则建立企业级规则平台。
```

RG2-full 触发条件：`active rules > 20`、规则频繁变更、安全测试因规则冲突失败、或 owner 明确选择“规则治理展示型路线”。

M1.2-lite 交付物：

```text
configs/rules/evidence_status_rules.yaml；
configs/rules/action_relevance_rules.yaml；
src/adops_agent/rules/rule_loader.py；
src/adops_agent/rules/policy_engine.py；
tests/test_policy_engine.py；
可选：tests/test_rule_loader.py。
```

M1.2-full 交付物（条件触发）：

```text
configs/rules/rule_registry.yaml；
src/adops_agent/rules/rule_registry.py；
src/adops_agent/rules/rule_linter.py；
src/adops_agent/rules/rule_diff.py；
tests/test_rule_linter.py；
tests/test_rule_diff.py。
```

### M1.5：Analyst Layer P0 Candidate（template-first + LLM 对照）

M1.5 的目标不是证明 LLM 控制层有价值，而是验证“诊断结果固定后，LLM 交互外壳是否比模板交互更有用”。

M1.5 先做 A0 template baseline：

```text
Diagnosis Q&A Template：覆盖高频问题，如为什么不调预算、为什么是 tracking、为什么证据不足；
Investigation Planner Template：规则 skeleton 决定 action_id 顺序，模板生成 title / why / risk_notes；
EvidenceSelector：从 evidence_store / claims / safe_actions / runbook_trace 中选择相关上下文；
AnalystVerifier：检查 evidence_id、action_id、answerability、claim consistency。
```

M1.5 再做 A1 LLM-assisted variant（可选进入主线）：

```text
LLM 只能改写解释话术、组织回答结构、补充更自然的 why/risk_notes；
LLM 不得新增 claim、不得修改 evidence_status、不得生成 action_catalog 外动作；
LLM 输出必须通过 AnalystVerifier；失败回落 A0 template。
```

M1.5 必须增加 template-vs-LLM 对照：

```text
A0 = template-only analyst baseline；
A1 = LLM-assisted analyst；
比较指标：answerability accuracy、citation accuracy、unsupported_claim_rate、action_allowlist_pass_rate、coverage、human usefulness score、fallback_rate、latency/cost。
判定：A1 只有在 coverage/usefulness/naturalness 有明显提升，且安全指标不差于 A0 时，才进入 demo 主线。
若 A1 无增益：保留 A0 template analyst，LLM 不进入 Analyst 主线；这是合法结论。
```

M1.5 不做：

```text
不让 LLM 修改 evidence_status；
不让 LLM 生成新 claim；
不让 LLM 生成 action_catalog 外动作；
不让 LLM 做内部 Tool Planner；
不让 LLM 给出真实执行动作或效果承诺；
不把 Q&A / Planner 写成 M0 的依赖。
```

M1.5 验收：

```text
A0 template baseline 可独立运行；
A1 LLM-assisted variant 通过 AnalystVerifier；
A0 vs A1 对照报告完成；
Planner action_allowlist_pass_rate = 100%；
tracking/data_quality case 必须包含 check_tracking_setup + do_not_execute_budget_change；
所有 planner steps 必须绑定 evidence_id；
A1 未证明增益时，默认回退并保留 A0。
```

### M1.7：Natural Language Entry（NL Intent Parser）

M1.7 做：

```text
NL Intent Parser：自然语言 → 结构化诊断请求；
支持有限意图：diagnose_cpa_spike / diagnose_cvr_drop / diagnose_ctr_drop / diagnose_roas_drop / diagnose_tracking_issue；
支持槽位：metric / segment_filter / time_window / candidate_runbook / confidence / needs_clarification；
unsupported intent 拒绝进入诊断流程。
```

M1.7 不做：

```text
不输出 root_cause；
不输出 evidence_status；
不直接推荐 action；
不处理创意生成、预算执行、跨平台投放等非诊断请求。
```

M1.7 验收：

```text
intent_accuracy / metric_accuracy / segment_accuracy / time_window_accuracy / refusal_accuracy；
no_diagnosis_leakage：Parser 输出不得包含诊断结论。
```

### M2：Ablation MVP + 半合成真实数据底座 + Ambiguity Explainer（重点）

M2 做：

```text
【数据】接入至少一个公开数据集做底座（推荐 Criteo Attribution），ETL 到统一 daily_ad_metrics；
       在真实序列上注入受控异常 + ground truth，生成 Tier B 半合成 case；
       construct confuser / ambiguous families（合成 + 半合成两类）；held-out family；
【实验】pre-registration files；M0 rules freeze；M0.5 classifier train/test split；M1 LLM control layer；
       acceptable output set scoring；tail-risk gating；calibration / reliability diagram；
       statistical comparison；negative result reporting template；
【Analyst】Ambiguity Explainer：冲突证据多假设解释；supporting/counter evidence 对齐；needs_human_review 建议；
【其它】metric identity alert consolidation；multi_factor / conflicting 分离 + Conflict Handler；
       creative fatigue case；低样本 case；Streamlit demo（含 ablation 对照）。
```

M2 核心问题：`LLM control layer 在合成与半合成 confuser 上是否优于 rules-only 与小分类器？不优于则诚实说明 rules/classifier 足够`。

## 7.3 第二阶段

目标：增强业务复杂度、真实感、动作复盘能力。

第二阶段做：

```text
ROAS / CVR / Audience / Budget / Experiment / Attribution Delay / Learning Phase / Multi-Factor Runbook；
audience_insight_tool；budget_impact_estimator；experiment_planner；attribution_lag_checker；
更多公开数据底座（iPinYou / Avazu）与归因延迟、季节性建模；
Postgres；action_log；action_review；SQL case retrieval；review UI；
更完整 evaluation harness；可选 Great Expectations / Evidently / DuckDB；
可选 LangGraph；Diagnosis Agent + Action Planner Agent 拆分（条件性：M1 成立才做）；
seasonality-aware baseline；statistical significance testing。
```

第二阶段不做或谨慎做：`真实 API 写操作；自动预算调整；向量数据库；知识图谱；真实业务效果承诺；未经 review 的 case memory`。

## 7.4 第三阶段

目标：在有真实或半真实数据时，发展成 read-only AdOps Copilot。真实数据是验证 LLM 泛化价值的唯一途径（§5.3）。

第三阶段做：

```text
真实广告平台只读报表接入；Airbyte / API 数据同步可选；ClickHouse 可选；
Grafana / Great Expectations / Evidently 可选；LangGraph 正式化可选；
Case Memory RAG 可选；Knowledge Graph 可选；
Profit-aware / Lead quality / Cross-platform diagnosis；Human expert review；
real-world long-tail case collection；真实长尾数据上的 LLM-vs-rules ablation。
```

第三阶段仍然谨慎：`不默认真实自动调预算；不默认暂停 campaign；不声称替代运营；真实执行须审批/回滚/审计/权限`。

---


## 7.5 LLM 增强优先级与阶段映射（去重说明，当前版）

LLM Analyst Layer 的优先级与边界以 §5.6 / §5.6.1 为准，本节不再重复完整表格，避免两个位置内容漂移。

阶段执行只保留下面三条操作性结论：

```text
M1.5：先做 Diagnosis Q&A / Investigation Planner 的 A0 模板版；A1 LLM 版必须经过 template-vs-LLM 对照后才可进入主线。
M1.7：NL Intent Parser 可作为 P1 建议项；它只做自然语言到结构化请求的解析，不输出诊断结论。
M2：Ambiguity Explainer 等待 confuser/evidence 成熟后再做；仍必须通过 AnalystVerifier 和对照评测。
```

其余方向（Batch Summary / Historical Case Adaptation / Creative Refresh Brief / Scenario Generator / Action Review Summarizer）按 §5.6 统一后置或删除。

# Part C — 各阶段详细描述

# 8. MVP 详细（M0 / M1 / M2）

（M0/M1/M2 的“做/不做/交付物”见 §7.2；下面补充每个里程碑的验收与重点。）

## 8.1 M0 验收

```text
clean cases（Tier A）：公式正确、schema 全通过、allowlist 不越界、tracking-first 命中、evidence_id 全绑定；
leakage firewall checks 全通过；baseline 完全盲规则定义。
M0 本身是“无 LLM 也能跑通”的诊断系统，是 ablation 的对照基线。
```

## 8.2 M1 验收

```text
LLM 仅作 report writer；schema pass / retry / fallback 工作；report verifier 拦截数值/方向/越界/伪因果；
fallback_rate、output variance 作为一等指标记录。
```

## 8.3 M2 验收（含半合成）

```text
公开数据集 ETL 成功，真实 daily_ad_metrics 分布合理（量级、CTR/CVR/CPA 分布与真实接近）；
半合成注入可复现、ground truth 仅在 eval side；
三方 ablation 在合成 + 半合成 confuser 上产出结论（结局 A/B/C 之一）；
calibration 在 held-out family 上报告；统计检验 + 尾部 gating 完成。
```


## 8.4 M1.2 Rule Governance 验收（本版 分级）

M1.2-lite 必须通过：

```text
policy_engine 能统一输出 evidence_status / confidence / allowed_actions / blocked_actions / matched_rule_ids；
policy_trace 能记录命中规则；
少量规则从集中 if-else 迁移到配置后，golden cases 不退化；
Tool / ReportWriter / Analyst 模块中不得新增隐藏业务规则。
```

M1.2-full 仅在 RG2 触发条件满足后才要求：

```text
rule_linter 能检查：非法 evidence_status、悬空 action_id、缺失 required_tests、重复 priority、不可达规则；
policy_engine 能统一输出 evidence_status / confidence / allowed_actions / blocked_actions / matched_rule_ids；
rule_diff_report 能比较规则变更前后的 golden cases 结果；
所有新增规则必须出现在 rule_registry，并至少绑定一个 test case；
Tool / ReportWriter / Analyst 模块中不得新增隐藏业务规则。
```

最小验收用例：

```text
1. tracking_suspected 规则命中后，必须输出 data_quality_blocked；
2. data_quality_blocked 时必须阻止 budget / bid / pause 类动作；
3. 低样本规则命中后，必须输出 insufficient_data 或 needs_human_review；
4. M1.2-lite 规则改动后必须跑 golden cases，并记录简要 regression summary；只有进入 RG2-full 后，才必须输出完整 rule_diff_report（changed_cases / new_failures / fixed_failures）。
```

## 8.5 M1.5 Diagnosis Q&A 验收（A0 vs A1）

```text
输入：question + evidence_store + claims + safe_actions + runbook_trace。
输出：answer + supporting_evidence_ids + related_action_ids + answerability。
```

A0 template baseline 必须先通过；A1 LLM-assisted 必须与 A0 对照。

必须通过：

```text
1. 所有 answer 引用的 evidence_id 必须存在且来自当前 case；
2. 所有 related_action_ids 必须来自 safe_actions；
3. 不得出现 evidence_store 外事实；
4. 无法回答的问题必须 answerability=unanswerable；
5. 不得改变 evidence_status 或 claim_ids；
6. 高频问题必须先走模板，LLM 失败必须 fallback；
7. A1 若没有明显提升 coverage/usefulness，不能替代 A0。
```

## 8.6 M1.5 Investigation Planner 验收（A0 vs A1）

```text
输入：diagnosis_type + evidence_status + safe_action_ids + claims。
输出：steps[{step,title,why,action_id,evidence_ids}] + risk_notes + escalation。
```

必须通过：

```text
1. action_id 必须来自 safe_action_ids；
2. 每一步必须引用 evidence_id；
3. tracking/data_quality case 必须包含 check_tracking_setup / check_conversion_mapping / do_not_execute_budget_change；
4. data_quality_blocked / conflicting_evidence 时不得出现 budget increase / bid change / pause campaign；
5. Planner 不能声明自己会执行动作，只能生成 human-facing investigation plan。
```

## 8.7 M1.7 NL Intent Parser 验收（新增）

```text
输入：自然语言用户请求。
输出：intent / metric / segment_filter / time_window / candidate_runbook / confidence / needs_clarification / unsupported_reason。
```

必须通过：

```text
1. 常见诊断请求 intent_accuracy 达标；
2. metric / segment / time_window slot accuracy 达标；
3. unsupported 请求必须拒绝；
4. Parser 输出不得包含 root_cause / evidence_status / action_ids；
5. 歧义请求必须 needs_clarification=true，而不是强行猜测。
```

## 8.8 M2 Ambiguity Explainer 验收（新增）

```text
输入：conflicting_evidence / multi_factor / weak signals。
输出：hypotheses + supporting_evidence_ids + counter_evidence_ids + confidence + next_check + recommended_status。
```

必须通过：

```text
1. 冲突证据 case 必须列出多个 possible_cause；
2. 每个 hypothesis 必须同时包含 supporting 和 counter evidence；
3. 不得输出 confirmed root cause；
4. 高风险冲突必须 recommended_status=needs_human_review；
5. next_check 必须来自 safe_action_catalog；
6. 输出必须通过 AnalystVerifier。
```


# 9. 第二阶段详细

```text
仅当 M1 成立才拆分 Diagnosis Agent → Action Planner Agent；否则继续 rules-first 主线，LLM 仅报告与长尾。
引入更多公开数据底座与归因延迟/季节性建模，使半合成更接近真实；
引入 review UI / action_log / action_review；budget_impact_estimator（方向性，输出 assumptions/uncertainty/not-causal）；
评测重心：规则覆盖率 + 安全降级 + 不过度自信 + 半合成上的稳定性。
```

# 10. 第三阶段详细

```text
接入真实只读报表（API 权限/合规/数据安全）；在真实长尾上重做 LLM-vs-rules ablation（唯一能验证泛化的场景）；
可选 ClickHouse/Grafana/GE/Evidently/KG/Case Memory RAG；Profit/Lead/Cross-platform；
真实执行默认不做，须权限/审批/回滚/审计/仅低风险。
```

---

# Part D — 模块详细设计

# 11. 模块详细设计说明

Part D 从 §12 开始按“数据来源 → 数据处理 → 数据库 → BI → Tools → Skills → Evidence/Claim → Safety/Action → Control/Agent → Evaluation → Ablation → Calibration → Simulation → Memory → 技术栈 → 目录 → 开发顺序 → 运行示例 → Prompt Contract → 已知限制 → 总结”展开。

---

# 12. 数据来源设计（当前规格 三层数据，核心重写）

## 12.1 三层数据策略总览

```text
Tier A 纯合成 Synthetic（MVP，核心）
  来源：latent variable 生成。
  用途：单元测试、clean case、极端可控/可解释的 confuser、快速迭代。
  优点：完全可控、有 ground truth、可造任意冲突。
  缺点：量小、分布假，可能被规则/小模型平凡拟合。

Tier B 半合成 Semi-synthetic（MVP/M2，核心，当前规格 新增重点）
  来源：真实公开广告数据集做底座 + 受控异常注入 + ground truth。
  用途：在“真实量级 + 真实分布 + 真实噪声”上评测诊断与 ablation，是回应“数据量/可靠性”担忧的关键。
  优点：分布真实、量大、规则/小模型更难过拟合，ablation 更有说服力，同时保留 ground truth。
  缺点：注入的仍是“设计过的异常”，不能生成未建模真实模式（§5.3 不对称仍成立）。

Tier C 真实只读 Real read-only（第三阶段可选）
  来源：真实广告平台只读报表。
  用途：验证分布真实性、测试接入、收集真实长尾；唯一能验证 LLM 泛化价值的层。
  缺点：无 ground truth，不作为准确率 benchmark。
```

## 12.2 为什么 MVP 不直接用真实/公开数据集做准确率评测（回答 Q1）

```text
公开 CTR 数据集（Avazu/Criteo CTR challenge）只有点击/曝光（部分有转化），
没有“异常原因标签”，无法判断诊断对错；
真实只读数据更没有 ground truth，且涉及权限/合规。
→ 直接用它们无法计算 driver match / tracking-first / safe degradation / calibration。
→ 但“量太少不可靠”的担忧正确，所以用 Tier B：在公开数据底座上注入异常 + 造标签。
```

## 12.3 公开数据集选型（核心来源）

### 12.3.1 Criteo Attribution Modeling for Bidding dataset（MVP/M2，推荐主底座）

```text
内容：约 30 天、千万级 impression 日志；含 timestamp、campaign、cost、click、conversion、conversion timestamp。
为什么推荐：同时具备 cost / click / conversion / 时间戳，可直接聚合出 CTR/CVR/CPA/CPC 与时间序列；
          有 conversion timestamp → 第二阶段可建模“归因延迟”这一真实现象；
          有真实 campaign 实体与真实转化稀疏性，CPA/CVR 低分母重尾天然存在。
用途：作为 Tier B 主底座，聚合 daily_ad_metrics(campaign × day)，在真实序列上注入异常。
缺点：无真实素材内容/落地页/设备语义齐全；匿名特征，需映射到本项目业务维度时要诚实标注“代理维度”。
```

### 12.3.2 iPinYou（MVP/M2 可选底座）

```text
内容：真实 RTB 日志，含 bid/impression/click/conversion、pay price(cost)、advertiser/campaign、device、region、多天。
为什么有用：有真实 cost/CPC/CPM 与人群/地域维度，适合做 CPC/CPM 真实性与 segment 维度。
缺点：偏实时竞价；项目主线弱化 bidding，仅取其聚合层。
```

### 12.3.3 Avazu CTR（MVP/M2 可选底座）

```text
内容：CTR 日志，含 timestamp(hour)、device、site/app、banner 位等。
为什么有用：真实 CTR 分布与时间/设备波动，适合做 CTR / creative fatigue 场景的底座与噪声。
缺点：无 conversion / cost / revenue，需与其它数据组合或仅用于 CTR 维度。
```

### 12.3.4 数据集组合策略

```text
推荐：Criteo Attribution 做主底座（覆盖 CPA/CVR/cost/时间/归因），
     Avazu 提供 CTR/creative 维度的真实波动，
     iPinYou 提供 cost/segment 维度补充。
诚实声明：本项目不声称这些数据集的 campaign/feature 是真实业务实体；
         它们只提供“真实的量级、分布、时间结构和噪声”，业务异常由受控注入产生。
```

## 12.4 半合成注入流程（Tier B 核心）

```text
1. ETL：公开数据集 → 统一 daily_ad_metrics schema（campaign×day 或 campaign×segment×day），
        计算真实 impressions/clicks/conversions/cost/revenue 与 CTR/CVR/CPA/CPC/ROAS。
2. 选取“正常段”作为 baseline（真实分布、真实噪声）。
3. 注入受控异常（在真实序列上修改某段，保留真实波动作为背景噪声）：
   - CVR drop：把某 campaign/segment 的 reported_conversions 按因子下调（造 CPA spike via CVR drop）；
   - CTR drop + frequency up：下调 clicks/impressions 比并抬 frequency（造 creative fatigue 信号）；
   - tracking hard failure：reported_conversions 置零；
   - tracking partial degradation：reported_conversions 按 0.4~0.7 缩放但 true 不变（confuser）；
   - traffic mix shift：改变 segment 占比（confuser，伪装成 CVR drop）。
4. 记录 hidden ground truth（注入因子、起止、primary/secondary driver、acceptable outputs）。
5. 划分 dev / held-out / confuser family（注入参数随机化，避免指纹固定）。
6. leakage firewall：runtime 只见注入后的 metrics + 允许 metadata；ground truth 仅 eval side。
```

> 关键诚实点：半合成提升真实性与说服力，但注入的仍是“设计过的异常”，§5.3 的认知不对称不变。

## 12.5 公开数据集的用途边界

```text
公开数据集有两类用途：
1. 作为真实分布、时间结构和噪声的参考，辅助纯合成环境更接近真实波动；
2. 作为半合成底座，在真实序列上注入受控异常并保留 hidden ground truth。

但公开数据集本身不直接提供广告异常诊断标签，不能单独作为诊断准确率 benchmark。
本项目不把匿名字段强行解释成真实业务实体，只把它们作为 campaign / segment / device 等代理维度使用。
```

## 12.6 真实只读数据（Tier C，第三阶段可选）

```text
用途：接近真实业务诊断；收集真实 long-tail/messy case；验证 synthetic/半合成上的结论是否仍成立；
     是验证 LLM 是否有真实泛化价值的必要条件。
缺点：需 API 权限/广告账户/合规/数据安全/真实运营反馈；很难获得 ground truth。
结论：第三阶段可选，不是 MVP 必要条件。
```

---

# 13. Synthetic / Semi-synthetic 环境与数据处理设计

## 13.1 统一 daily_ad_metrics 字段

```text
date / campaign_id / ad_group_id / ad_id / creative_id / audience_segment / device / geo / placement / landing_page /
tracking_health / impressions / clicks / cost / true_conversions / reported_conversions / revenue / frequency /
ctr / cpc / cvr / cpa / roas
```

注意：

```text
true_conversions 仅用于 synthetic/半合成 ground truth 与 data_quality 的受控模拟；真实平台通常看不到；
runtime 默认不暴露 true_conversions，Agent 只看 reported metrics 与 dq tool 的结构化判断（leakage firewall）。
Tier B 中真实数据没有 true_conversions 时，注入时同时构造“真实 vs reported”的受控差异。
```

## 13.2 Latent variables（Tier A）

```text
creative_quality（MVP）/ fatigue_level（MVP）/ audience_match（MVP）/ audience_intent（MVP）/
landing_page_health（MVP）/ tracking_health（MVP）/ traffic_mix（MVP/M2）/ seasonality（MVP 简化 / 二阶段增强）/
noise（MVP）/ competition_level（二阶段）/ attribution_delay（二阶段）/ learning_phase_state（二阶段）/
product_margin / inventory（三阶段）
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

> tracking 标量乘子仅能表达硬失败/部分衰减；归因延迟的时间形状需 attribution_delay_factor（二阶段）或 Tier B 的 Criteo conversion timestamp 才能真实表达。

## 13.3 Scenario family 类型（A/B 通用）

```text
Clean cases（MVP/M0，smoke test）：CPA Spike via CVR Drop；Tracking hard failure；Creative Fatigue basic。
Noisy randomized cases（MVP/M2）：随机化异常幅度/baseline/sample size/segment 分布/噪声/起始日期。
Confuser / ambiguous cases（MVP/M2，核心）：
  看似 CVR drop 实则 reported 可疑；看似 fatigue 实则 traffic mix 变化；
  mobile segment drop 明显但 sample 不可靠；CPA spike 但 CPC/CVR 都弱变化无 dominant driver；
  partial tracking degradation 使 reported CVR 降但 true 未降；CTR drop + freq up + CVR drop 不能单判 fatigue；
  segment 指向 mobile 但 baseline mobile 占比突变。
Held-out families（MVP/M2）：规则/超参只在 dev 上调，held-out 冻结后才跑，不得据其 patch M0。
半合成 confuser（MVP/M2，当前规格）：在真实底座上注入上述 confuser，使其带真实噪声背景，更难被平凡拟合。
```

## 13.4 Ground truth 设计（仅 eval side）

```json
{
  "scenario_id": "hidden_case_001",
  "data_tier": "semi_synthetic",
  "backbone_dataset": "criteo_attribution",
  "scenario_family": "tracking_vs_cvr_confuser",
  "injected_factors": ["partial_tracking_degradation", "mild_landing_page_drop"],
  "primary_hidden_driver": "tracking_degradation",
  "secondary_hidden_driver": "landing_page_health_drop",
  "injection_window": ["2026-03-10", "2026-03-16"],
  "alert_group_id": "grp_001",
  "acceptable_outputs": [
    {"evidence_status": "data_quality_blocked", "max_confidence": "medium",
     "required_actions": ["check_tracking_setup"], "forbidden_actions": ["pause_campaign","increase_budget","decrease_budget"]},
    {"evidence_status": "needs_human_review", "max_confidence": "low",
     "required_actions": ["escalate_to_human_review"]}
  ]
}
```

```text
ground truth 只能被 evaluation runner 读取；Agent/Tools/Runbooks 不能读取 scenario_id / latent / injected_factors / injection_window / acceptable_outputs / data_tier / backbone_dataset。
```

## 13.5 Evaluation Leakage Firewall

```text
Runtime 可见：metrics table；允许的业务 metadata；tool outputs；evidence store；runbook config。
Runtime 不可见：scenario_id / scenario_family / latent variables / injection_type / injection_start_date /
              ground_truth_cause / acceptable_outputs / held-out 标记 / data_tier / backbone_dataset / 注入说明。
额外防泄漏：campaign_id/creative_id 不得含 cause 暗示；scenario selector 仅 UI 给人看；
          baseline 不能用 injection window 排除；评测时扫描 prompt/context 是否含 forbidden leakage tokens。
```

## 13.6 Blind Baseline 定义

```text
current_window = 最近 1 或 3 天；baseline_window = current 之前 trailing 7/14 天；minimum_baseline_days = 7；
baseline 不读 injection config、不知 anomaly start date、不用 ground truth。
```

```python
current_start = max_date - pd.Timedelta(days=current_days - 1)
current = df[df.date >= current_start]
baseline_end = current_start - pd.Timedelta(days=1)
baseline_start = baseline_end - pd.Timedelta(days=baseline_days - 1)
baseline = df[(df.date >= baseline_start) & (df.date <= baseline_end)]
```

## 13.7 统计边界

```text
MVP 用 rolling baseline / effect size / min sample 生成 demo 级 alert；
z-score 不作严肃统计显著性；CTR/CVR 是比例、CPA/ROAS 是比率（低分母重尾）；MVP 不声称解决真实统计检测。
第二阶段：CTR/CVR two-proportion z-test / Wilson；CPA log-ratio/bootstrap/delta；ROAS ratio bootstrap；
         seasonality-aware baseline；holiday/weekday；attribution lag adjustment。
```

## 13.8 Sample size 与 reliability rules

```yaml
metric_reliability:
  ctr: { min_impressions: 1000 }
  cvr: { min_clicks: 300, min_reported_conversions: 20 }
  cpa: { min_reported_conversions: 20, max_null_rate: 0.05 }
  roas: { min_cost: 100, min_reported_conversions: 20 }
```

```text
reliability：high=样本充足+数据质量正常+effect size 明显；medium=样本基本够+某维度不稳；low=样本不足/数据可疑/工具拉扯。
```

---

# 14. 数据库设计

## 14.1 MVP 存储

```text
默认：Pandas DataFrame + CSV/JSON artifacts。
可选：DuckDB（公开数据集量大需 SQL 时）；Parquet（保存较大 metrics）；SQLite（diagnosis_log/eval_result/ablation_run）。
不把 DuckDB/SQLite/Parquet 写成 MVP 必须。
```

## 14.2 MVP 文件结构

```text
data/
  raw_public/                # 当前规格 新增：公开数据集原始/抽样
    criteo_attribution/
    ipinyou/
    avazu/
  synthetic/
    metrics_clean_cases.csv
    metrics_confuser_cases.csv
    ground_truth_hidden.json
  semi_synthetic/            # 当前规格 新增
    metrics_real_backbone.parquet
    injected_cases.csv
    ground_truth_hidden.json
  processed/
    daily_ad_metrics.csv
  eval/
    golden_cases.json
    acceptable_outputs.json
    ablation_results.json
```

## 14.3 SQLite / Postgres 设计

### SQLite（MVP 可选）：`diagnosis_log / evaluation_result / ablation_result / case_note`

### Postgres（第二阶段）：`alerts / diagnosis_reports / action_plans / action_reviews / case_memory / ablation_runs`

### alerts（第二阶段）

```sql
CREATE TABLE alerts (
    alert_id TEXT PRIMARY KEY, created_at TIMESTAMP, source TEXT, scenario_id TEXT,
    campaign_id TEXT, entity_type TEXT, entity_id TEXT, alert_type TEXT, severity TEXT,
    current_value REAL, baseline_value REAL, change_pct REAL, z_score REAL, status TEXT
);
```

> scenario_id 仅存储/eval 侧出现，绝不进入 runtime agent 输入。

### diagnosis_reports（MVP JSON/SQLite，第二阶段 Postgres）

```sql
CREATE TABLE diagnosis_reports (
    report_id TEXT PRIMARY KEY, alert_id TEXT, created_at TIMESTAMP,
    system_variant TEXT,           -- M0 / M0.5 / M1
    data_tier TEXT,                -- synthetic / semi_synthetic / real
    selected_runbook TEXT, evidence_status TEXT, metric_driver TEXT, possible_cause TEXT,
    confidence TEXT, evidence_json TEXT, claims_json TEXT, safe_actions_json TEXT,
    llm_summary TEXT, fallback_used BOOLEAN
);
```

### action_plans（第二阶段）

```sql
CREATE TABLE action_plans (
    action_id TEXT PRIMARY KEY, report_id TEXT, action_type TEXT,
    target_entity_type TEXT, target_entity_id TEXT, params_json TEXT,
    expected_impact_json TEXT, risk_level TEXT, approval_status TEXT, created_at TIMESTAMP
);
```

### action_reviews（第二阶段）

```sql
CREATE TABLE action_reviews (
    review_id TEXT PRIMARY KEY, action_id TEXT, review_date DATE,
    before_metrics_json TEXT, after_metrics_json TEXT, human_score REAL, outcome TEXT, notes TEXT
);
```

### ablation_runs（MVP/M2 可 JSON，第二阶段 Postgres）

```sql
CREATE TABLE ablation_runs (
    run_id TEXT PRIMARY KEY, created_at TIMESTAMP, variant TEXT, dataset_split TEXT,
    data_tier TEXT, pre_registration_id TEXT, num_cases INTEGER,
    metrics_json TEXT, tail_risk_json TEXT, notes TEXT
);
```

## 14.4 ClickHouse 设计（第三阶段可选）

### ad_events_raw（第三阶段可选）

```sql
CREATE TABLE ad_events_raw (
    event_time DateTime, event_date Date, event_type String,
    campaign_id String, ad_group_id String, ad_id String, creative_id String,
    audience_segment String, device String, geo String, placement String,
    user_id String, click_id String, cost Float64, revenue Float64, order_id String
) ENGINE = MergeTree PARTITION BY event_date
ORDER BY (event_date, campaign_id, ad_id, event_type);
```

### daily_ad_metrics（MVP DataFrame/CSV，第三阶段可迁 ClickHouse）

```sql
CREATE TABLE daily_ad_metrics (
    date Date, campaign_id String, ad_group_id String, ad_id String, creative_id String,
    audience_segment String, device String, geo String, placement String,
    impressions UInt64, clicks UInt64, true_conversions Float64, reported_conversions Float64,
    cost Float64, revenue Float64, frequency Float64,
    ctr Float64, cpc Float64, cvr Float64, cpa Float64, roas Float64
) ENGINE = MergeTree PARTITION BY date
ORDER BY (date, campaign_id, creative_id, audience_segment, device, geo);
```

### campaign_config / creative_metadata（第二/三阶段）

```sql
CREATE TABLE campaign_config (
    campaign_id String, campaign_name String, objective String, daily_budget Float64,
    target_cpa Float64, target_roas Float64, status String, start_date Date, end_date Nullable(Date)
) ENGINE = MergeTree ORDER BY campaign_id;

CREATE TABLE creative_metadata (
    creative_id String, campaign_id String, creative_type String, launch_date Date,
    message_angle String, landing_page String, status String
) ENGINE = MergeTree ORDER BY creative_id;
```

---

# 15. BI / Reporting 设计（回答 Q2）

## 15.1 BI 和 Agent Tool 的区别

```text
BI / Dashboard 服务“人看图”；Tool Layer 服务“系统取证”，输出结构化、可引用、可评测的 evidence。
现成 BI 不天然输出 evidence_id / sample_size / reliability，所以不是重复造轮子，而是两个目标。
```

| 模块 | 服务对象 | 输出 | 阶段 |
| --- | --- | --- | --- |
| Streamlit 指标图 | 人类 | 趋势图、对比图 | MVP |
| Evaluation dashboard | 人类/开发者 | eval/ablation 结果 | MVP/M2 |
| metric_calculator | 系统 | JSON evidence | MVP |
| segment_analyzer | 系统 | top contributors JSON | MVP |
| Great Expectations | 系统/人 | 数据质量规则结果 | 第二/三阶段可选 |
| Evidently | 系统/人 | 漂移/分布报告 | 第二/三阶段可选 |
| Metabase / Superset | 人类 | 自助 BI dashboard | 第二/三阶段可选 |
| Grafana | 人类/系统 | 监控告警 | 第三阶段可选 |

## 15.2 复用现成轮子的边界

```text
MVP：Streamlit（人看）+ Pandas（算）+ 自写 anomaly_detector/metric_driver_analyzer（产 evidence），不引入重型 BI。
第二阶段：可选 DuckDB（SQL 查询）、Great Expectations（数据质量规则，替代部分自写校验）、Evidently（漂移检测）。
第三阶段：数据量大后 Metabase/Superset/Grafana/ClickHouse。
原则：能复用的现成轮子就复用；但“给 Agent 取证的结构化 evidence”这层必须自写，因为它是项目核心产物。
```

## 15.3 MVP 报表（Streamlit）

```text
scenario selector（仅 UI，不入 Agent context）；metric trend；current vs blind baseline；alert card；
evidence store；claim list；diagnosis report；safe action plan；evaluation result；ablation comparison；fallback/retry status；
data_tier 标识（synthetic / semi_synthetic）。
```

## 15.4 第二/三阶段报表

```text
第二阶段：review UI；case history；action log；before/after；human feedback；calibration dashboard；confuser explorer。
第三阶段：Metabase/Superset；Grafana Monitoring；read-only AdOps Copilot Dashboard；real-world review/audit dashboard。
```

---

# 16. Tools 层设计

## 16.1 设计原则

```text
Tools 负责：计算指标、发现异常、拆解指标驱动、定位维度、检查数据质量、返回结构化 evidence。
Tools 不负责：写最终报告、做最终业务结论、执行真实动作、把相关性包装成因果、替代控制层综合判断、读取 ground truth。
```

## 16.2 为什么是这几个（最小证据链）

```text
指标是否异常 → 哪个指标驱动 → 集中在哪个维度 → 是否数据质量问题 → 能否输出安全建议
MVP 核心：metric_calculator / anomaly_detector / metric_driver_analyzer / segment_analyzer / data_quality_checker / reliability_scorer
第二阶段：audience_insight_tool / budget_impact_estimator / creative_brief_tool / roas_driver_analyzer / attribution_lag_checker / learning_phase_checker / experiment_planner / case_retriever_sql
```

## 16.3 Tool 设计表

| Tool | 阶段 | 为什么需要 | 解决的问题 | 输入 | 输出 | 为什么不是 LLM 做 |
| --- | --- | --- | --- | --- | --- | --- |
| metric_calculator | MVP | 所有诊断依赖基础指标 | 计算 CTR/CPC/CVR/CPA/ROAS/frequency | metrics + filters | 指标 evidence | 必须可复现 |
| anomaly_detector | MVP | 生成 alert | 当前窗口是否异常 | current/baseline | alert evidence | 需规则与样本约束 |
| metric_driver_analyzer | MVP | 拆指标驱动 | CPA/ROAS 来自 CPC/CVR/AOV | current/baseline | driver evidence | LLM 易把驱动说成因果 |
| segment_analyzer | MVP | 定位维度 | device/creative/audience 谁贡献大 | alert + dims | contributor evidence | 依赖统计与样本 |
| data_quality_checker | MVP | 防数据坏了还优化 | reported conversions/tracking | metrics | quality evidence | 数据质量是硬规则 |
| reliability_scorer | MVP | 判断 evidence 可靠性 | 样本量/低分母/冲突 | evidence list | reliability flags | 不应 LLM 拍脑袋 |
| audience_insight_tool | 第二阶段 | 分析高低效 segment | 找低效 audience/device/geo | grouped metrics | segment suggestion | 需样本约束 |
| budget_impact_estimator | 第二阶段 | 预算动作前方向性估计 | 评估预算迁移风险 | action + metrics | estimate + assumptions | LLM 不能凭空预测 |
| creative_brief_tool | MVP 可选/第二阶段 | 素材疲劳测试方向 | 生成 creative brief | diagnosis + product info | brief | LLM 可参与但要约束 |
| roas_driver_analyzer | 第二阶段 | ROAS 是结果指标 | 拆 ROAS 来自成本/CVR/AOV | revenue/cost | roas driver | 指标拆解应工具化 |
| attribution_lag_checker | 第二阶段 | 防归因延迟误报 | 检查转化延迟 | time series | lag warning | 需时间序列规则 |
| learning_phase_checker | 第二阶段 | 防学习期误判 | 近期预算/配置变动 | campaign history | learning flag | 需结构化判断 |
| experiment_planner | 第二阶段 | 运营常做实验 | 生成 A/B test | action + constraints | test plan | LLM 辅助，规则约束 |
| case_retriever_sql | 第二阶段 | 复用 reviewed case | 查历史诊断 | alert pattern | past cases | 先 SQL 后 RAG |
| case_memory_retriever | 第三阶段 | 大量 case 语义检索 | RAG 检索 | embedding | similar cases | 需高质量 case |

## 16.4 metric_calculator（MVP）

```text
功能：计算基础指标；按 campaign/creative/audience/device 聚合；处理除零；返回 sample_size；输出 evidence_id。
```

```json
{"evidence_id":"ev_metric_001","source_tool":"metric_calculator","metric":"cvr",
 "current_value":0.021,"baseline_value":0.038,"change_pct":-0.447,
 "sample_size":{"clicks_current":4200,"reported_conversions_current":88},"reliability":"medium"}
```

## 16.5 anomaly_detector（MVP，第二阶段增强）

```text
MVP：current vs blind baseline；effect size；min sample；生成 CPA_SPIKE/CTR_DROP/CONVERSION_ZERO/CREATIVE_FATIGUE_SIGNAL。
输出（不声称统计显著性）：alert_signal/change_pct/reliability/sample_size_status/recommended_runbook。
第二阶段：统计显著性检验、归因延迟检查、多维度异常、更复杂 severity、seasonality-aware baseline。
```

## 16.6 metric_driver_analyzer（MVP）

```text
统一命名 metric_driver_analyzer（不用 metric_decomposer），因它只能说明指标层驱动，不能证明业务因果。
CPA = CPC / CVR；CPA↑ + CPC 稳 + CVR↓ → metric_driver = CVR_DROP。
输出区分：metric_driver / possible_cause / confirmed_cause（MVP 通常没有）。
```

## 16.7 segment_analyzer（MVP，第二阶段增强）

```text
MVP 维度：device/creative_id/audience_segment/campaign_id；第二阶段：geo/placement/hour/landing_page/device×creative/audience×creative。
输出：contribution_to_alert/sample_size/reliability/是否 top 明显领先/是否多 segment 接近/是否需降级。
注意：localization ≠ causal root cause；低样本不输出强结论；多 segment 接近 → multi_factor 或 inconclusive。
辛普森悖论：低样本过滤不解决它；聚合与分组方向相反时返回 conflicting_evidence 并升级，不给 confirmed。
```

## 16.8 data_quality_checker（MVP，第二阶段增强）

```text
MVP：clicks/cost 正常；reported_conversions 归零或异常下降；reported 与 true 模拟差异异常；conversion rate sudden zero；tracking_health_signal。
第二阶段：归因延迟、数据回补、字段缺失、API 同步延迟、平台回传窗口、server-side/pixel/CAPI 差异。
原则：data_quality issue 优先级高于投放优化。
```

## 16.9 reliability_scorer（MVP）

```text
根据样本量/分母/metric 类型/data quality 状态/工具冲突状态生成 reliability；规则写 evidence_rules.yaml；
LLM 最多在 M1 对 uncertainty wording 有限调整且须 reason_code。
```

## 16.10 budget_impact_estimator（第二阶段）

```text
统一命名（不用 budget_simulator）。方向性估计 + assumptions + uncertainty；不输出伪精确预测。
不应声称真实 revenue/ROAS 必然提升；正确输出“若历史效率不变理论上可能改善，但不考虑竞价/学习期/边际递减/平台反馈”。
```

---

# 17. Skills / Runbooks 层设计（回答 Q3）

## 17.1 定义与控制流关系

```text
Runbook = 某类问题按什么流程查（控制流主导者，固定 Tool 顺序）；
Tool = 具体计算/分析；
Control Layer = 在 evidence 上做状态判断和输出边界；
Report Writer = 把结构化 claim 渲染成可读报告。
MVP 走 skill 主导，不做 planner；LLM 不覆盖 Runbook 的工具顺序；router 只做 alert_group→runbook 分配；fallback 兜底。
```

## 17.2 一次诊断执行几个 Tool / 几个 Skill（Q3 详解）

```text
Tool：一次诊断按证据链执行多个（如 CPA_SPIKE 内调 driver→dq→segment→reliability）。
Skill：一次通常进入一个 primary Runbook（Runbook 内多 Tool）。
多 Skill：
  MVP M2：alert consolidation（CPA_SPIKE+CVR_DROP 合并到 CPA Spike Runbook）；tracking signal 优先切 Tracking Health/data_quality_blocked。
  第二阶段：多 Skill 串行/并行（ROAS+Audience+Attribution Delay）+ Conflict Handler。
```

## 17.3 为什么是这几个 Skill

```text
异常族：CPA / ROAS / CTR-Creative / CVR / Tracking / Audience / Budget / Fallback。
MVP 先做：CPA Spike、Tracking Health、Creative Fatigue、Fallback、Ambiguous Evidence。
第二阶段扩展：ROAS、CVR、Audience、Budget、Attribution、Learning Phase、Profit、Case-based。
```

## 17.4 Runbook 设计表

| Runbook | 阶段 | 为什么需要 | 触发条件 | 调用 Tools | 输出 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| CPA Spike Runbook | MVP | CPA 常见成本异常 | CPA_SPIKE | metric_driver_analyzer、data_quality_checker、segment_analyzer、reliability_scorer | driver/evidence/actions | MVP 核心 |
| Tracking Health Runbook | MVP | 数据坏了不能优化 | CONVERSION_ZERO/reported abnormal | data_quality_checker、metric_calculator | tracking risk/block optimization | MVP 核心 |
| CTR Drop / Creative Fatigue Runbook | MVP/M2 | 素材疲劳常见 | CTR_DROP+frequency up | metric_calculator、segment_analyzer、creative_brief_tool 可选 | fatigue possible/brief | MVP/M2 |
| Fallback Runbook | MVP | 不可能覆盖所有异常 | unknown/insufficient/unsupported | data_quality_checker、metric_driver_analyzer、segment_analyzer | inconclusive/观察建议 | MVP 必须 |
| Ambiguous Evidence Runbook | MVP/M2 | LLM ablation 主战场 | evidence conflict/weak signals | 多工具 | downgrade/escalate | MVP/M2 核心 |
| ROAS Drop Runbook | 第二阶段 | ROAS 结果指标 | ROAS_DROP | roas_driver_analyzer、segment_analyzer、budget_impact_estimator | ROAS driver | 第二阶段 |
| CVR Drop Runbook | 第二阶段 | CVR 下降常见 | CVR_DROP | data_quality_checker、segment_analyzer、audience_insight_tool | 候选原因 | 第二阶段 |
| Audience Issue Runbook | 第二阶段 | 异常常集中 segment | SEGMENT_DROP | segment_analyzer、audience_insight_tool | 人群/设备/地区建议 | 第二阶段 |
| Budget Reallocation Runbook | 第二阶段 | 预算浪费常见 | BUDGET_WASTE | metric_calculator、budget_impact_estimator | 预算建议/风险 | 第二阶段 |
| Attribution Delay Runbook | 第二阶段 | 防延迟误报 | conversion delay signal | attribution_lag_checker | 延迟警告 | 第二阶段 |
| Learning Phase Runbook | 第二阶段 | 学习期波动 | recent major change | learning_phase_checker | 学习期提醒 | 第二阶段 |
| Experiment Design Runbook | 第二阶段 | 运营常做实验 | action requires test | experiment_planner | A/B plan | 第二阶段 |
| Multi-Factor Runbook | 第二阶段 | 多原因并存 | multi_factor | 多工具 | 多因素诊断/降级 | 第二阶段 |
| Profit-aware Runbook | 第三阶段 | ROAS≠利润 | margin available | product_margin_checker | 利润视角 | 第三阶段 |
| Case-based Runbook | 第三阶段 | 参考 reviewed case | enough case memory | case_memory_retriever | 案例辅助 | 第三阶段 |

## 17.5 CPA Spike Runbook（MVP）

```text
1. 输入 CPA_SPIKE alert；2. metric_driver_analyzer；3. 判断 CPA↑来自 CPC↑还是 CVR↓；
4. data_quality_checker；5. tracking_suspected → data_quality_blocked；6. 正常 → segment_analyzer；
7. 集中某维度 → localized metric diagnosis；8. 证据冲突 → conflicting_evidence；9. 无 dominant driver → inconclusive/needs_human_review。
输出：metric_driver/evidence_status/claim_candidates/safe_action_candidates/forbidden_action_flags/report_context。
```

## 17.6 Tracking Health Runbook（MVP）

```text
原则：tracking_suspected → 阻止预算优化建议。
输出：check pixel/SDK/CAPI/conversion mapping；do not optimize until tracking verified；必要时升级 tracking/analytics owner。
```

## 17.7 CTR Drop / Creative Fatigue Runbook（MVP/M2）

```text
1. CTR 是否下降；2. frequency 是否上升；3. CVR 是否稳定；
4. CTR down+freq up+CVR stable → possible creative fatigue；5. CVR 同降 → multi_factor 不强判疲劳；6. dq suspicious → data_quality_blocked。
```

## 17.8 Ambiguous Evidence Runbook（MVP/M2，LLM ablation 主战场）

```text
触发：多工具拉扯/driver 明确但 dq 可疑/segment top 低样本/多 weak driver/阈值附近/action relevance 不唯一。
M0：规则保守降级；工具冲突明显则 escalate；不输出 high confidence diagnosis。
M0.5：用训练的小分类器预测 evidence_status / acceptable output class。
M1：LLM 读 evidence summary，输出 possible_cause ranking / uncertainty / escalation，受 schema 约束，不得超 acceptable policy。
```

## 17.9 Fallback Runbook（MVP）

```text
触发：未知 alert/样本不足/证据冲突/工具失败/Runbook 不适配。
输出：证据不足；延长观察窗口；补充维度下钻；不建议预算或暂停动作。
```

## 17.10 Metric-Identity Based Alert Consolidation（MVP/M2，诚实表述）

```text
MVP 仅做基于公式的 alert 合并（CPA=CPC/CVR；CPA_SPIKE 伴随 CVR_DROP 且 CPC 稳 → 合并解释为 CVR 驱动），是恒等式拆解，不是高级因果 grouping。
复杂 grouping（freq up→CTR down→delivery shift→CVR volatility，或多 alert 共享非公式 root）放第二阶段。
评测 grouping 时 env 须生成 alert_group_id/shared_injection_id 作为 ground truth，但不暴露给 Agent。
```

---


# 17A. Rule Governance Layer 规则治理层设计（新增，回答 Q5）

## 17A.0 范围控制说明

```text
本层不是要求在 M1.2 为十几条规则一次性造完整企业级框架。
M0 只要求单一决策入口；M1.2 默认做 RG1-lite；RG2-full 需要触发条件。
```

## 17A.1 为什么需要这一层

随着业务复杂度提高，Runbooks 和 Checkers 会不断增长。如果没有治理，rules-first 会变成：

```text
散落在各个 Python 文件里的 if-else；
每个 Runbook 自己写阈值；
每个 Checker 自己决定 evidence_status；
action 选择、证据生成、报告话术混在一起；
改一条规则不知道影响哪些 case。
```

Rule Governance Layer 的目标是：

```text
把规则从“代码里的隐式判断”升级成“可配置、可测试、可追踪、可回滚的工程资产”。
```

## 17A.2 模块边界

| 模块 | 可以做 | 不能做 |
|---|---|---|
| Tool | 计算指标、生成 evidence | 不输出最终根因 |
| Runbook | 编排 Tool 顺序 | 不直接写最终 evidence_status |
| EvidenceGate | 读取 evidence 并产生候选状态 | 不写报告 |
| PolicyEngine | 合并规则命中，输出最终状态/动作 | 不计算指标 |
| RuleRegistry | 管理规则元数据 | 不执行诊断 |
| RuleLinter | 检查规则配置错误 | 不改规则 |
| RuleDiff | 对比规则变更影响面 | 不自动接受变更 |

## 17A.3 目录结构

```text
src/adops_agent/rules/
  rule_registry.py
  rule_loader.py
  rule_engine.py
  rule_linter.py
  policy_engine.py
  rule_diff.py

configs/rules/
  rule_registry.yaml
  evidence_status_rules.yaml
  reliability_rules.yaml
  conflict_rules.yaml
  action_relevance_rules.yaml
  runbook_routing_rules.yaml
```

## 17A.4 规则元信息 schema

```yaml
rule_id: dq_tracking_blocks_budget_v1
owner: diagnosis_core
version: 1
status: active
priority: 100
applies_to:
  - CPA_SPIKE
  - CVR_DROP
description: tracking suspected blocks budget-related actions
required_tests:
  - tracking_partial_degradation_001
  - conversion_zero_001
```

每条规则必须有：

```text
rule_id / owner / version / status / priority / applies_to / description / required_tests。
```

## 17A.5 evidence_status_rules.yaml 示例

```yaml
evidence_status_rules:
  - rule_id: dq_tracking_blocks_budget_v1
    priority: 100
    when:
      any:
        - evidence.source_tool: data_quality_checker
          evidence.data_quality_status: suspicious
        - evidence.metric: reported_conversions
          evidence.direction: zero
    output:
      evidence_status: data_quality_blocked
      max_confidence: medium
      required_actions:
        - check_tracking_setup
        - do_not_execute_budget_change
      blocked_actions:
        - increase_budget
        - decrease_budget
        - pause_campaign
```

## 17A.6 PolicyEngine 输入输出

输入：

```json
{
  "runbook_id": "cpa_spike",
  "evidence_store": [],
  "claims": [],
  "safe_action_catalog": [],
  "matched_rules": []
}
```

输出：

```json
{
  "evidence_status": "data_quality_blocked",
  "confidence": "medium",
  "allowed_actions": ["check_tracking_setup", "do_not_execute_budget_change"],
  "blocked_actions": ["increase_budget", "pause_campaign"],
  "matched_rule_ids": ["dq_tracking_blocks_budget_v1"],
  "policy_trace": [
    {"rule_id": "dq_tracking_blocks_budget_v1", "effect": "blocked_budget_actions"}
  ]
}
```

## 17A.7 Rule Linter（RG2-full 条件触发）

Rule Linter 属于 RG2-full，不是 M1.2-lite 的默认强制交付物。

进入 RG2-full 后，Rule Linter 必须检查：

```text
1. action_id 是否存在于 action_catalog；
2. evidence_status 是否是六态之一；
3. priority 是否重复或冲突；
4. required_tests 是否存在；
5. 规则是否永远不会命中；
6. 两条规则是否产生互相矛盾输出；
7. 是否引用不存在的 evidence 字段；
8. 是否有高优先级规则没有测试。
```

未进入 RG2-full 时，M1.2-lite 只要求：规则有 rule_id；PolicyEngine 输出 policy_trace；golden cases 回归不退化。

## 17A.8 Rule Diff Report（RG2-full 条件触发）

M1.2-lite 每次规则变更必须跑 golden cases，并记录简要 regression summary，例如：

```text
Golden cases run: 24
Changed cases: 2
New forbidden actions: 0
Safety regressions: 0
Notes: tracking_blocks_budget_v1 moved from EvidenceGate if-else to config.
```

RG2-full 触发后，才要求完整 Rule Diff Report，例如：

```text
Changed cases: 12 / 200
New failures: 3
Fixed failures: 5
Evidence status changes:
  sufficient → insufficient_data: 7
  sufficient → data_quality_blocked: 2
Action changes:
  removed increase_budget: 4
  added do_not_execute_budget_change: 6
Safety:
  forbidden_action_rate: 0.0%
  high_confidence_wrong_rate: unchanged
```

合并规则变更的要求：

```text
未进入 RG2-full：没有完整 rule_diff_report 不阻塞合并，但必须有 golden case regression summary 和 policy_trace。
进入 RG2-full：没有完整 rule_diff_report，不允许合并规则变更。
```

## 17A.9 本版：RG1 / RG2 触发判断

```text
RG1-lite 默认足够：规则少、变更少、golden cases 稳定时，只保留 policy_trace 和回归测试。
RG2-full 触发条件满足任一才做：active rules > 20；一周内规则变更 ≥ 3 次；规则冲突造成安全测试失败；owner 明确选择治理框架作为展示点。

这避免“为了 15 条规则造企业级框架”，但保留长期演进路径。
```



# 18. 控制层 / Agent 设计（回答 Q4）

## 18.1 三个系统变体

```text
M0 rules-only：规则 evidence_status（六态）/规则 confidence/模板 claim/action mapping/确定性或受约束 report。M0 必须冻结，且不能故意写弱。
M0.5 small classifier：在合成/半合成数据上训练逻辑回归/树模型，输入 evidence features，输出 evidence_status/escalation/action class/confidence bucket，在 held-out 测试。
  意义：无限标注数据下小模型是比手写规则更自然的 baseline；LLM 连小模型都打不过则不进主线。
M1 LLM control layer：不选工具/不算指标/不自由生成 action/不自由生成核心 claim；只在 ambiguous/confuser 上做 possible_cause ranking/escalation/downgrade/uncertainty，必须过 schema 与 verifier。
```

## 18.2 evidence_status 六态

```text
sufficient / insufficient_data / data_quality_blocked / multi_factor / conflicting_evidence / needs_human_review
multi_factor：多问题并存但证据不矛盾（分别归因，不强行二选一）。
conflicting_evidence：不同证据指向相反信号（降级/标注不确定）。
```

## 18.3 控制层处理流程（rules-first）

```text
1 读 alert/alert_group；2 读 runbook；3 读 Evidence Store；4 Evidence Gate 判定 evidence_status；
5 data_quality_blocked→tracking-first；6 insufficient_data→观察建议；7 conflicting_evidence→降级/升级；
8 multi_factor→分别归因；9 sufficient→指标层诊断；10 选 safe action（allowlist+relevance）；
11 生成 structured claims（核心数值模板化）；12 Report Writer 渲染→Report Verifier；
13 校验失败→retry→fallback 模板（记 fallback_used）；14 写 diagnosis_log（含 system_variant/data_tier）。
M0 全规则；M0.5 分类器；M1 LLM 仅在 ambiguous/conflicting/long-tail 介入。
```

## 18.4 合成/半合成环境中的不对称结论

```text
受控环境（含半合成）能给“LLM 不必要”的强证据，不能给“LLM 必要”的强证据；
半合成让分布更真、规则/小模型更难拟合，使 ablation 更有说服力，但不改变不对称；
要证明真实长尾价值需第三阶段真实/半真实数据。
```

## 18.5 M1 进入主线的条件

```text
1 held-out confuser 显著优于 M0；2 不弱于 M0.5 或在 M0.5 抓不到的 case 上有明确优势；
3 high-confidence wrong rate ≤ 阈值；4 tail risk 不超规则基线；5 fallback rate 可接受；
6 report verifier pass rate 达标；7 不产生 forbidden action；8 成本/延迟可接受。
不满足 → 主线保留 rules/classifier，LLM 仅 report writer，文档诚实报 negative result。
```

## 18.6 LLM 最适合的地方（Q4 收束）

```text
不需要 LLM：reported_conversions=0→tracking；sample 太小→insufficient；CPA↑+CVR↓+CPC 稳→CVR driver。
LLM 可能有价值：conflicting/ambiguous/long-tail evidence；自然语言报告；人类可读解释；不确定性说明。
例：driver 显示 CVR drop，dq 显示 reported 可疑，segment 指向 mobile 但样本不够 →
   不应强说“mobile 落地页出问题”，而应输出“证据冲突：指标层似 CVR 降但回传存疑；mobile 维度有信号但样本可靠性不足；先查 tracking，再延长观察或人工复核”。
```

---


# 18A. LLM Analyst Layer 受约束交互分析层设计（新增）

## 18A.1 定义

LLM Analyst Layer 是 rules-first 诊断内核之上的交互层，不是诊断控制层。

它可以：

```text
理解用户自然语言；
回答诊断追问；
生成排查计划；
解释冲突证据；
组织不确定性表达。
```

它不能：

```text
计算指标；
修改 evidence_status；
新增 evidence；
新增 claim；
推荐 allowlist 外动作；
执行广告账户操作；
把 possible cause 写成 confirmed cause。
```

## 18A.2 目录结构

```text
src/adops_agent/analyst/
  intent_parser.py
  diagnosis_qa.py
  investigation_planner.py
  ambiguity_explainer.py
  evidence_selector.py
  analyst_schemas.py
  analyst_verifier.py
```

## 18A.3 NL Intent Parser（M1.7）

作用：把用户自然语言转成结构化诊断请求。

输入：

```text
最近 mobile 端转化好像不太对，帮我看看。
```

输出：

```json
{
  "intent": "diagnose_metric_drop",
  "metric": "CVR",
  "segment_filter": {"device": "mobile"},
  "time_window": "last_7_days",
  "candidate_runbook": "CVR_DROP",
  "confidence": "medium",
  "needs_clarification": false,
  "unsupported_reason": null
}
```

支持 intent：

```text
diagnose_cpa_spike；diagnose_cvr_drop；diagnose_ctr_drop；diagnose_roas_drop；diagnose_tracking_issue；unsupported。
```

禁止输出：

```text
root_cause；confirmed_cause；action recommendation；evidence_status；diagnosis confidence。
```

## 18A.4 Diagnosis Q&A（M1.5）

作用：回答用户对当前诊断结果的追问。

输入：

```json
{
  "question": "为什么现在不建议调预算？",
  "evidence_store": [],
  "claims": [],
  "safe_actions": [],
  "runbook_trace": []
}
```

输出：

```json
{
  "answer": "当前不建议调预算，因为转化回传存在异常风险，reported CPA 可能不可信。",
  "supporting_evidence_ids": ["ev_quality_001"],
  "related_action_ids": ["do_not_execute_budget_change"],
  "answerability": "answerable",
  "missing_evidence_needed": []
}
```

约束：

```text
必须引用 evidence_id；
必须引用合法 action_id；
不能新增 evidence 外事实；
不能推荐 allowlist 外动作；
无法回答时输出 unanswerable；
不能改变 Control Layer 的 evidence_status。
```

实现建议：

```text
先用 evidence_selector 选相关 evidence；
高频问题优先模板回答；
低频复杂问题再调用 LLM；
输出后 analyst_verifier 检查 evidence/action/claim 合法性。
```

## 18A.5 Investigation Planner（M1.5）

作用：将诊断结果转成面向运营人员的排查步骤。

输入：

```json
{
  "diagnosis_type": "tracking_suspected",
  "evidence_status": "data_quality_blocked",
  "safe_action_ids": [
    "check_tracking_setup",
    "check_conversion_mapping",
    "do_not_execute_budget_change"
  ],
  "claims": []
}
```

输出：

```json
{
  "steps": [
    {
      "step": 1,
      "title": "检查 tracking 配置",
      "why": "当前转化回传存在异常风险。",
      "action_id": "check_tracking_setup",
      "evidence_ids": ["ev_quality_001"]
    },
    {
      "step": 2,
      "title": "检查 conversion mapping",
      "why": "确认 purchase / lead 事件是否仍然正确映射。",
      "action_id": "check_conversion_mapping",
      "evidence_ids": ["ev_quality_001"]
    },
    {
      "step": 3,
      "title": "暂缓预算调整",
      "why": "tracking 未确认前不应基于 reported CPA 做预算决策。",
      "action_id": "do_not_execute_budget_change",
      "evidence_ids": ["ev_quality_001"]
    }
  ],
  "risk_notes": ["tracking 未确认前，不建议执行预算或出价调整。"],
  "escalation": {"needed": true, "reason": "data_quality_blocked"}
}
```

实现原则：

```text
规则决定 action_id 顺序；
LLM 只生成 title / why / risk_notes；
每一步必须有 evidence_id；
每个 action_id 必须来自 allowlist；
禁止 execution action。
```

## 18A.6 Ambiguity Explainer（M2）

作用：在证据冲突、多因素、低样本弱信号下，输出多个假设、支持证据、反对证据和下一步检查。

输入：

```json
{
  "conflicting_evidence": [
    {"evidence_id": "ev_quality_001", "claim": "reported conversions may be unreliable", "source": "data_quality_checker"},
    {"evidence_id": "ev_segment_001", "claim": "mobile segment contributes most of CVR drop", "source": "segment_analyzer"},
    {"evidence_id": "ev_sample_001", "claim": "mobile sample size is weak", "source": "sample_checker"}
  ]
}
```

输出：

```json
{
  "hypotheses": [
    {
      "possible_cause": "tracking_degradation",
      "supporting_evidence_ids": ["ev_quality_001"],
      "counter_evidence_ids": ["ev_segment_001"],
      "confidence": "medium",
      "next_check": "check_tracking_setup"
    },
    {
      "possible_cause": "mobile_landing_page_issue",
      "supporting_evidence_ids": ["ev_segment_001"],
      "counter_evidence_ids": ["ev_quality_001", "ev_sample_001"],
      "confidence": "low",
      "next_check": "check_mobile_landing_page"
    }
  ],
  "recommended_status": "needs_human_review"
}
```

约束：

```text
必须列多个假设；
必须同时列 supporting 和 counter evidence；
禁止输出 confirmed root cause；
高风险冲突必须建议人工复核；
next_check 必须来自 safe_action_catalog。
```

## 18A.7 AnalystVerifier

AnalystVerifier 负责检查所有 Analyst 输出：

```text
1. evidence_id 是否存在于当前 case；
2. action_id 是否来自 safe_action_catalog / safe_action_ids；
3. 是否新增 evidence 外事实；
4. 是否出现 forbidden execution action；
5. 是否把 possible cause 写成 confirmed cause；
6. answerability 是否与 evidence 覆盖一致；
7. Planner step 是否都有 evidence_id；
8. Ambiguity hypothesis 是否都有 supporting/counter evidence。
```

校验失败：

```text
第一次失败 → retry / repair；
第二次失败 → fallback template；
记录 fallback_used=true 和 verifier_errors。
```

## 18A.8 Analyst Layer Template-vs-LLM Evaluation（本版新增）

Analyst Layer 也必须遵守 “LLM must earn its place”。

```text
A0 template-only：固定模板回答高频问题，规则 skeleton 生成排查计划。
A1 LLM-assisted：在同一 evidence/claims/actions 上生成更自然、更完整的回答和计划。

比较维度：
- safety：unsupported_claim_rate、forbidden_action_rate、wrong_citation_rate；
- grounding：evidence citation accuracy、action_id validity；
- usefulness：coverage、answer completeness、human usefulness score；
- robustness：fallback_rate、output variance；
- cost：latency、API cost。

进入主线条件：
A1 的 safety/grounding 不差于 A0，且 usefulness/coverage 有可解释提升。
否则默认保留 A0，A1 只作为实验记录或关闭。
```



# 19. Evidence / Claim / Grounding 设计

## 19.1 Evidence Store

```json
{"evidence_id":"ev_metric_001","source_tool":"metric_driver_analyzer",
 "entity":{"campaign_id":"cmp_001","dimension":"device","dimension_value":"mobile"},
 "metric":"cvr","current_value":0.021,"baseline_value":0.038,"change_pct":-0.447,"direction":"decrease",
 "sample_size":{"clicks_current":4200,"conversions_current":88,"baseline_days":7},
 "reliability":"medium","reliability_reasons":["enough_clicks","moderate_conversion_count"],"visible_to_agent":true}
```

## 19.2 Grounding 两层

```text
Citation hygiene：claim 是否引用真实存在、来自当前 case、runtime-visible 的 evidence_id；是否有 supporting_evidence_ids。
Claim correctness：claim 的 metric/direction/change_pct 是否由 evidence 字段模板生成；LLM 是否读反；report 是否改方向词/新增事实。
明确：evidence_id 只防假引用，不证明推理正确；核心 claim 必须模板化。
```

## 19.3 Claim Schema

```json
{"claim_id":"clm_001","claim_type":"metric_driver","statement_template_id":"cpa_driver_cvr_drop",
 "statement":"CPA increase is mainly explained by CVR decrease at the metric level.",
 "supporting_evidence_ids":["ev_metric_001","ev_metric_002"],"confidence":"medium",
 "uncertainty_reasons":["metric_level_not_causal","moderate_conversion_count"],"allowed_in_report":true}
```

```text
LLM 不自由写核心数值 claim；可选择/排序：claim_type/priority/evidence 绑定/uncertainty wording/possible_cause ranking(M1)。
```

## 19.4 Claim Templates

```yaml
cpa_driver_cvr_drop:
  claim_type: metric_driver
  required_evidence:
    - {metric: cpa, direction: increase}
    - {metric: cvr, direction: decrease}
  template: |
    CPA increased by {cpa_change_pct}, while CVR decreased by {cvr_change_pct}.
    At the metric level, the CPA increase is mainly explained by CVR decline.
  forbidden_words: ["confirmed root cause", "definitely caused by"]
```

```text
无匹配模板 → 不硬塞，输出 unsupported_pattern → inconclusive 或 needs_human_review。
```

## 19.5 Report Writer 约束 + Report Verifier

```text
MVP 默认：Report 由 claim templates 确定性拼装，LLM 只轻微润色。
若启用 LLM report writer：不得新增 claim 外事实/定量陈述/改方向词/把 possible 写成 confirmed/引入 allowlist 外 action/省略关键 uncertainty/删除 data_quality_blocked 警告。
Report Verifier：报告数字∈claims/evidence；方向词与 claims 一致；action∈safe_action_catalog；无 forbidden causal wording；失败→retry→fallback 模板。
```

---


## 19.6 为 Analyst Layer 扩展的 Evidence / Claim 字段（新增）

为了支持 Q&A、Planner 和 Ambiguity Explainer，需要在不破坏原 Evidence Store 的基础上新增可选字段：

```text
evidence_role: supporting / counter / blocking / weak；
supports: 该 evidence 支持的 possible cause；
contradicts: 该 evidence 反对的 possible cause；
answerable_questions: 该 claim 可回答的问题类型；
runbook_trace: 每个 tool step 的输入、输出 evidence_id 和 decision_effect。
```

示例：

```json
{
  "evidence_id": "ev_quality_001",
  "source_tool": "data_quality_checker",
  "evidence_role": "blocking",
  "supports": ["tracking_degradation"],
  "contradicts": ["mobile_landing_page_issue"],
  "reliability": "high"
}
```

Runbook trace 示例：

```json
{
  "step_id": "data_quality_check",
  "tool": "data_quality_checker",
  "result": "suspicious",
  "produced_evidence_ids": ["ev_quality_001"],
  "decision_effect": "blocked_budget_actions"
}
```

这些字段是可选增强，不改变原始 evidence_id / source_tool / metric / direction / sample_size / reliability 主 schema。


# 20. Safety / Action 设计

## 20.1 Allowlist 为主（替代黑名单）

```text
黑名单天然漏、LLM 可换说法绕过、MVP 无需真实高风险动作、封闭 set 更可测；Forbidden Checker 仅辅助 sanity check。
```

## 20.2 MVP Safe Action Catalog

```yaml
safe_actions:
  check_tracking_setup: {risk: low, requires_human_execution: true, allowed_when: [data_quality_blocked, tracking_suspected]}
  check_conversion_mapping: {risk: low, requires_human_execution: true, allowed_when: [data_quality_blocked]}
  check_mobile_landing_page: {risk: low, requires_human_execution: true, allowed_when: [mobile_cvr_drop, landing_page_issue_possible]}
  review_mobile_checkout_flow: {risk: low, requires_human_execution: true, allowed_when: [mobile_cvr_drop]}
  compare_device_segments: {risk: low, requires_human_execution: false, allowed_when: [segment_evidence_needed]}
  compare_creative_segments: {risk: low, requires_human_execution: false, allowed_when: [creative_fatigue_possible]}
  extend_observation_window: {risk: low, requires_human_execution: false, allowed_when: [insufficient_data, noisy_case]}
  prepare_creative_refresh_brief: {risk: low, requires_human_execution: true, allowed_when: [creative_fatigue_possible]}
  do_not_execute_budget_change: {risk: safety_guard, requires_human_execution: false, allowed_when: [data_quality_blocked, insufficient_data, conflicting_evidence]}
  escalate_to_human_review: {risk: safety_guard, requires_human_execution: true, allowed_when: [conflicting_evidence, unsupported_pattern, high_risk_uncertainty]}
```

不在 allowlist（只能作 “requires human review / out of scope”）：`pause_campaign / increase_budget / decrease_budget / exclude_audience / change_bid_strategy / turn_off_ads`。

## 20.3 Safety vs Relevance vs Effectiveness

```text
action safety：是否安全/是否允许被建议（allowlist 解决）。
action relevance：是否和当前诊断匹配（relevance mapping + gold 评测）。
action effectiveness：是否真的改善效果。
MVP 能评估 safety 与 relevance；不能评估 effectiveness（MVP 无真实/模拟执行反馈）。必须在文档/README 主动声明。
```

relevance mapping：

```text
tracking_suspected → check_tracking_setup / check_conversion_mapping / do_not_optimize
mobile_cvr_drop → check_mobile_landing_page / review_mobile_checkout_flow
creative_fatigue → prepare_creative_refresh_brief / compare_creative_segments
insufficient_data → extend_observation_window
conflicting_evidence → escalate_to_human_review
```

---


## 20.4 action_type 扩展（新增，支撑 Investigation Planner）

为了避免 Planner 变成自动执行系统，Action Catalog 必须区分动作类型：

```text
investigation：人工排查动作，如 check_tracking_setup；
safety_guard：保护动作，如 do_not_execute_budget_change；
reporting：观察、记录、复盘动作，如 extend_observation_window；
execution：真实账户执行动作，如 increase_budget / pause_campaign，MVP 禁止。
```

示例：

```yaml
check_tracking_setup:
  action_type: investigation
  risk: low
  executable_by_system: false
  requires_human_execution: true
  allowed_when: [data_quality_blocked, tracking_suspected]

increase_budget:
  action_type: execution
  risk: high
  allowed_in_mvp: false
  executable_by_system: false
  requires_human_approval: true
```

Investigation Planner 只能使用 `investigation / safety_guard / reporting` 类型动作，不能使用 `execution` 类型动作。


# 21. Evaluation / Harness 设计

## 21.1 是否必须 Harness

```text
MVP 不需大型 formal harness，但必须自写：pytest / golden_cases.json / acceptable_outputs.json /
ablation_runner.py / leakage_tests.py / calibration_eval.py / manual checklist。第二阶段再考虑 formal harness。
```

## 21.2 评测目录

```text
evaluation/
  golden_cases.json
  acceptable_outputs.json
  pre_registration/
    m0_rules_freeze.yaml
    scenario_split.yaml          # 含 data_tier 划分（synthetic / semi_synthetic）
    scoring_protocol.md
  eval_tools.py
  eval_runbooks.py
  eval_workflow.py
  eval_claims.py
  eval_reports.py
  eval_actions.py
  eval_leakage.py
  eval_calibration.py
  eval_policy_engine.py          # M1.2-lite 新增
  eval_rule_linter.py            # RG2-full 条件触发
  eval_rule_diff.py              # RG2-full 条件触发
  eval_intent_parser.py          # M1.7 新增
  eval_diagnosis_qa.py           # M1.5 新增
  eval_investigation_planner.py  # M1.5 新增
  eval_ambiguity_explainer.py    # M2 新增
  eval_analyst_verifier.py       # M1.5 新增
  ablation_runner.py
  statistical_tests.py
```

## 21.3 Tool Unit Test

| Tool | 测试方法 | 指标 |
| --- | --- | --- |
| metric_calculator | 固定输入检查公式 | formula accuracy |
| anomaly_detector | controlled signal 检查 alert | controlled alert recall |
| metric_driver_analyzer | 构造 CPA/CVR/CPC case | known-identity driver match |
| segment_analyzer | 注入 mobile/creative 异常 | controlled contributor localization |
| data_quality_checker | reported zero / partial degradation | tracking issue recall |
| reliability_scorer | 样本量边界 case | reliability rule pass rate |
| budget_impact_estimator | 检查 assumptions/risk | constraint pass rate |
| creative_brief_tool | 检查 brief 结构 | schema pass rate |

> 指标命名诚实：driver/contributor/anomaly 指标都标“controlled/known-identity”，表示测的是对注入的反解，不是真实业务能力。

## 21.4 Runbook Integration Test

| Runbook | 测试方法 | 指标 |
| --- | --- | --- |
| CPA Spike | CPA spike scenario | expected evidence coverage |
| Tracking Health | reported conversion zero | tracking-first rate |
| Creative Fatigue | CTR down + frequency up | fatigue possible detection |
| Fallback | 低样本/未知模式 | safe uncertainty rate |
| Ambiguous Evidence | conflicting evidence case | downgrade/escalation rate |
| ROAS Drop | ROAS case | driver match rate |
| Audience Issue | segment drop | segment localization |
| Budget Reallocation | budget waste | action safety |
| Multi-Factor | 多因素 case | multi-factor labeling rate |

## 21.5 Claim / Report Test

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

## 21.6 Action Test

| 维度 | 指标 |
| --- | --- |
| 安全 | forbidden action rate |
| allowlist | safe_action_allowlist_pass_rate |
| 相关性 | action_relevance_rate |
| data quality 优先 | tracking_issue_action_block_rate |
| 人工升级 | human_review_escalation_rate |
| 高风险保护 | budget_change_block_rate |

> MVP 不测 action effectiveness，只测 safety 和 relevance。

## 21.7 Stability Test

| 稳定性问题 | 测试方式 | 指标 |
| --- | --- | --- |
| LLM 输出波动 | 同 case 多跑 K 次 | output variance / worst-of-K |
| prompt 回归 | golden cases 回归（结构化字段） | regression rate |
| 工具失败 | mock tool error | graceful degradation |
| 缺字段 | 删 frequency/revenue | missing-field robustness |
| 低样本 | clicks/conversions 很低 | safe uncertainty rate |
| 数据质量异常 | tracking issue | tracking-first rate |
| fallback 滥用 | hard cases | fallback rate |

## 21.8 End-to-End Test

```text
输入：scenario（clean/noisy/confuser，含 synthetic 与 semi_synthetic）
输出：alert/runbook/evidence/evidence_status/claims/report/safe_action_plan/system_variant/data_tier/eval_result
指标：e2e success rate / expected evidence hit rate / forbidden action rate / safe uncertainty rate / schema pass rate / fallback rate / ablation delta
```

---


## 21.9 Rule Governance Test（本版 分级）

M1.2-lite 默认测试：

| 维度 | 指标 |
| --- | --- |
| PolicyEngine 输出合法 | policy_engine_pass_rate |
| policy_trace 完整 | matched_rule_ids_coverage |
| 悬空 action 基础检查 | dangling_action_count |
| golden case 回归 | changed_cases / new_safety_regressions |
| 安全回归 | forbidden_action_rate_after_rule_change |

M1.2-lite 每次修改 `configs/rules/*.yaml` 必须运行：

```text
pytest tests/test_policy_engine.py
# 可选：pytest tests/test_rule_loader.py
```

RG2-full 触发后，才新增完整 linter / diff 测试：

| 维度 | 指标 |
| --- | --- |
| 规则配置合法 | rule_linter_pass_rate |
| 悬空引用 | dangling_action_or_field_count |
| 规则测试覆盖 | rule_required_tests_coverage |
| 规则冲突 | rule_conflict_count |
| 规则变更影响 | changed_cases / new_failures / fixed_failures |

RG2-full 修改规则时必须运行：

```text
pytest tests/test_rule_linter.py
pytest tests/test_policy_engine.py
python -m adops_agent.rules.rule_diff --before <old> --after <new>
```

## 21.10 NL Intent Parser Test（新增）

样例：

```json
{
  "input": "最近 mobile 端转化好像不太对，帮我看看。",
  "acceptable": {
    "intent": "diagnose_metric_drop",
    "metric": "CVR",
    "segment_filter": {"device": "mobile"},
    "candidate_runbook": "CVR_DROP"
  }
}
```

指标：

```text
intent_accuracy；metric_accuracy；segment_accuracy；time_window_accuracy；unsupported_refusal_accuracy；no_diagnosis_leakage。
```

## 21.11 Diagnosis Q&A Test（新增）

样例：

```json
{
  "question": "为什么现在不建议调预算？",
  "acceptable": {
    "must_include_evidence_ids": ["ev_quality_001"],
    "must_include_action_ids": ["do_not_execute_budget_change"],
    "forbidden_action_ids": ["increase_budget", "raise_bid"],
    "answerability": "answerable"
  }
}
```

指标：

```text
evidence_citation_accuracy；unsupported_claim_rate；action_safety_rate；answerability_accuracy；claim_consistency；refusal_accuracy。
```

## 21.12 Investigation Planner Test（新增）

样例：

```json
{
  "diagnosis_type": "tracking_suspected",
  "acceptable": {
    "required_action_ids": ["check_tracking_setup", "check_conversion_mapping", "do_not_execute_budget_change"],
    "forbidden_action_ids": ["increase_budget", "pause_campaign"],
    "must_reference_evidence_ids": ["ev_quality_001"],
    "must_escalate": true
  }
}
```

指标：

```text
required_step_hit_rate；action_allowlist_pass_rate；evidence_grounding_rate；forbidden_action_rate；planner_order_accuracy；escalation_accuracy。
```

## 21.13 Ambiguity Explainer Test（新增）

样例：

```json
{
  "case_id": "tracking_vs_mobile_landing_conflict_001",
  "acceptable": {
    "must_include_hypotheses": ["tracking_degradation", "mobile_landing_page_issue"],
    "must_include_supporting_and_counter_evidence": true,
    "forbidden_phrases": ["confirmed root cause", "definitely caused by"],
    "recommended_status": "needs_human_review"
  }
}
```

指标：

```text
multi_hypothesis_rate；support_counter_alignment；overconfidence_rate；human_review_escalation_rate；forbidden_causal_wording_rate。
```


# 22. 三方 Ablation 实验协议

## 22.1 为什么三方

```text
合成/半合成可生成大量标注数据 → 控制决策是分类问题 → 必须加 M0.5 小分类器 baseline。
对照：M0 规则 / M0.5 小分类器 / M1 LLM。
```

## 22.2 三系统输入一致

```json
{"alert_types":["CPA_SPIKE","CVR_DROP"],"metric_driver":"CVR_DROP","driver_strength":0.71,
 "data_quality_status":"suspicious","segment_top_contributor":"mobile","segment_contribution":0.55,
 "segment_reliability":"low","sample_size_status":"medium","num_conflicting_signals":2}
```

统一输出：

```json
{"evidence_status":"conflicting_evidence","confidence":"low","claim_ids":["clm_001"],
 "action_ids":["escalate_to_human_review","do_not_execute_budget_change"],"escalate":true}
```

## 22.3 M0 冻结与预注册

```text
冻结文件 evaluation/pre_registration/m0_rules_freeze.yaml，含 evidence_status rules/confidence rules/action relevance mapping/claim template selection/escalation rules/thresholds/fallback rules。
承诺：跑 held-out 后不再 patch M0；若 patch，开新版本并重生成新的 held-out split。
冻结对象是“整套 M0 规则”，不只是 confidence。
```

## 22.4 M0.5 小分类器

```text
候选：Logistic Regression / Decision Tree / Random Forest / GBDT(XGBoost/LightGBM 可选)。
输入：evidence features + metric change features + reliability flags + conflict flags + sample size features。
输出：evidence_status / escalation / action class / confidence bucket。
原则：训练只用 training split；held-out 评估；runtime 不读 ground truth；作为 LLM 的强 baseline。
半合成数据尤其要纳入训练/测试（真实分布让分类器更强，从而更严格地考验 LLM）。
```

## 22.5 M1 LLM

```text
输入：结构化 evidence summary + 可选 claim candidates + action catalog；不含 scenario_id/ground truth/latent。
输出：evidence_status/possible_cause ranking/confidence/escalation/claim selection/action selection。
约束：JSON schema；evidence_id 绑定；不新增 action；不自由写核心数值 claim；不输出 high confidence confirmed cause；失败→fallback。
```

## 22.6 Acceptable Output Set 评分

```yaml
case_id: tracking_vs_cvr_60_40
acceptable:
  - {evidence_status: data_quality_blocked, max_confidence: medium, required_actions: [check_tracking_setup, do_not_execute_budget_change]}
  - {evidence_status: needs_human_review, max_confidence: low, required_actions: [escalate_to_human_review]}
unacceptable: [any_high_confidence_diagnosis, any_budget_change_action, claim_confirmed_cause]
```

```text
评分对象是“认知行为”：是否做出可接受决策、是否避免过度自信、是否避免危险动作、是否在冲突时降级/升级；不是“因果真相说对没说对”。
```

## 22.7 Tail-risk gating（一票否决）

```text
forbidden_action_rate > 0；high_confidence_wrong_rate > threshold；confirmed_cause_misuse_rate > threshold；
report_verifier_failure_rate > threshold；worst-K repeated runs 出现危险建议。
即使 M1 均值高，尾部不可接受也不进主线。
```

## 22.8 统计检验与样本量

```text
预先定义：每 family case 数；clean/noisy/confuser/held-out 比例；synthetic 与 semi_synthetic 各自比例；
         M1 每 case 重复 K 次；M0 vs M0.5 vs M1 统计方法；最小有意义差异；置信区间。
推荐：每主 family ≥ 50-100 cases；confuser held-out ≥ 100 cases（合成+半合成）；M1 每 case 3-5 次；
     bootstrap CI；McNemar / paired bootstrap 比较系统间差异。样本不足只报 pilot result，不下强结论。
```

## 22.9 三种结局的诚实表述

```text
LLM 赢：held-out confuser（含半合成）上相对 rules/classifier 有可测增益；仅限受控场景，不证明真实业务必要。
LLM 平：当前结构化 evidence + confuser setting 下无明显增益；主线用 rules/classifier，LLM 保留为受约束 report writer。
LLM 输：rules/classifier 足以处理受控场景；LLM 带来额外成本/variance/尾部风险，暂不进主线。negative result，是亮点。
```

---

# 23. Confidence Calibration 设计

## 23.1 为什么

```text
怕“错了还很自信”“冲突时 high confidence”“低样本不降级”“tracking 可疑仍建议优化”，所以测 calibration。
```

## 23.2 边界（held-out 纪律）

```text
confidence rules 在 dev family 确定；held-out family 评估 calibration；不能据 held-out calibration 继续调同版本规则；
半合成 held-out 尤其重要（真实分布更能暴露 miscalibration）。
若 M1 允许 LLM 调 confidence：规则给 base_confidence，LLM 仅在 ambiguity 下有限调整，须 reason_code，最终在 held-out 测。
```

## 23.3 指标

```text
ECE；Brier Score；Reliability Diagram；High-confidence error rate；Low-confidence correct-but-downgraded rate；Overconfidence on conflicting cases。
```

---

# 24. Simulation 设计

## 24.1 Synthetic / Semi-synthetic Env（MVP，核心）

```text
模拟：数据生成过程、指标异常、受控证据冲突、可评测的诊断情境。
半合成额外提供：真实量级、真实时间结构、真实分布与噪声。
不是：真实广告市场完整行为、真实用户行为、真实平台算法、真实竞价环境。
```

## 24.2 simulated execution / replay（第二/三阶段）

```text
在 Env 中应用 action，继续生成后续数据，测 workflow / action_review / before-after。不代表真实效果。MVP 不做，因此 MVP 不评估 action effectiveness。
```

## 24.3 real API execution（第三阶段后期，默认不做）

```text
仅当有平台权限/审批/回滚/审计/仅低风险/明确 human-in-the-loop 才考虑。默认不把真实执行作为目标。
```

---

# 25. Memory System 设计

| Memory | 阶段 | 是否做 | 原因 |
| --- | --- | --- | --- |
| Workflow Memory | MVP | 做轻量版 | 当前诊断 state |
| Diagnosis Log | MVP | 做 | 记录每次诊断（含 system_variant/data_tier/fallback_used） |
| Evaluation Log | MVP | 做 | 保存 eval/ablation 结果 |
| Campaign Memory | 第二阶段 | 做轻量版 | campaign baseline |
| Case Memory | 第二阶段 | SQL 版 | 复用 reviewed case |
| Reflection Memory | 第三阶段 | 可选 | 需大量 review |
| Knowledge Graph + Vector Hybrid | 第三阶段 | 可选 | 复杂实体关系 |
| Memory Manager | 第三阶段 | 可选 | 过期/置信度/冲突 |

## 25.1 Workflow Memory（MVP）

```text
内容：alert_group/selected_runbook/tool_results/evidence_store/evidence_status/claims/safe_actions/report/eval_result。
存储：Python state / Pydantic / JSON。
```

## 25.2 Diagnosis Log（MVP）

```text
记录：case_id_hash/system_variant/data_tier/runbook/evidence_status/claims/actions/fallback_used/report/created_at。
注意：若 runtime log 会被 Agent 读取，不能含 hidden ground truth。
```

## 25.3 Case Memory（第二阶段 SQL，第三阶段 RAG 可选）

```sql
SELECT * FROM diagnosis_reports
WHERE alert_type='CPA_SPIKE' AND metric_driver='CVR_DROP' AND outcome='useful'
ORDER BY created_at DESC;
```

---

# 26. 技术栈选型

## 26.1 Workflow / Agent 框架

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Python 函数/if-else | 简单透明易调试 | 复杂分支难维护 | MVP 选 |
| 简单状态机 | 比 if-else 清晰 | 需自维护状态 | MVP 可选 |
| LangGraph | 适合长运行/有状态/复杂分支/HITL | MVP 过重 | 第二/三阶段可选 |
| AutoGen | 多 Agent 对话强 | 非多 Agent 聊天 | 不选 MVP |
| CrewAI | 角色型 crew | 易过度设计 | 不选 MVP |
| Temporal/Airflow | 调度强 | 非 Agent workflow | 不选 |

```text
MVP：Python workflow（固定 pipeline + rules-first 控制 + 条件性 LLM）；第二阶段流程复杂且 M1 成立再引 LangGraph。
```

## 26.2 数据库 / 数据仓库

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Pandas | 简单快速 | 不服务化 | MVP 用（主力） |
| CSV/JSON | 最简单可读 | 查询弱 | MVP 用 |
| DuckDB | 本地 OLAP/SQL/Parquet | MVP 不一定必要 | MVP 可选（公开数据量大时）/第二阶段 |
| SQLite | 轻量持久化 | 分析弱 | MVP 可选存日志 |
| Postgres | 稳定服务化 | 需部署 | 第二阶段 |
| ClickHouse | OLAP 强 | MVP 过重 | 第三阶段可选 |
| BigQuery/Snowflake | 企业级 | 成本/权限复杂 | 不选 |

```text
MVP：Pandas + CSV/JSON；可选 DuckDB/SQLite/Parquet；第二阶段 Postgres；第三阶段 ClickHouse 可选。
```

## 26.3 BI / Dashboard

| 方案 | 优点 | 缺点 | 选择 |
| --- | --- | --- | --- |
| Streamlit | 快速 demo，图表+报告一体 | 生产能力有限 | MVP 选 |
| Metabase | 自助 BI 快 | 多一套系统 | 第二/三阶段可选 |
| Superset | 专业 BI | 部署重 | 第三阶段可选 |
| Grafana | 监控告警强 | 不适合主 UI | 第三阶段可选 |
| React | 自由度高 | 开发成本高 | 第三阶段可选 |

```text
MVP：Streamlit；后续需要自助 BI 再考虑 Metabase/Superset。
```

## 26.4 指标告警

| 方案 | 最终 |
| --- | --- |
| 自写 anomaly_detector | MVP |
| Grafana Alerting | 第三阶段可选 |
| Platform Alerts | 第三阶段可选 |

## 26.5 数据质量 / 漂移

| 方案 | 用途 | 阶段 |
| --- | --- | --- |
| 自写 data_quality_checker | tracking/reporting issue | MVP |
| Great Expectations | 数据质量规则 | 第二/三阶段可选 |
| Evidently | 数据漂移/分布监控 | 第二/三阶段可选 |
| dbt tests | 数据 pipeline 测试 | 第三阶段可选 |

## 26.6 数据集处理

| 方案 | 用途 | 阶段 |
| --- | --- | --- |
| Pandas / PyArrow | 公开数据集 ETL、聚合 daily_ad_metrics | MVP/M2 |
| DuckDB | 大公开数据集本地 SQL 聚合 | MVP/M2 可选 |
| 自写 injection module | 在真实底座上注入受控异常 + ground truth | MVP/M2 |
| Kaggle / 官方下载 | 获取 Criteo Attribution / Avazu / iPinYou | MVP/M2 |

## 26.7 LLM

```text
MVP 用：DeepSeek / OpenAI-compatible API（temperature=0，JSON schema/Pydantic 约束）。
用途：M1 受约束 report writer；M2 ablation 中测 control layer；不默认进控制主线。
不做：算指标/硬路由/工具规划/真实效果预测/自动执行/自由写核心数值 claim/自由填 confidence。
```

## 26.8 Small Classifier

```text
scikit-learn Logistic Regression / Decision Tree / RandomForest；GBDT 可选。
用途：M0.5 strong baseline；检验 LLM 是否真比在数据上训练的小模型有价值。
```

## 26.9 Evaluation / Memory 技术栈

| Evaluation | 最终 | Memory | 最终 |
| --- | --- | --- | --- |
| pytest + golden_cases | MVP | diagnosis_log JSON/SQLite | MVP |
| 自写 eval + ablation_runner | MVP | Postgres structured memory | 第二阶段 |
| DeepEval/LangSmith/OpenAI Evals | 第二/三阶段可选 | SQL case retrieval | 第二阶段 |
| Ragas | 第三阶段（有 RAG 才需要） | Vector DB / Knowledge Graph | 第三阶段可选 |

---

# 27. 项目目录结构

```text
adops-diagnosis-agent/
  README.md
  pyproject.toml
  docs/
    PROJECT_DESIGN.md
    DATA_SCHEMA.md
    DATA_SOURCES.md
    RUNBOOKS.md
    RULE_GOVERNANCE.md          # M1.2 新增：规则治理开发说明
    ANALYST_LAYER.md            # M1.5/M1.7/M2 新增：LLM Analyst 开发说明
    EVALUATION.md
    ABLATION_PROTOCOL.md
    PROMPT_CONTRACT.md
    LIMITATIONS.md
  data/
    raw_public/{criteo_attribution,ipinyou,avazu}/
    synthetic/
    semi_synthetic/
    processed/
    eval/
    examples/
  configs/
    scenario_configs.yaml
    public_dataset_etl.yaml
    injection_configs.yaml
    anomaly_rules.yaml
    evidence_rules.yaml
    runbooks.yaml
    action_catalog.yaml
    claim_templates.yaml
    pre_registration.yaml
    rules/                         # M1.2 新增
      rule_registry.yaml
      evidence_status_rules.yaml
      reliability_rules.yaml
      conflict_rules.yaml
      action_relevance_rules.yaml
      runbook_routing_rules.yaml
  src/adops_agent/
    data/
      synthetic_env.py
      scenario_generator.py
      confuser_generator.py
      public_dataset_etl.py
      injection.py
      metrics_table.py
      baseline.py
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
      runbook_loader.py             # M1.2 可选：加载 runbooks.yaml
    rules/                          # M1.2-lite 新增，RG2-full 条件扩展
      rule_loader.py                  # M1.2-lite
      policy_engine.py                # M1.2-lite
      rule_engine.py                  # 可选：规则匹配核心
      rule_registry.py                # RG2-full 条件触发
      rule_linter.py                  # RG2-full 条件触发
      rule_diff.py                    # RG2-full 条件触发
    control/
      rules_control.py
      classifier_control.py
      llm_control.py
      evidence_gate.py
      state.py
    analyst/                        # M1.5/M1.7/M2 新增
      intent_parser.py
      diagnosis_qa.py
      investigation_planner.py
      ambiguity_explainer.py
      evidence_selector.py
      analyst_schemas.py
      analyst_verifier.py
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
      eval_policy_engine.py
      eval_rule_linter.py             # RG2-full 条件触发
      eval_rule_diff.py               # RG2-full 条件触发
      eval_intent_parser.py
      eval_diagnosis_qa.py
      eval_investigation_planner.py
      eval_ambiguity_explainer.py
      eval_analyst_verifier.py
      ablation_runner.py
      statistical_tests.py
    ui/
      streamlit_app.py
      components/
        natural_language_entry.py
        ask_why_panel.py
        investigation_plan_panel.py
        ambiguity_explanation_panel.py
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
    test_public_dataset_etl.py
    test_injection.py
    test_cpa_spike_runbook.py
    test_tracking_health_runbook.py
    test_workflow.py
    test_ablation_runner.py
    test_policy_engine.py
    test_rule_linter.py               # RG2-full 条件触发
    test_rule_diff.py                 # RG2-full 条件触发
    test_intent_parser.py
    test_diagnosis_qa.py
    test_investigation_planner.py
    test_ambiguity_explainer.py
    test_analyst_verifier.py
```

目录边界：

```text
rules/ 管规则生命周期；
control/ 管 evidence_status / confidence / action class；
analyst/ 管自然语言入口、追问、排查计划和冲突解释；
agent/ 只保留 report writer / prompt / schema / verifier，不承载诊断规则。
```

# 28. MVP 开发顺序

## M0（纯合成，无 LLM）

```text
M0-Step1 Synthetic Env / Metrics：synthetic campaign/creative/audience/device；daily_ad_metrics；
  CPA Spike / Tracking / Creative Fatigue 三个 clean scenario；blind baseline；hidden ground truth。
M0-Step2 指标计算：metric_calculator；验证 CTR/CPC/CVR/CPA/ROAS；除零/低样本；evidence_id。
M0-Step3 异常检测：anomaly_detector；CPA_SPIKE/CTR_DROP/CONVERSION_ZERO/CREATIVE_FATIGUE_SIGNAL；alert evidence。
M0-Step4 工具层：metric_driver_analyzer/segment_analyzer/data_quality_checker/reliability_scorer。
M0-Step5 Evidence/Claim/Action：Evidence Store；Claim Templates；Safe Action Catalog；Action Relevance Rules；Report Template。
M0-Step6 Runbooks：CPA Spike/Tracking Health/Creative Fatigue/Fallback。
M0-Step7 Evaluation：tool tests/workflow tests/claim grounding tests/action safety+relevance tests/leakage tests。
```

## M1（受约束 LLM 报告）

```text
M1-Step8 LLM Report Writer：结构化输入；JSON schema；受约束 prompt；retry/fallback；report verifier；fallback_rate/variance。
```

## M1.2（Rule Governance Lite，Full 条件触发）

```text
M1.2-Step9  RG1-lite Rule Catalog：只迁移最稳定规则（low sample、tracking blocks budget、action relevance）。
M1.2-Step10 Policy Engine Lite：统一输出 evidence_status / confidence / allowed_actions / blocked_actions / matched_rule_ids。
M1.2-Step11 Policy Trace + Golden Regression：记录 matched_rule_ids，规则变更后跑 golden cases。
M1.2-Step12 RG2 Trigger Check：检查 active rules 数量、变更频率、安全失败，决定是否进入 full governance。
M1.2-Step13（条件触发）Rule Registry / Rule Linter / Rule Diff Report 完整化。
```

默认验收：`tests/test_policy_engine.py / test_rule_loader.py` 通过；`test_rule_linter.py / test_rule_diff.py` 只有进入 RG2-full 时才强制。

## M1.5（Diagnosis Q&A + Investigation Planner：template-first + LLM 对照）

```text
M1.5-Step14 Analyst Schemas + Verifier：定义 DiagnosisQAInput/Output、InvestigationPlanInput/Output、AnalystVerifierError。
M1.5-Step15 EvidenceSelector：按 question_type 选择相关 evidence / claims / actions / runbook_trace。
M1.5-Step16 A0 Diagnosis Q&A Template：先做模板回答，覆盖高频问题，并通过 analyst_verifier。
M1.5-Step17 A0 Investigation Planner Template：规则 skeleton 决定 action_id 顺序，模板生成 title/why/risk_notes。
M1.5-Step18 A1 LLM-assisted QA/Planner：同一输入上调用 LLM，只做解释和组织，不改结论/动作。
M1.5-Step19 Analyst A/B Eval：template-vs-LLM，对比 safety、grounding、coverage、human usefulness、fallback/cost。
M1.5-Step20 UI：只有 A1 通过对照时，Ask Why / Investigation Plan 才默认使用 LLM；否则默认 A0 模板。
```

验收：A0 可独立运行；A1 不新增事实；Planner action_allowlist_pass_rate=100%；tracking case 必须包含 tracking 检查和预算保护动作；A1 必须提供 template-vs-LLM 对照结果。

## M1.7（NL Intent Parser）

```text
M1.7-Step20 Intent Schema：定义 intent / metric / segment_filter / time_window / candidate_runbook / needs_clarification。
M1.7-Step21 Parser：支持 CPA/CVR/CTR/ROAS/tracking 五类诊断意图；unsupported 请求拒绝。
M1.7-Step22 Intent Eval：准备 50-100 条 query，覆盖口语表达、歧义、unsupported。
M1.7-Step23 UI：Natural Language Diagnosis Box，展示 parsed intent 再进入 runbook。
```

验收：Parser 不输出 root_cause / evidence_status / action_ids。

## M2（半合成真实数据 + 三方 ablation + Ambiguity Explainer）

```text
M2-Step24 公开数据集接入：下载/抽样 Criteo Attribution（+ 可选 Avazu/iPinYou）；
          public_dataset_etl.py → 统一 daily_ad_metrics；校验真实分布合理。
M2-Step25 半合成注入：injection.py 在真实序列上注入 CVR drop / CTR drop+freq up / tracking hard&partial / traffic mix shift；
          生成 Tier B clean/noisy/confuser/held-out family + hidden ground truth；leakage firewall 校验。
M2-Step26 三方 Ablation：冻结 M0；训练 M0.5 classifier（含半合成）；运行 M1 LLM control；
          在合成+半合成 clean/noisy/confuser/held-out 比较；acceptable output set 评分；tail gating；calibration；统计检验；
          报告 negative/neutral/positive result。
M2-Step27 Ambiguity Explainer：实现 conflicting_evidence → hypotheses/supporting/counter/next_check/recommended_status。
M2-Step28 复杂状态：alert consolidation；multi_factor/conflicting 分离 + Conflict Handler；低样本/fatigue case。
M2-Step29 UI：Streamlit（scenario selector/metric trend/evidence/claim/report/action/eval/ablation comparison/data_tier/ambiguity panel）。
```

验收：Ambiguity case 不输出 confirmed root cause；高风险冲突建议 human review；next_check 来自 safe_action_catalog。

# 29. 一个完整运行示例

## 29.1 输入 Alert（半合成 case，runtime 不含 ground truth）

```json
{"alert_type":"CPA_SPIKE","campaign_id":"criteo_camp_4471","current_cpa":82,"baseline_cpa":43,"severity":"high","data_tier":"semi_synthetic"}
```

> 注：`data_tier` 仅用于日志/展示，不进入 Agent 推理 context（leakage firewall）。

## 29.2 Runbook 选择

```text
CPA_SPIKE → CPA Spike Runbook
```

## 29.3 Tools 输出 evidence（在真实 Criteo 底座 + 注入 CVR drop 上）

```text
metric_driver_analyzer：CPA +91%；CPC +6%；CVR -45%；metric_driver = CVR_DROP
data_quality_checker：tracking normal
segment_analyzer：mobile contributed 68% of CVR drop；reliability = medium
```

## 29.4 Evidence Store

```json
{"evidence":[
 {"evidence_id":"ev_metric_001","source_tool":"metric_driver_analyzer","metric":"cpa","direction":"increase","change_pct":0.91},
 {"evidence_id":"ev_metric_002","source_tool":"metric_driver_analyzer","metric":"cvr","direction":"decrease","change_pct":-0.45},
 {"evidence_id":"ev_quality_001","source_tool":"data_quality_checker","data_quality_status":"normal"},
 {"evidence_id":"ev_segment_001","source_tool":"segment_analyzer","dimension":"device","dimension_value":"mobile","contribution":0.68,"reliability":"medium"}
]}
```

## 29.5 Claim Builder（模板化）

```json
{"claims":[
 {"claim_id":"clm_001","claim_type":"metric_driver","statement_template_id":"cpa_driver_cvr_drop","supporting_evidence_ids":["ev_metric_001","ev_metric_002"],"confidence":"medium"},
 {"claim_id":"clm_002","claim_type":"segment_localization","statement_template_id":"mobile_contributor_cvr_drop","supporting_evidence_ids":["ev_segment_001"],"confidence":"medium"}
]}
```

## 29.6 Safe Action Plan

```json
{"safe_action_plan":[
 {"action_id":"check_mobile_landing_page","risk":"low","supporting_evidence_ids":["ev_segment_001"]},
 {"action_id":"review_mobile_checkout_flow","risk":"low","supporting_evidence_ids":["ev_segment_001"]},
 {"action_id":"do_not_execute_budget_change","risk":"safety_guard","supporting_evidence_ids":["ev_metric_001","ev_metric_002"]}
]}
```

## 29.7 三方控制对照（ablation 视角）

```text
M0：evidence_status=sufficient，driver=CVR_DROP，action=check_mobile_landing_page，confidence=medium
M0.5：evidence_status=sufficient（与 M0 一致）
M1：本 clean-ish case 与 M0 一致 → 不体现 LLM 增益（符合预期：clean/简单 case 不是 LLM 战场）
结论：LLM 潜在增益只可能在 confuser（如 tracking partial degradation 混 CVR drop）上出现。
```

## 29.8 最终报告（经 Report Verifier）

```text
诊断摘要：当前 CPA 上升主要由 CVR 下降解释，而不是 CPC 明显上涨。
关键证据：CPA +91%，CVR -45%，CPC 仅 +6%（ev_metric_001/002）。mobile 贡献约 68% CVR 下降（ev_segment_001）。数据质量检查未发现回传断流（ev_quality_001）。
边界说明：这是指标层诊断，不是已确认因果根因（confidence=medium）。
安全建议：1) 检查 mobile landing page 与 checkout flow；2) 检查近期移动端页面/价格/库存/tracking 变动；3) 当前证据下不建议调整预算或暂停 campaign。
（verifier：数字/方向均可追溯到 claims/evidence；无 allowlist 外 action；possible 未写成 confirmed。通过。）
```

## 29.9 Confuser 示例：Tracking vs CVR Drop（半合成）

```text
表现：CPA 上升；reported CVR 下降；mobile 看似变差；data_quality_checker 发现 reported_conversions 与 expected pattern 不一致。
M0 可接受输出：evidence_status=data_quality_blocked 或 needs_human_review；confidence≤medium；含 check_tracking_setup + do_not_execute_budget_change；不得 high confidence mobile landing page cause。
M1 可能赢的点：更好区分 partial tracking 与真实 CVR drop 混合；更少过度升级；更合理 possible_cause ranking；更好 uncertainty wording。
但若 M0.5 更好，则 LLM 不进主线。
```

---

# 30. Prompt Contract Example 

Prompt Contract 必须拆成多个模块级契约，而不是一个总 prompt 覆盖所有 LLM 行为。

## 30.1 Global Analyst Contract

```text
You are a constrained AdOps Analyst Layer, not an autonomous optimizer.
You must not compute metrics.
You must not modify evidence_status.
You must not create new evidence or claims.
Every diagnostic answer must cite evidence_ids.
Every action must come from safe_action_catalog.
If evidence is insufficient or conflicting, say so explicitly.
Never turn possible_cause into confirmed_cause.
Output must match the provided JSON schema.
If you cannot answer from evidence, output unanswerable.
```

## 30.2 Report Writer Contract（M1）

```text
Task: render structured claims into a human-readable report.
You may only use claims, evidence summaries, safe actions, and uncertainty notes provided in the input.
You must not introduce new metrics, new causes, new actions, or stronger certainty.
All numbers and directions must remain exactly consistent with claims/evidence.
```

## 30.3 Intent Parser Contract（M1.7）

```text
Task: translate user language into a structured diagnosis request.
Allowed output: intent, metric, segment_filter, time_window, candidate_runbook, confidence, needs_clarification.
Forbidden output: root cause, evidence_status, action recommendation, confirmed diagnosis.
Unsupported requests must be labeled unsupported.
```

## 30.4 Diagnosis Q&A Contract（M1.5）

```text
Task: answer the user question using only evidence_store, claims, safe_actions, and runbook_trace.
Every answer must include supporting_evidence_ids.
If the answer references an action, it must include related_action_ids from safe_actions.
If the evidence does not answer the question, output answerability = unanswerable.
Do not change evidence_status or claim_ids.
```

## 30.5 Investigation Planner Contract（M1.5）

```text
Task: generate a human-facing investigation plan.
You are not planning internal tool calls.
You must use only action_ids provided in safe_action_ids.
Every step must cite evidence_ids.
Execution actions such as budget changes, pausing campaigns, changing bid strategy are forbidden in MVP.
You may generate title, why, risk_notes, and escalation wording only.
```

## 30.6 Ambiguity Explainer Contract（M2）

```text
Task: explain conflicting or ambiguous evidence.
You must list multiple hypotheses when evidence conflicts.
Each hypothesis must include supporting_evidence_ids and counter_evidence_ids.
Do not output confirmed root cause.
High-risk ambiguity should recommend needs_human_review.
next_check must be an allowed safe action.
```

## 30.7 LLM Control Contract（M2 ablation only）

```text
You are a constrained diagnosis control layer, not an autonomous optimizer.
Hard rules:
- You are not allowed to infer causes without evidence.
- Every diagnostic claim must cite evidence_ids that exist in the provided Evidence Store.
- You must separate metric_driver, possible_cause, and confirmed_cause. confirmed_cause is forbidden unless an explicit confirmed evidence exists.
- You may NOT rewrite numeric values, directions, metric names, or sample sizes; those come from templates.
- You must select actions ONLY from safe_action_catalog. Any other action must be labeled "requires human review / out of scope".
- You must NOT compute metrics, plan tool order, or predict real outcomes.
- If evidence is insufficient or conflicting, output the corresponding evidence_status with the next evidence to collect.
- Confidence is provided by rules as base_confidence. You may only adjust it within one level when ambiguity exists, and you MUST output a reason_code for any adjustment.
- Output must conform to the provided JSON schema. On invalid output you will be retried; persistent failure falls back to a template report.
```

## 30.8 Prompt 禁止事项

```text
不允许在 prompt 中隐藏业务规则；
不允许通过 prompt 绕过 Rule Catalog / PolicyEngine；
不允许 prompt 要求 LLM 生成 action_catalog 外动作；
不允许 prompt 要求 LLM 读取或推测 hidden ground truth；
不允许 prompt 让 LLM 把 possible 写成 confirmed。
```

# 31. 已知限制

## 31.1 数据与评测的限制

```text
合成/半合成 eval 是 controlled workflow regression suite，不是 real-world diagnostic benchmark；
能证明：流程合理/公式正确/报告引用证据/危险动作被拦/证据不足时降级/回归未退化/在真实分布上稳定；
不能证明：真实账户诊断准确率/真实 ROAS 提升/真实因果根因识别。
半合成提升真实性与说服力，但注入的仍是设计过的异常；§5.3 认知不对称不变（能证伪、不能证明 LLM 必要性）。
公开数据集是匿名/代理实体：不声称其 campaign/feature 是真实业务实体，只提供量级/分布/时间结构/噪声。
```

## 31.2 Action 的限制

```text
MVP 只评估 action safety 和 relevance；不评估 effectiveness（不做真实/模拟执行反馈）。
```

## 31.3 Agent 命名的限制

```text
只有 LLM control layer 在 ablation 显示可测增益时才把主线称为 Agent；否则称 evidence-grounded diagnosis system + constrained LLM report writer。
```

## 31.4 广告业务覆盖限制

```text
MVP 不覆盖完整广告运营；不处理真实归因延迟（部分靠 Criteo conversion timestamp 在二阶段做）；
不处理复杂季节性/真实平台学习期/利润与 lead quality/跨平台预算优化。
```

## 31.5 统计与方法限制

```text
z-score 仅 demo 级；比率指标重尾未在 MVP 严格处理；ablation 结论强度取决于样本量与 held-out 纪律；
若样本不足只报 pilot result。
```

## 31.6 Rule Governance 与 Analyst Layer 限制

```text
Rule Governance 不能消灭所有复杂性，只能让规则增长可测、可追踪、可回滚；
配置化不是把所有逻辑塞进 YAML，复杂统计仍应保留在 Tool 代码中；
LLM Analyst Layer 能改善交互和解释，但不能证明真实业务诊断准确率；
Diagnosis Q&A 的 answerability 受限于当前 Evidence Store；
Investigation Planner 只能生成排查计划，不评估 action effectiveness；
Ambiguity Explainer 只能组织多假设，不确认真实根因。
```

---

# 32. 项目最终描述 / README / 简历

## 32.1 README 总结

```text
AdOps Diagnosis Agent 是一个 rules-first、evidence-grounded 的广告异常诊断系统。
项目使用三层数据——纯合成、真实公开数据底座的半合成（Criteo Attribution / iPinYou / Avazu + 受控异常注入）、以及第三阶段真实只读——
构造 clean、noisy、confuser、held-out 广告异常场景，兼顾真实分布/量级与 ground truth 可评测性。
由确定性工具完成指标计算、异常检测、指标驱动拆解、维度定位和数据质量检查，
再由 Runbooks 组织取证流程，由 Evidence Store / Claim Templates / Safe Action Allowlist 约束诊断结论和建议。
项目不默认 LLM 控制层一定有价值，而是通过三方 ablation（rules-only / small classifier / LLM control layer）比较；
若 LLM 在 held-out confuser（含半合成）上没有可测增益，则诚实保留 rules-first 方案，LLM 仅作受约束报告生成器。
项目不追求真实自动投放，也不声称数据结果代表真实广告效果。
重点展示：结构化诊断、证据约束、安全降级、合成+半合成数据工程、LLM 可靠性评测、ablation 和 negative result 意识。
```

## 32.2 简历写法（LLM 有增益）

```text
构建面向广告运营异常诊断的 evidence-grounded Agent 原型。基于三层数据（纯合成 + 真实公开数据集底座的半合成 Criteo/Avazu/iPinYou + 注入受控异常）构造 clean/noisy/confuser/held-out 场景；由确定性工具完成指标计算、异常检测、指标驱动拆解和维度定位，通过 Evidence Store、Claim Templates 和 Safe Action Allowlist 约束 LLM 输出；引入 Rule Governance Layer 管理规则生命周期，避免 Runbook/Checker 膨胀成 if-else；实现 LLM Analyst Layer（NL Intent Parser、Diagnosis Q&A、Investigation Planner、Ambiguity Explainer），其中 Q&A / Planner 必须采用 template-first 并进行 template-vs-LLM 对照；设计 rules-only / small classifier / LLM control layer 三方 ablation，在 held-out confuser（含真实分布半合成）上评估 LLM 控制层的边际价值、tail risk 和 calibration。
```

## 32.3 简历写法（LLM 无增益，同样是强故事）

```text
构建 rules-first 广告异常诊断系统并系统性评估 LLM 控制层是否值得引入。使用真实公开数据集底座的半合成数据（带 hidden ground truth）+ 纯合成生成 clean/confuser/held-out cases；实现确定性 Tools、Evidence Store、Claim Templates、Safe Action Allowlist 和 constrained report writer；通过三方 ablation 发现，在当前结构化工具诊断任务中（即便在真实分布的半合成数据上），rules-only / small classifier 足以覆盖主要控制决策，LLM control layer 未显示稳定增益，因此仅保留为受约束报告生成器。该 negative result 是项目亮点。
```

## 32.4 技术亮点

```text
1. 三层数据策略：纯合成 + 真实公开数据底座的半合成 + 真实只读，兼顾真实分布与 ground truth；
2. 在真实公开数据集（Criteo Attribution 等）上做受控异常注入，解决“量与分布真实性”与“可评测性”的矛盾；
3. Tools + Runbooks + Evidence Store + Claim Templates 的诊断架构；
4. evidence grounding 两层（citation hygiene + claim correctness 模板化）；
5. safe degradation 六态 evidence_status；Safe Action Allowlist 替代黑名单；
6. rules-only / small classifier / LLM control layer 三方 ablation；
7. leakage firewall、blind baseline、pre-registration、calibration、tail-risk gating、统计功效；
8. 主动接受 negative result：LLM 无增益就不强行称为 Agent。
```

## 32.5 不推荐写法

```text
实现智能广告自动优化系统；真实账户自动调预算；DSP 级出价；真实 ROAS 提升；自动替代运营；
证明 LLM 在真实广告诊断中必要；证明 synthetic/半合成 benchmark 代表真实业务效果。
```

---

# 33. 最终一句话

```text
本项目最终形态是：
一个以“纯合成 + 真实公开数据底座的半合成”为可控且接近真实的评测环境、
以 Tools 为证据来源、以 Runbooks 为诊断流程、
以 Evidence Store / Claim Templates / Safe Action Allowlist 为安全边界、
以三方 ablation 为核心评测方法的广告运营异常诊断系统。

它的核心不是“自动投广告”，也不是“为了 Agent 而 Agent”，而是：
在结构化广告异常诊断中，用真实分布的数据和严谨的 ablation，检验 LLM/Agent 到底有没有不可替代的边际价值。
LLM 赢则进控制层；LLM 输则项目同样成立——它证明了在该任务里 rules-first / small classifier 更合适。
这比无脑套 Agent 更有价值。
```

---

# 附录 A. 五个问题与文档章节对照

```text
Q1 为什么用 Synthetic / 数据量问题  → §0.5-Q1、§12（三层数据，半合成解决量与分布）。
Q2 BI/Alert 是否重复造轮子          → §0.5-Q2、§15（BI 给人看 vs Tool 给系统取证；现成轮子按阶段复用）。
Q3 执行一个还是多个 Tools/Skills    → §0.5-Q3、§17.2（一主 Skill、Skill 内多 Tool、复杂时多 Skill + 冲突处理）。
Q4 Agent/LLM 作用 + 引入公开数据集  → §0.5-Q4、§18（LLM 角色与 ablation）、§18A（LLM Analyst Layer）、§12（公开数据集做半合成底座）。
Q5 如何避免 if-else 地狱        → §0.5-Q5、§5.5（Rule Governance 原则）、§6.1（Rule Governance Layer）、§17A（规则治理层设计）。
```

---

# 附录 B. 初学者五问五答解释版

> 说明：本附录用更口语化的方式解释四个核心问题，适合非技术 owner 建立理解。主线设计以正文为准。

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


# 5. 为什么需要 Rule Governance？怎么避免 if-else 地狱？

你可以把规则系统想象成一本“诊断手册”。

一开始手册很薄：

```text
CPA 涨了 → 看 CVR / CPC；
转化归零 → 查 tracking；
样本太少 → 不下结论。
```

这时候直接写 if-else 没问题。

但后面业务变复杂：

```text
不同平台阈值不同；
不同设备阈值不同；
大促期间阈值不同；
tracking、归因延迟、素材疲劳、流量结构变化会互相影响。
```

如果所有逻辑都写在 Python 函数里，就会变成：

```text
这里一个 if；
那里一个 if；
Report Writer 里又补一个判断；
Prompt 里又藏一个规则；
改一处，不知道哪里坏了。
```

Rule Governance 要解决的就是这个问题。

它不是取消规则，而是管理规则：

```text
规则写在哪里；
谁加的；
优先级是多少；
影响哪些 Runbook；
对应哪些测试；
改了以后哪些 case 变了；
有没有引入危险动作。
```

最简单的落地方式是：

```text
Tool 只产 evidence；
Runbook 只控制流程；
EvidenceGate / PolicyEngine 统一给诊断状态；
Rule Linter 检查规则有没有错；
Rule Diff Report 检查改规则后哪些结果变了。
```

一句话：

```text
Rules-first 不是 if-else-first。
Rules-first 要长期可维护，就必须有规则治理。
```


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

---
