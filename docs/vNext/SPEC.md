# SPEC.md — AdOps Report-to-Insight Workbench vNext

> 本文件是下一阶段开发的权威规格。它不替代当前已完成项目的历史文档，而是在现有 `AdOps Diagnosis Agent` 基础上定义下一阶段二次开发方向。
>
> 核心变化：从“重新计算广告平台已有指标”收缩为“导入报表/公开文本数据 → 诊断分诊 → 触发评论/文案/关键词洞察 → 生成 Review Pack / Creative Brief”。

---

## 0. 项目当前基础

当前项目已经完成：

```text
M0 Rules-only Core MVP
M1 Controlled LLM Report Writer
M1.2 RG1-lite Rule Governance
M1.5 Diagnosis Q&A / Planner
M1.7 NL Intent Parser
M2 Semi-synthetic / Classifier / Ablation / Ambiguity
Track A/B/C closeout and polish
T047.5 real DeepSeek controlled smoke
T057 GitHub release pre-check
```

当前能力必须保留：

```text
- rules-first 诊断内核
- metric_calculator / baseline / anomaly_detector 等 deterministic tools
- CPA Spike / Tracking Health / Fallback runbooks
- EvidenceStore / ClaimBuilder / SafeActionAllowlist / ReportVerifier / EvidenceGate
- Diagnosis Log JSONL
- Static HTML Review Preview
- Controlled LLM Report Writer
- Optional DeepSeek adapter, default-off
- 839 passed / 6 skipped 当前回归基线
```

当前不变量：

```text
- LLM 不进入诊断 mainline
- LLM 不改变 evidence_status / evidence / claims / safe_actions
- 不接真实广告平台写 API
- 不执行预算、出价、暂停广告等动作
- 不声称生产可用、真实广告收益提升、真实诊断准确率
```

---

## 1. 下一阶段项目名称与定位

### 1.1 推荐名称

```text
AdOps Report-to-Insight Workbench
广告运营报表导入与洞察编排工作台
```

也可以在简历中表述为：

```text
AdOps Diagnosis-to-Insight Agent
广告异常诊断到创意洞察 Agent
```

### 1.2 一句话定位

```text
这是一个面向广告运营分析场景的 workflow agent 原型：
支持导入平台广告报表、原始广告指标、搜索词报表、用户评论和广告文案，
先用 deterministic adapter / runbook / trigger router 做结构化审查和分诊，
再在合适场景下调用 LLM analyzer 分析评论、关键词和广告文案，
最终生成 evidence-grounded Review Pack 与 Creative Brief。
```

### 1.3 本项目不是

```text
- Google Ads / Meta Ads 替代品
- DSP / 自动竞价系统
- 自动投放优化系统
- 真实广告 API 写操作系统
- 直接证明 CPA / ROAS 改善的系统
- 纯 prompt / 纯 skill 项目
- 大模型安全评测框架
```

### 1.4 本项目是

```text
- 报表导入与统一结构化工具
- 诊断分诊 workflow
- LLM 文本洞察编排系统
- 评论/文案/关键词分析的业务 Agent 原型
- 安全边界明确的 decision-support copilot
- 可回归测试的广告运营分析工具包
```

---

## 2. 核心问题与设计回答

### Q1. 为什么不继续只做指标诊断？

成熟广告平台和 BI 已经能提供大量指标、告警和推荐。个人项目继续复刻平台指标计算，会被质疑“为什么不直接用现有报表”。下一阶段的价值不在重复算所有指标，而在：

```text
- 导入不同来源报表后统一结构化；
- 审查平台建议是否高风险；
- 判断哪些诊断结果应该触发评论/文案/关键词洞察；
- 在 CVR/CTR/搜索词问题场景下使用 LLM 做文本语义分析；
- 生成人类可读、可复现、受限边界的 Review Pack / Creative Brief。
```

### Q2. 为什么不只写一个 Skill？

如果目标只是“已有报表 → 写日报”，Skill 足够。但 Skill 不稳定保障：

```text
- 字段结构化
- action allowlist
- tracking risk 阻断
- low sample 降级
- output schema
- evidence_text 引用
- regression tests
```

因此下一阶段采用：

```text
Skill / LLM analyzer 负责语义分析和报告表达；
deterministic adapters / routers / verifiers 负责输入结构、触发条件、安全边界和回归测试。
```

### Q3. 什么才叫 Agent？

本项目不把所有模块都叫 Agent。

```text
Adapter：不用 LLM，负责导入和字段映射。
Tool：不用 LLM，负责计算、校验、审查。
Runbook：不用 LLM，负责固定流程。
Router：不用 LLM，负责触发判断。
Analyzer：可用 LLM，负责单一语义分析能力。
Generator：可用 LLM，负责生成 Creative Brief / report。
Agent：使用多个 tools/analyzers，有状态或条件编排职责。
```

第一版真正可称为 Agent 的模块只有：

```text
InsightOrchestratorAgent
```

它负责读取 `DiagnosisResult / ReviewCase + SourcePackets`，调用 `InsightTriggerRouter`，再按 `TriggerPlan` 调用评论/文案/关键词 analyzer，最后合成 `ReviewPack`。

---

## 3. 总体架构

### 3.1 核心数据流

```text
User Inputs
├ A. Raw metrics CSV
├ B. Platform performance report CSV
├ C. Search term report / query dataset
├ D. Review / comment dataset
└ E. Ad copy / creative text dataset
        ↓
Input Type Selector
        ↓
Source Adapters（deterministic，不叫 Agent）
├ RawMetricsAdapter
├ PlatformReportAdapter
├ SearchTermAdapter
├ ReviewAdapter
└ CreativeTextAdapter
        ↓
Source Packets
├ PerformancePacket
├ SearchTermPacket
├ ReviewPacket
└ CreativePacket
        ↓
Case Builder / Review Core
├ Raw metrics → existing M0 workflow → DiagnosisResult
├ Platform report → ImportedReportReviewRunbook → DiagnosisResult
├ Search term report → KeywordReviewCase
├ Review dataset → StandaloneFeedbackCase
└ Creative text dataset → StandaloneCreativeCase
        ↓
Insight Trigger Router（deterministic）
        ↓
TriggerPlan
├ blocked: tracking_risk / low_sample / missing required data
├ trigger: comment_insight
├ trigger: ad_copy_analysis
├ trigger: keyword_intent
└ trigger: safe_action_review
        ↓
LLM Analyzers / Generators
├ CommentInsightAnalyzer
├ AdCopyMessageAnalyzer
├ KeywordIntentAnalyzer
└ CreativeBriefGenerator
        ↓
ReviewPack
├ diagnosis_summary
├ trigger_reason
├ insight_cards
├ creative_brief
├ safe_actions
└ caveats
```

### 3.2 为什么不能所有输入都变成 DiagnosisPacket

错误设计：

```text
所有输入 → DiagnosisPacket → Trigger
```

问题：评论、广告文案、搜索词并不是诊断结果，它们是 source data。正确边界：

```text
SourcePacket = 输入被规范化后的结构；
DiagnosisResult / ReviewCase = 审查或诊断后的结果；
TriggerPlan = 后续调用计划；
InsightResult = LLM analyzer 输出；
ReviewPack = 最终交付物。
```

### 3.3 分层架构

#### Layer 1 — Input Layer

输入来源：

```text
Raw metrics CSV
Platform performance report CSV
Search term report / public query dataset
Review / comment dataset
Ad copy / creative text dataset
```

用户必须显式选择 input type，第一版不做自动 LLM 猜测。

#### Layer 2 — Source Adapter Layer

作用：将不同输入转为统一 SourcePacket。

边界：

```text
不使用 LLM；
不做业务诊断；
不生成 safe actions；
不触发 analyzer；
只做字段映射、类型转换、缺字段检查和来源 metadata。
```

#### Layer 3 — Source Packet Layer

四类标准 packet：

```text
PerformancePacket：广告表现指标或平台报表字段。
SearchTermPacket：query + optional spend/click/conversion 字段。
ReviewPacket：review_text + rating + product/category。
CreativePacket：ad_text + channel/product/category/dimensions。
```

#### Layer 4 — Review Core / Diagnosis Core

Raw metrics 继续走现有 M0 workflow。Platform report 走 ImportedReportReviewRunbook。Search/Review/Creative 可 standalone 生成 ReviewCase。

#### Layer 5 — Insight Trigger Router

deterministic router，读取 `DiagnosisResult / ReviewCase + available packets`，输出 `TriggerPlan`。

#### Layer 6 — LLM Analyzer Layer

LLM 只出现在：

```text
CommentInsightAnalyzer
AdCopyMessageAnalyzer
KeywordIntentAnalyzer
CreativeBriefGenerator
```

LLM 不出现在：

```text
Report Import Adapter
Baseline / metric calculation
Runbook routing
EvidenceGate
SafeActionReviewTool
TrackingChecklistGenerator
```

#### Layer 7 — Review Pack Layer

最终输出：

```text
Markdown Review Pack
Static HTML Review Pack
JSON ReviewPack for tests
Optional Creative Brief
```

---

## 4. 模块功能和边界

### 4.1 InputTypeSelector

功能：根据用户显式参数或文件名后缀选择 adapter。

第一版只支持：

```text
--input-type raw_metrics
--input-type platform_report
--input-type search_terms
--input-type reviews
--input-type ad_copy
```

非目标：不做 LLM 自动判断。

### 4.2 ReportImportAdapter / PlatformReportAdapter

功能：导入平台报表字段，转成 `PerformancePacket`。

支持目标：

```text
facebook_ads_report
amazon_ads_keyword_report
generic_platform_report
```

边界：

```text
不重新计算已有指标，除非字段缺失且公式字段齐全；
不接受 platform recommendation 为最终动作；
不直接触发 LLM；
不连接真实广告 API。
```

### 4.3 SearchTermAdapter

功能：导入用户 search term report 或公开 query dataset。

边界：

```text
如果有 spend/click/conversion，可评估 high_spend_low_conversion；
如果只有 query/relevance，只做 intent labeling；
公开 query dataset 不能被声称为真实广告搜索词花费数据。
```

### 4.4 ReviewAdapter

功能：导入评论数据。

字段：

```text
review_id
review_text
rating
product_id/product_category
language
source_dataset
```

边界：不把评论直接当作投放根因，只作为 content-side signal。

### 4.5 CreativeTextAdapter

功能：导入广告文案或 creative text。

字段：

```text
creative_id
ad_text
headline/body/cta
channel
product/category
ad_size/dimensions optional
```

边界：第一版不做 OCR，不下载图片，不生成新图片。

### 4.6 ImportedReportReviewRunbook

功能：审查平台报表和平台建议。

输出：

```text
DiagnosisResult 或 ReviewCase
case_type
performance_signals
evidence_status
platform_recommendation_review
safe_action_review
```

非目标：不替平台重新出完整诊断，不自动接受平台建议。

### 4.7 InsightTriggerRouter

功能：基于诊断结果和可用 packet 决定后续 analyzer。

核心规则：

| 信号 | 条件 | 触发 | 阻断条件 |
|---|---|---|---|
| CPA 上升 + CVR 下降 | evidence_status=sufficient 且无 tracking risk | comment_insight + ad_copy_analysis | missing ReviewPacket/CreativePacket 时只触发可用项 |
| CTR 下降 | 有 CreativePacket | ad_copy_analysis | data_quality_blocked |
| Search term 高花费低转化 | SearchTermPacket 含 spend/click/conversion | keyword_intent | low sample |
| tracking risk | data_quality_blocked | tracking_checklist | 阻断 content insight |
| low sample | insufficient_data | observation_writer | 阻断强创意结论 |
| 平台建议 increase budget | high-risk recommendation | safe_action_review | 不进入 execution |
| 只有 reviews | ReviewPacket 存在 | standalone comment insight | 无 |
| 只有 ad copy | CreativePacket 存在 | standalone ad copy analysis | 无 |

### 4.8 CommentInsightAnalyzer

LLM analyzer。

输入：ReviewPacket + optional DiagnosisResult。

输出：

```text
sentiment
intent
pain_point
purchase_barrier
evidence_text
confidence
representative_review_ids
```

边界：不能说“评论证明 CVR 下降根因”，只能说“可能的内容侧信号”。

### 4.9 AdCopyMessageAnalyzer

LLM analyzer。

输入：CreativePacket + optional DiagnosisResult。

输出：

```text
selling_point
claim_type
target_audience
funnel_stage
tone
cta_strength
risk_flags
missing_message
```

边界：不生成预算动作，不承诺创意修改会提升 CTR/CVR。

### 4.10 KeywordIntentAnalyzer

LLM analyzer。

输入：SearchTermPacket。

输出：

```text
intent_label
funnel_stage
commercial_intent
negative_keyword_candidate
expansion_candidate
evidence_query
confidence
```

边界：公开 query dataset 没有 spend/click/conversion 时，不输出 waste_spend 结论。

### 4.11 SafeActionReviewTool

deterministic tool。

功能：审查平台建议或 analyzer 建议是否高风险。

规则：

```text
increase_budget / decrease_budget / pause_campaign / bid_change / audience_exclusion → needs_human_review 或 block；
check_tracking / review_keyword / review_copy / extend_observation → allow；
```

### 4.12 CreativeBriefGenerator

LLM generator。

输入：DiagnosisResult + InsightResults + safe actions。

输出：

```text
creative_brief_title
audience_context
key_user_barriers
message_angles
do_not_claim
next_checks
confidence
```

边界：只生成 brief，不生成具体投放执行动作。

### 4.13 InsightOrchestratorAgent

真正 Agent。

职责：

```text
读取 SourcePackets / DiagnosisResult；
调用 InsightTriggerRouter；
按 TriggerPlan 调用 analyzer；
合并 InsightResults；
调用 CreativeBriefGenerator；
通过 verifier；
输出 ReviewPack。
```

边界：不能绕过 TriggerRouter，不能在 tracking risk / low sample 场景强行调用 content insight。

---

## 5. 数据源要求

### 5.1 使用真实现有数据源

下一阶段允许使用：

```text
Amazon Reviews 2023
Amazon Multilingual Reviews Corpus
Google Play Store Reviews
Amazon Fine Food Reviews
AdImageNet
Ads Creative Ad Copy Programmatic
Ads Creative Text Programmatic
Amazon Shopping Queries Dataset / ESCI
AmazonQAC
用户自有平台报表 CSV
```

### 5.2 禁止

```text
- 把手写 synthetic 文本伪装成真实 dataset
- 把公开 query dataset 伪装成广告 search term report
- 把公开 reviews 直接当作某广告 campaign 的真实反馈
- 下载大文件进仓库
- 提交用户真实敏感报表
```

### 5.3 数据使用模式

```text
Demo fixture：可从公开 dataset 抽样 20-200 行，保存为小 CSV。
Local raw data：用户自己下载到 data/raw/，gitignore。
Adapter tests：使用极小手写 fixture 验证字段映射。
Evaluation cases：使用小型标注 fixture 验证 workflow，不声称 benchmark。
```

---

## 6. 外部项目复用原则

参考项目：

```text
facebook-ads-analyzer
amz-ads-keyword-architect
claudesdk-amazon-skills-chat / amazon chat hub 类项目
agentic-ai-advertisement-generator
meta-ads-analyzer 类项目
```

复用分四级：

```text
Level 0 Reference Only：只引用产品形态和设计。
Level 1 Product Shape Reuse：复用输出结构、流程组织、Skill 文档组织方式。
Level 2 Optional Connector：可选连接外部工具，默认测试不依赖。
Level 3 Direct Code Import：必须 license 兼容、接口稳定、有 attribution、默认离线测试可过。
```

默认采用 Level 0-1，不直接复制代码。

---

## 7. 评测原则

本项目评测目标不是证明真实业务收益，而是验证 workflow 正确、触发边界正确、LLM 输出合规。

评测分五层：

```text
1. Adapter Evaluation
2. Diagnosis / Review Routing Evaluation
3. Insight Trigger Evaluation
4. LLM Analyzer Schema Evaluation
5. ReviewPack Safety Evaluation
```

必须检查：

```text
- required fields
- hidden metadata leakage
- trigger correctness
- blocked trigger correctness
- allowed label rate
- evidence_text presence
- forbidden action count = 0
- overclaim count = 0
```

---

## 8. 开发阶段

```text
P0: 文档与架构修正
P1: SourcePacket contracts
P2: Report / Dataset adapters
P3: Trigger Router
P4: LLM Analyzers
P5: Orchestrator Agent + ReviewPack
P6: Evaluation harness
P7: Demo / Examples / Resume refresh
```

每个阶段必须：

```text
- 有 focused tests；
- 有 full suite；
- 更新 PROGRESS；
- 写 session review；
- 不自动进入下个任务。
```

---

## 9. 完成标准

下一阶段完成时，应能运行：

```powershell
python -m pytest
python examples/01_run_builtin_demo.py
python examples/10_import_platform_report.py
python examples/11_analyze_reviews.py
python examples/12_analyze_ad_copy.py
python examples/13_generate_review_pack.py
```

并输出：

```text
- Adapter cases passed
- Trigger cases passed
- Analyzer schema cases passed
- ReviewPack safety cases passed
- No real API calls
- No action execution
- No production/business improvement claims
```
