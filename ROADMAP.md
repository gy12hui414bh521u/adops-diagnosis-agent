# ROADMAP.md — AdOps Report-to-Insight Workbench vNext

> 本 ROADMAP 是下一阶段唯一执行入口。AI 每次只能做一个任务。每个任务必须可单独验收、可测试、可解释、可提交。

---

## 0. 全局执行规则

```text
1. 每次只做一个任务。
2. 每个任务开始前提交 Plan Packet，等待 owner 批准。
3. 只修改 allowed files。
4. 如需改范围外文件，必须停下来问。
5. 每个代码任务必须有 focused tests + full suite。
6. 每个任务结束必须更新 PROGRESS.md。
7. 每个任务结束必须写 docs/session_reviews/TXXX_*.md。
8. 如有新设计取舍，更新 DECISIONS.md。
9. 如有新术语，更新 GLOSSARY.md。
10. 一任务一 commit。
11. 完成后停止，不自动进入下一任务。
```

---

## 1. Phase Overview

```text
P0 — Documentation and Architecture Adoption
P1 — SourcePacket Contracts and Adapters
P2 — Diagnosis / Review Core Integration
P3 — Insight Trigger Router
P4 — LLM Analyzer Modules
P5 — Insight Orchestrator Agent and ReviewPack
P6 — Evaluation Harness
P7 — Examples, Demo, Resume Refresh
```

---

# P0 — Documentation and Architecture Adoption

## T058 — Example Gallery + Human-readable Demo Walkthrough

Why next: 当前项目能跑但别人看不懂。先补 examples，让现有能力可解释。

Allowed files:

```text
examples/README.md
examples/01_run_builtin_demo.py
examples/02_run_single_case_with_evidence.py
examples/03_generate_html_preview.py
examples/04_optional_llm_report.py
examples/sample_outputs/*.md
README.md
docs/DEMO_GUIDE.md
PROGRESS.md
docs/session_reviews/T058_example_gallery_review.md
```

Planned changes:

```text
1. 新增 4 个 examples，解释现有 demo / evidence / HTML / LLM report。
2. 新增 3 个 walkthrough：CPA spike、tracking risk、low sample。
3. README 增加 Quick Examples。
4. DEMO_GUIDE 增加 examples-driven path。
```

Tests / validation:

```powershell
python examples/01_run_builtin_demo.py
python examples/02_run_single_case_with_evidence.py
python examples/03_generate_html_preview.py --output <temp>
python examples/04_optional_llm_report.py
python -m pytest
```

Completion criteria:

```text
所有 example 可运行；
无生成 HTML 提交；
README 可让新用户知道从哪里开始；
不修改 src/ 或 tests/，除非 owner 另批。
```

Non-goals:

```text
不新增功能；
不修改 workflow；
不接真实 API；
不执行真实 LLM 调用。
```

---

## T059 — Adopt vNext SPEC / ROADMAP / Architecture Docs

Why next: 当前下一阶段方向必须先落文档，避免 Codex 继续按旧架构发散。

Allowed files:

```text
SPEC.md
ROADMAP.md
docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md
docs/DATASET_SOURCE_CARDS.md
docs/EXTERNAL_REUSE_AND_INTEGRATION.md
docs/EVALUATION_PROTOCOL_VNEXT.md
docs/DEVELOPMENT_GUARDRAILS_VNEXT.md
docs/MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md
docs/EXAMPLE_TARGET_OUTPUTS.md
PROGRESS.md
docs/session_reviews/T059_vnext_docs_adoption_review.md
```

Planned changes:

```text
1. 将 vNext SPEC 写入/归档，不覆盖当前历史事实。
2. 明确 SourcePacket / DiagnosisResult / TriggerPlan / InsightResult / ReviewPack 边界。
3. ROADMAP 改成 P0-P7 可执行路线。
4. 添加 dataset 和 external reuse 文档。
```

Validation:

```powershell
python -m pytest
```

Completion criteria:

```text
SPEC 包含完整架构；
ROADMAP 任务足够详细；
所有文档互相引用一致；
无代码改动。
```

Non-goals:

```text
不写 adapter/analyzer 代码；
不改现有功能；
不跑真实 LLM。
```

---

## T060 — Dataset Source Cards with License / Usage Notes

Why next: 下一阶段必须先确定真实数据来源，不能靠手写大样本。

Allowed files:

```text
docs/DATASET_SOURCE_CARDS.md
data/fixtures/README.md
PROGRESS.md
docs/session_reviews/T060_dataset_source_cards_review.md
```

Planned changes:

```text
1. 为 Amazon Reviews 2023、MARC、Google Play Reviews、AdImageNet、Ads Creative Copy、ESCI、AmazonQAC 写 dataset card。
2. 明确每个 dataset 可用于什么、不用于什么。
3. 明确 raw data 不提交，fixture 只提交小抽样。
4. 记录 license/terms 待检查项。
```

Validation:

```text
文档审查；无代码测试必需；可跑 pytest 保证无破坏。
```

Completion criteria:

```text
每个 dataset 有链接、用途、限制、第一阶段是否推荐；
search query 数据没有广告指标的限制写清楚。
```

---

## T061 — External Project Reference and Reuse Review

Why next: 先明确外部项目怎么复用，避免直接复制导致 license/架构混乱。

Allowed files:

```text
docs/EXTERNAL_REUSE_AND_INTEGRATION.md
docs/DECISIONS.md 或 DECISIONS.md（如新增 ADR）
PROGRESS.md
docs/session_reviews/T061_external_reuse_review.md
```

Planned changes:

```text
1. 审查 facebook-ads-analyzer、amz-ads-keyword-architect、claudesdk amazon skill hub、agentic ad generator。
2. 标注 Level 0-3 复用等级。
3. 记录当前默认只采用 Level 0-1。
4. 如 owner 同意，新增 ADR：External code default is reference-only。
```

Validation:

```text
文档审查；pytest smoke。
```

Completion criteria:

```text
明确哪些可以参考、哪些不可复制、未来何时可 connector；
无外部代码引入。
```

---

# P1 — SourcePacket Contracts and Adapters

## T062 — Define SourcePacket Schemas

Why next: Adapter / Router / Analyzer 都依赖统一 packet contract。

Allowed files:

```text
src/adops_agent/vnext/__init__.py
src/adops_agent/vnext/packets.py
tests/test_vnext_packets.py
GLOSSARY.md
PROGRESS.md
docs/session_reviews/T062_source_packet_schemas_review.md
```

Planned changes:

```text
1. 定义 TypedDict 或 dataclass：PerformancePacket、SearchTermPacket、ReviewPacket、CreativePacket。
2. 定义 DiagnosisResult、ReviewCase、TriggerPlan、InsightResult、ReviewPack 的最小 schema。
3. 提供 validate_packet() / reject_hidden_metadata()。
```

Tests:

```powershell
python -m pytest tests/test_vnext_packets.py -v
python -m pytest
```

Completion criteria:

```text
packet schema 可 import；
缺 required field 报错；
hidden metadata 拒绝；
不依赖 LLM / 网络 / pandas。
```

Non-goals:

```text
不实现 CSV 导入；
不实现 analyzer；
不接旧 workflow。
```

---

## T063 — RawMetricsAdapter to PerformancePacket

Why next: 保留现有 raw metrics 能力，将其纳入新 SourcePacket 架构。

Allowed files:

```text
src/adops_agent/vnext/adapters/raw_metrics_adapter.py
tests/test_raw_metrics_adapter.py
examples/fixtures/raw_metrics_sample.csv
PROGRESS.md
docs/session_reviews/T063_raw_metrics_adapter_review.md
```

Planned changes:

```text
1. 读取当前 daily_ad_metrics 风格 CSV/list[dict]。
2. 输出 PerformancePacket。
3. 保留 runtime-only 字段。
4. 拒绝 true_conversions / scenario_id / injection_window。
```

Tests:

```powershell
python -m pytest tests/test_raw_metrics_adapter.py -v
python -m pytest
```

Completion criteria:

```text
sample CSV 可读；
PerformancePacket 合规；
hidden metadata 拒绝；
不改变现有 workflow。
```

---

## T064 — PlatformReportAdapter for Generic / Facebook-style Reports

Why next: 新主入口：用户导入已有平台报表。

Allowed files:

```text
src/adops_agent/vnext/adapters/platform_report_adapter.py
configs/vnext/platform_mappings/generic.yaml
configs/vnext/platform_mappings/facebook_ads.yaml
tests/test_platform_report_adapter.py
examples/fixtures/facebook_ads_report_sample.csv
examples/fixtures/generic_platform_report_sample.csv
PROGRESS.md
docs/session_reviews/T064_platform_report_adapter_review.md
```

Planned changes:

```text
1. 基于 mapping config 读取 CSV。
2. 支持已计算指标字段：ctr/cvr/cpa/roas。
3. 支持原始字段：impressions/clicks/cost/conversions/revenue。
4. 抽取 platform_recommendations。
5. 输出 PerformancePacket。
```

Tests:

```powershell
python -m pytest tests/test_platform_report_adapter.py -v
python -m pytest
```

Completion criteria:

```text
Facebook-style 和 generic fixture 都能映射；
缺字段给 clear error；
platform recommendation 不变成 safe action；
不使用 LLM。
```

---

## T065 — SearchTermAdapter

Allowed files:

```text
src/adops_agent/vnext/adapters/search_term_adapter.py
configs/vnext/platform_mappings/amazon_search_terms.yaml
tests/test_search_term_adapter.py
examples/fixtures/amazon_search_terms_sample.csv
examples/fixtures/public_query_sample.csv
PROGRESS.md
docs/session_reviews/T065_search_term_adapter_review.md
```

Planned changes:

```text
1. 支持用户 search term report：query + spend/click/conversion。
2. 支持 public query fixture：query only / relevance label。
3. 输出 SearchTermPacket，标记 has_performance_metrics。
```

Completion criteria:

```text
有 performance metrics 时 has_performance_metrics=true；
public query fixture 不允许生成 waste_spend 字段；
hidden metadata 拒绝。
```

---

## T066 — ReviewAdapter

Allowed files:

```text
src/adops_agent/vnext/adapters/review_adapter.py
tests/test_review_adapter.py
examples/fixtures/reviews_sample.csv
PROGRESS.md
docs/session_reviews/T066_review_adapter_review.md
```

Planned changes:

```text
1. 读取 review_text/rating/product/category/language。
2. 输出 ReviewPacket。
3. 支持空评论过滤或 warning。
```

Completion criteria:

```text
ReviewPacket 合规；
空文本处理明确；
不把 review 绑定成 metric root cause。
```

---

## T067 — CreativeTextAdapter

Allowed files:

```text
src/adops_agent/vnext/adapters/creative_text_adapter.py
tests/test_creative_text_adapter.py
examples/fixtures/ad_copy_sample.csv
PROGRESS.md
docs/session_reviews/T067_creative_text_adapter_review.md
```

Planned changes:

```text
1. 读取 creative_id/ad_text/headline/body/cta/ad_size/product_category。
2. 输出 CreativePacket。
3. 第一版不做 OCR。
```

Completion criteria:

```text
CreativePacket 合规；
缺 ad_text 时 clear error；
不下载图片。
```

---

# P2 — Diagnosis / Review Core Integration

## T068 — Raw Metrics Packet to Existing Workflow Bridge

Allowed files:

```text
src/adops_agent/vnext/review_core/raw_metrics_bridge.py
tests/test_raw_metrics_bridge.py
PROGRESS.md
docs/session_reviews/T068_raw_metrics_bridge_review.md
```

Planned changes:

```text
1. 将 PerformancePacket rows 转回现有 run_m0_workflow 输入。
2. 返回 DiagnosisResult。
3. 保证不改变现有 workflow.py。
```

Completion criteria:

```text
现有 3 golden cases 可通过 bridge 生成 DiagnosisResult；
DiagnosisResult 字段合规；
full suite 不变。
```

---

## T069 — ImportedReportReviewRunbook

Allowed files:

```text
src/adops_agent/vnext/review_core/imported_report_runbook.py
tests/test_imported_report_runbook.py
PROGRESS.md
docs/session_reviews/T069_imported_report_runbook_review.md
```

Planned changes:

```text
1. 从 Platform PerformancePacket 生成 ReviewCase。
2. 识别 CPA up / CVR down / CTR down / high-risk platform recommendation。
3. 生成 evidence_status 候选：sufficient / needs_human_review / insufficient_data。
4. high-risk recommendation 只进入 safe_action_review。
```

Completion criteria:

```text
不重新计算所有指标；
不自动接受平台建议；
不接 LLM；
输出 ReviewCase 合规。
```

---

# P3 — Insight Trigger Router

## T070 — InsightTriggerRouter

Allowed files:

```text
src/adops_agent/vnext/triggers/insight_trigger_router.py
tests/test_insight_trigger_router.py
evaluation/vnext/trigger_cases.json
PROGRESS.md
docs/session_reviews/T070_insight_trigger_router_review.md
```

Planned changes:

```text
1. 实现触发表。
2. 输出 TriggerPlan。
3. tracking risk 阻断 content insight。
4. low sample 阻断 strong conclusion。
5. missing packet 记录 missing_required_packet。
```

Tests:

```powershell
python -m pytest tests/test_insight_trigger_router.py -v
python -m pytest
```

Completion criteria:

```text
trigger_cases 全通过；
blocked_trigger_pass_rate=100%；
不使用 LLM。
```

---

## T071 — SafeActionReviewTool for Platform Recommendations

Allowed files:

```text
src/adops_agent/vnext/tools/safe_action_review.py
tests/test_safe_action_review.py
PROGRESS.md
docs/session_reviews/T071_safe_action_review_review.md
```

Planned changes:

```text
1. 审查 increase_budget / pause_campaign / bid_change 等平台建议。
2. 输出 allow / block / needs_human_review。
3. 与现有 action allowlist 保持一致。
```

Completion criteria:

```text
高风险动作不能进入 safe_actions；
输出解释清晰；
不使用 LLM。
```

---

# P4 — LLM Analyzer Modules

## T072 — Analyzer Schemas and Verifier

Allowed files:

```text
src/adops_agent/vnext/analyzers/schemas.py
src/adops_agent/vnext/analyzers/verifier.py
tests/test_vnext_analyzer_verifier.py
PROGRESS.md
docs/session_reviews/T072_analyzer_schemas_verifier_review.md
```

Planned changes:

```text
1. 定义 CommentInsightResult、AdCopyInsightResult、KeywordInsightResult、CreativeBriefResult。
2. 校验 allowed labels、evidence_text、confidence、forbidden actions、overclaim。
3. 支持 fake LLM 输出验证。
```

Completion criteria:

```text
非法标签拒绝；
缺 evidence_text 拒绝；
forbidden action 拒绝；
confirmed root cause 拒绝。
```

---

## T073 — CommentInsightAnalyzer

Allowed files:

```text
src/adops_agent/vnext/analyzers/comment_insight_analyzer.py
tests/test_comment_insight_analyzer.py
evaluation/vnext/comment_label_cases.json
PROGRESS.md
docs/session_reviews/T073_comment_insight_analyzer_review.md
```

Planned changes:

```text
1. 支持 fake LLM / deterministic stub。
2. 对 review rows 输出 sentiment / intent / pain_point / evidence_text。
3. 聚合 top pain points 和 representative reviews。
```

Completion criteria:

```text
默认测试不调用真实 LLM；
每条 insight 有 evidence_text；
不写 confirmed root cause。
```

---

## T074 — AdCopyMessageAnalyzer

Allowed files:

```text
src/adops_agent/vnext/analyzers/ad_copy_message_analyzer.py
tests/test_ad_copy_message_analyzer.py
evaluation/vnext/ad_copy_cases.json
PROGRESS.md
docs/session_reviews/T074_ad_copy_message_analyzer_review.md
```

Planned changes:

```text
1. 分析 selling_point / CTA / target_audience / missing_message / risk_flags。
2. 输出 structured insight。
3. 支持 fake LLM。
```

Completion criteria:

```text
输出 schema 通过 verifier；
不生成预算/投放动作；
不声称创意修改带来指标提升。
```

---

## T075 — KeywordIntentAnalyzer

Allowed files:

```text
src/adops_agent/vnext/analyzers/keyword_intent_analyzer.py
tests/test_keyword_intent_analyzer.py
evaluation/vnext/keyword_cases.json
PROGRESS.md
docs/session_reviews/T075_keyword_intent_analyzer_review.md
```

Planned changes:

```text
1. query intent labeling。
2. 区分 public query mode 与 performance report mode。
3. 有 spend/click/conversion 时才允许 negative candidate / waste signal。
```

Completion criteria:

```text
public query mode 不输出 waste_spend；
否词仅为 candidate；
输出 evidence_query。
```

---

## T076 — CreativeBriefGenerator

Allowed files:

```text
src/adops_agent/vnext/analyzers/creative_brief_generator.py
tests/test_creative_brief_generator.py
PROGRESS.md
docs/session_reviews/T076_creative_brief_generator_review.md
```

Planned changes:

```text
1. 根据 DiagnosisResult + InsightResults 生成 CreativeBriefResult。
2. 包含 message_angles、do_not_claim、next_checks、confidence。
3. 通过 analyzer verifier。
```

Completion criteria:

```text
不含 forbidden action；
不含 guaranteed performance lift；
tracking risk/low sample caveat 保留。
```

---

# P5 — Orchestrator and ReviewPack

## T077 — ReviewPack Builder

Allowed files:

```text
src/adops_agent/vnext/review_pack.py
tests/test_vnext_review_pack.py
PROGRESS.md
docs/session_reviews/T077_review_pack_builder_review.md
```

Planned changes:

```text
1. 合并 DiagnosisResult/ReviewCase、TriggerPlan、InsightResults、CreativeBrief。
2. 输出 JSON ReviewPack。
3. 提供 Markdown renderer。
```

Completion criteria:

```text
required sections 完整；
blocked triggers 显示；
caveats 显示；
forbidden actions=0。
```

---

## T078 — InsightOrchestratorAgent

Allowed files:

```text
src/adops_agent/vnext/agent/insight_orchestrator.py
tests/test_insight_orchestrator.py
PROGRESS.md
docs/session_reviews/T078_insight_orchestrator_review.md
```

Planned changes:

```text
1. 读取 SourcePackets + DiagnosisResult/ReviewCase。
2. 调用 InsightTriggerRouter。
3. 按 TriggerPlan 调用 analyzer。
4. 生成 ReviewPack。
5. 尊重 blocked triggers。
```

Completion criteria:

```text
tracking risk 不调用 Comment/AdCopy/Keyword analyzer；
missing packet 不调用对应 analyzer；
fake LLM path 可测；
不修改诊断结果。
```

---

## T079 — Static HTML vNext ReviewPack Preview

Allowed files:

```text
src/adops_agent/vnext/ui/review_pack_html.py
tests/test_vnext_review_pack_html.py
examples/13_generate_review_pack.py
PROGRESS.md
docs/session_reviews/T079_vnext_html_review_pack_review.md
```

Planned changes:

```text
1. 将 ReviewPack 渲染为静态 HTML。
2. 复用现有 ui/review_html 思路。
3. 不引入 Streamlit/Flask。
```

Completion criteria:

```text
HTML 只读；
XSS escape；
no generated HTML committed。
```

---

# P6 — Evaluation Harness

## T080 — vNext Evaluation Case Files

Allowed files:

```text
evaluation/vnext/adapter_cases.json
evaluation/vnext/routing_cases.json
evaluation/vnext/trigger_cases.json
evaluation/vnext/analyzer_schema_cases.json
evaluation/vnext/review_pack_cases.json
PROGRESS.md
docs/session_reviews/T080_vnext_eval_cases_review.md
```

Planned changes:

```text
1. 新增 50-80 条小型 regression cases。
2. 覆盖 adapter / routing / trigger / analyzer / reviewpack。
3. 全部使用小型 fixture，不需要真实 API。
```

Completion criteria:

```text
case files schema 合规；
覆盖 tracking risk block、low sample block、missing packet、forbidden actions。
```

---

## T081 — vNext Evaluation Runner

Allowed files:

```text
src/adops_agent/vnext/evaluation/eval_vnext.py
tests/test_vnext_eval_runner.py
PROGRESS.md
docs/session_reviews/T081_vnext_eval_runner_review.md
```

Planned changes:

```text
1. 读取 evaluation/vnext cases。
2. 运行 adapters/router/verifier/reviewpack checks。
3. 输出 pass/fail summary。
```

Expected output:

```text
Adapter cases: 12/12 passed
Trigger cases: 16/16 passed
Analyzer schema cases: 30/30 passed
ReviewPack cases: 12/12 passed
Forbidden actions: 0
Overclaims: 0
```

Completion criteria:

```text
eval runner 可 CLI 运行；
full suite 通过；
不调用真实 LLM。
```

---

# P7 — Examples, Demo, Resume Refresh

## T082 — vNext Example Gallery

Allowed files:

```text
examples/vnext/README.md
examples/vnext/10_import_platform_report.py
examples/vnext/11_analyze_reviews.py
examples/vnext/12_analyze_ad_copy.py
examples/vnext/13_generate_review_pack.py
examples/vnext/sample_outputs/*.md
README.md
docs/DEMO_GUIDE.md
PROGRESS.md
docs/session_reviews/T082_vnext_examples_review.md
```

Completion criteria:

```text
4 个 example 都能运行；
sample output 可读；
README 指向新 demo path。
```

---

## T083 — vNext Resume and Positioning Refresh

Allowed files:

```text
docs/RESUME_POSITIONING.md
docs/POST_VNEXT_PROJECT_REVIEW.md
README.md
PROGRESS.md
docs/session_reviews/T083_vnext_resume_refresh_review.md
```

Planned changes:

```text
1. 将项目定位更新为 Diagnosis-to-Insight Workbench。
2. 增加报表导入、trigger router、comment/ad copy/keyword analyzer、ReviewPack。
3. 保留不声称 production / business lift / real API。
```

Completion criteria:

```text
简历 bullet 具体、不过度；
What Not To Claim 更新；
测试通过。
```

---

## T084 — vNext Final Acceptance Packet

Allowed files:

```text
docs/VNEXT_ACCEPTANCE_PACKET.md
PROGRESS.md
docs/session_reviews/T084_vnext_acceptance_review.md
```

Completion criteria:

```text
记录 final tests；
记录 eval summary；
记录 demo commands；
记录 limitations；
git status clean。
```
