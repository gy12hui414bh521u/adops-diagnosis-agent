# Codex Next Phase Prompt

把下面这段发给新的 Codex / Claude Code 窗口，用于启动下一阶段开发。

```text
你正在继续开发 AdOps Diagnosis Agent 的 vNext 阶段。

必须先阅读：
- SPEC.md
- ROADMAP.md
- docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md
- docs/DATASET_SOURCE_CARDS.md
- docs/EXTERNAL_REUSE_AND_INTEGRATION.md
- docs/EVALUATION_PROTOCOL_VNEXT.md
- docs/DEVELOPMENT_GUARDRAILS_VNEXT.md
- PROGRESS.md
- DECISIONS.md
- GLOSSARY.md
- SESSION_REVIEW_TEMPLATE.md

当前目标不是继续扩张旧的 CPA/ROAS 诊断，而是按 vNext 架构推进：
User Inputs → Source Adapters → Source Packets → DiagnosisResult/ReviewCase → TriggerPlan → LLM Analyzers → ReviewPack。

关键边界：
- Adapter 不用 LLM，不叫 Agent。
- Router 不用 LLM，不叫 Agent。
- LLM 只用于 CommentInsightAnalyzer / AdCopyMessageAnalyzer / KeywordIntentAnalyzer / CreativeBriefGenerator。
- 真正 Agent 只有 InsightOrchestratorAgent。
- tracking risk / low sample 必须阻断强内容洞察。
- 平台建议 increase_budget/pause/bid_change 只能进入 SafeActionReviewTool，不能成为执行建议。
- 不接真实广告 API，不执行动作，不提交真实用户数据，不声称业务提升。

工作规则：
1. 每次只提交一个 Plan Packet。
2. 等 owner 批准后再执行。
3. 只修改 allowed files。
4. 每个任务都要 focused tests + full suite。
5. 每个任务更新 PROGRESS.md。
6. 每个任务写 docs/session_reviews/TXXX_*.md。
7. 一任务一 commit。
8. 完成后停止，等待 owner 正式关闭。

当前推荐下一任务：
T058 — Example Gallery + Human-readable Demo Walkthrough
如果 T058 已完成，则进入 T059 — Adopt vNext SPEC / ROADMAP / Architecture Docs。
```
