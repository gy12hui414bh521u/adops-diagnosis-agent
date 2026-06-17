# Glossary — vNext

## SourcePacket

输入数据经过 adapter 清洗后的标准结构。它不是诊断结果。

## PerformancePacket

广告表现报表结构，来自 raw metrics 或 platform report。

## SearchTermPacket

搜索词或 query 数据结构。只有包含 spend/click/conversion 时，才能做广告浪费类判断。

## ReviewPacket

评论数据结构，包含 review_text、rating、product/category 等字段。

## CreativePacket

广告文案或 creative text 数据结构。

## DiagnosisResult

诊断或审查后的结果，包含 case_type、evidence_status、signals、safe_action_ids 等。

## ReviewCase

比 DiagnosisResult 更宽的审查 case，用于平台报表、关键词、评论、文案等非传统诊断场景。

## TriggerPlan

InsightTriggerRouter 输出的后续能力调用计划，包含 allowed_triggers、blocked_triggers、trigger_reasons、blocked_reasons。

## InsightResult

LLM analyzer 的结构化输出，例如评论痛点、广告文案卖点、搜索词意图。

## ReviewPack

最终给人看的审查包，包含诊断摘要、触发原因、洞察卡片、创意 brief、安全动作和 caveats。

## Adapter

不用 LLM 的导入模块，负责字段映射和结构化。

## Analyzer

通常使用 LLM 的单一分析模块，例如 CommentInsightAnalyzer。

## Generator

使用 LLM 生成结构化输出的模块，例如 CreativeBriefGenerator。

## Router

不用 LLM 的触发模块，决定是否调用后续 analyzer。

## InsightOrchestratorAgent

真正的 Agent：读取诊断结果和 SourcePackets，调用 TriggerRouter，编排多个 analyzer，生成 ReviewPack。

## SafeActionReviewTool

审查平台建议或 LLM 输出是否包含高风险动作的 deterministic tool。

## content-side signal

评论、文案、搜索词中反映的用户顾虑或表达问题。它只能作为可能线索，不能被写成 confirmed root cause。
