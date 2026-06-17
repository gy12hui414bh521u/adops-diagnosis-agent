# Architecture Packet and Trigger Spec

> 本文件是 `SPEC.md` 的架构细化。它专门解释 SourcePacket、DiagnosisResult、TriggerPlan、InsightResult、ReviewPack 的边界。

---

## 1. 核心原则

```text
不要让所有输入都进入 DiagnosisPacket。
DiagnosisPacket / DiagnosisResult 只能表示“诊断后结果”。
评论、广告文案、搜索词是输入数据，不是诊断结果。
```

正确链路：

```text
User Input
  → Adapter
  → SourcePacket
  → ReviewCore / DiagnosisCore
  → DiagnosisResult or ReviewCase
  → TriggerRouter
  → TriggerPlan
  → Analyzer / Generator
  → InsightResult
  → ReviewPack
```

---

## 2. 数据结构层级

### 2.1 SourcePacket

SourcePacket 是输入数据被 adapter 清洗后的标准结构。

类型：

```text
PerformancePacket
SearchTermPacket
ReviewPacket
CreativePacket
```

SourcePacket 不应该包含：

```text
final evidence_status
confirmed root cause
safe action decision
creative brief
LLM insight
```

### 2.2 DiagnosisResult / ReviewCase

DiagnosisResult 是诊断或审查后的结果。

字段：

```text
case_id
source_packet_ids
case_type
evidence_status
selected_runbook
performance_signals
safe_action_ids
blocking_reasons
limitations
```

### 2.3 TriggerPlan

TriggerPlan 是 router 生成的“后续能力调用计划”。

字段：

```text
case_id
allowed_triggers
blocked_triggers
required_packets
missing_packets
trigger_reasons
blocked_reasons
confidence
```

### 2.4 InsightResult

InsightResult 是 analyzer 的结构化输出。

类型：

```text
CommentInsightResult
AdCopyInsightResult
KeywordInsightResult
CreativeBriefResult
```

### 2.5 ReviewPack

ReviewPack 是最终给人看的交付物。

字段：

```text
review_pack_id
case_summaries
diagnosis_summary
trigger_summary
insight_cards
creative_brief
safe_actions
caveats
generation_metadata
```

---

## 3. Packet schemas

### 3.1 PerformancePacket

```json
{
  "packet_id": "perf_001",
  "source_type": "platform_report",
  "platform": "facebook_ads",
  "objective": "conversion",
  "date_range": {"start": "2026-06-01", "end": "2026-06-07"},
  "rows": [
    {
      "campaign_id": "campaign_001",
      "campaign_name": "Spring Promo",
      "impressions": 10000,
      "clicks": 320,
      "cost": 520.5,
      "reported_conversions": 18,
      "revenue": 1600.0,
      "ctr": 0.032,
      "cvr": 0.056,
      "cpa": 28.9,
      "roas": 3.07,
      "platform_recommendations": ["increase_budget"]
    }
  ],
  "available_fields": ["impressions", "clicks", "cost", "reported_conversions"],
  "missing_fields": []
}
```

### 3.2 SearchTermPacket

```json
{
  "packet_id": "search_001",
  "source_type": "search_term_report",
  "platform": "amazon_ads",
  "rows": [
    {
      "query": "sensitive skin sunscreen",
      "spend": 120.0,
      "clicks": 80,
      "conversions": 2,
      "revenue": 60.0,
      "campaign_id": "campaign_001"
    }
  ],
  "has_performance_metrics": true
}
```

如果来自公开 query dataset：

```json
{
  "packet_id": "search_public_001",
  "source_type": "public_query_dataset",
  "dataset_name": "amazon_esci",
  "rows": [
    {"query": "wireless noise cancelling headphones", "relevance_label": "Exact"}
  ],
  "has_performance_metrics": false
}
```

### 3.3 ReviewPacket

```json
{
  "packet_id": "review_001",
  "source_type": "public_review_dataset",
  "dataset_name": "amazon_reviews_2023",
  "product_category": "beauty",
  "rows": [
    {
      "review_id": "r_001",
      "review_text": "Works well but feels expensive for the size.",
      "rating": 3,
      "language": "en",
      "product_id": "p_001"
    }
  ]
}
```

### 3.4 CreativePacket

```json
{
  "packet_id": "creative_001",
  "source_type": "ad_copy_dataset",
  "dataset_name": "ads_creative_ad_copy_programmatic",
  "rows": [
    {
      "creative_id": "c_001",
      "ad_text": "Gentle sunscreen for sensitive skin. Shop now.",
      "headline": "Sensitive Skin Sunscreen",
      "cta": "Shop now",
      "ad_size": "300x250",
      "product_category": "beauty"
    }
  ]
}
```

---

## 4. Trigger rules

### 4.1 Trigger table

| Signal | Required status | Required packet | Trigger | Output |
|---|---|---|---|---|
| CPA up + CVR down | sufficient | ReviewPacket optional, CreativePacket optional | comment_insight, ad_copy_analysis | content-side barriers, message gaps |
| CTR down | sufficient or platform flag | CreativePacket | ad_copy_analysis | copy / CTA / message problem candidates |
| Search term high spend low conversion | sufficient | SearchTermPacket with performance metrics | keyword_intent | low intent queries, negative candidates |
| tracking risk | data_quality_blocked | none | tracking_checklist only | block content insight |
| low sample | insufficient_data | none | observation_writer only | conservative summary |
| platform increase_budget | any | PerformancePacket | safe_action_review | needs_human_review/block |
| standalone reviews | none | ReviewPacket | comment_insight | user feedback insight |
| standalone ad copy | none | CreativePacket | ad_copy_analysis | creative message insight |

### 4.2 Block rules

```text
If evidence_status == data_quality_blocked:
    block comment_insight, ad_copy_analysis, keyword_intent unless explicitly standalone.

If evidence_status == insufficient_data:
    block strong conclusions and creative optimization claims.

If required_packet is missing:
    do not call the analyzer; record missing packet in TriggerPlan.

If platform recommendation is high-risk:
    send to SafeActionReviewTool; do not surface as recommended action.
```

### 4.3 Trigger examples

#### Example A: CPA + CVR drop with reviews and creative

```json
{
  "case_id": "case_cvr_drop_001",
  "evidence_status": "sufficient",
  "signals": ["cpa_up", "cvr_down"],
  "available_packets": ["review_001", "creative_001"],
  "trigger_plan": {
    "allowed_triggers": ["comment_insight", "ad_copy_analysis", "creative_brief"],
    "blocked_triggers": [],
    "trigger_reasons": ["CVR drop suggests a possible post-click conversion barrier; review/ad copy data are available."]
  }
}
```

#### Example B: tracking risk

```json
{
  "case_id": "case_tracking_001",
  "evidence_status": "data_quality_blocked",
  "signals": ["reported_conversions_zero_with_active_traffic"],
  "trigger_plan": {
    "allowed_triggers": ["tracking_checklist", "safe_action_review"],
    "blocked_triggers": ["comment_insight", "ad_copy_analysis", "keyword_intent"],
    "blocked_reasons": ["Data quality is blocked; content-side conclusions would be misleading before tracking is verified."]
  }
}
```

---

## 5. Agent boundary

### 5.1 Non-agent modules

```text
InputTypeSelector
ReportImportAdapter
SearchTermAdapter
ReviewAdapter
CreativeTextAdapter
ImportedReportReviewRunbook
InsightTriggerRouter
SafeActionReviewTool
TrackingChecklistGenerator
ObservationWriter
```

These are deterministic.

### 5.2 LLM analyzers

```text
CommentInsightAnalyzer
AdCopyMessageAnalyzer
KeywordIntentAnalyzer
CreativeBriefGenerator
```

These use LLM but do not orchestrate across tools.

### 5.3 Agent

```text
InsightOrchestratorAgent
```

It can be called Agent because it orchestrates multiple analyzers based on TriggerPlan and validates the final ReviewPack.

---

## 6. Verifier requirements

Every analyzer output must be checked for:

```text
allowed labels only
evidence_text present
confidence in {low, medium, high}
no forbidden action
no confirmed root cause
no budget/bid/pause recommendation
no hidden metadata
```

ReviewPack must be checked for:

```text
required sections present
blocked cases respected
tracking risk caveat present
low sample caveat present
safe action references allowed
no production/business improvement claim
```
