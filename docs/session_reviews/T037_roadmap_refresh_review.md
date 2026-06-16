# T037: ROADMAP Refresh + SPEC Gap Audit — Session Review

## 1. 本轮任务是什么

对照 SPEC.md 和 ROADMAP.md，确认 T001-T036 到底完成了什么、跳过了什么、哪些属于第二/第三阶段，并更新 ROADMAP post-T036 规范化。

## 2. 为什么要做这个任务

T001-T036 当前 ROADMAP 主线全部完成。进入新功能之前必须先做审计：
- 明确已完成项和未完成项
- 区分"条件跳过"和"遗漏"
- 为后续 Track A/B/C/D 提供准确基线
- 防止在不确定状态中继续开发

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T037 — ROADMAP Refresh + SPEC Gap Audit after T036
SPEC 全部章节（作为审计对照标准）
AGENTS.md / DECISIONS.md（作为决策依据）

## 4. 改了哪些文件

- docs/SPEC_GAP_AUDIT_POST_T036.md（新建）
- PROGRESS.md（更新当前状态摘要和 T037 记录）
- docs/session_reviews/T037_roadmap_refresh_review.md（本文件）

## 5. 每个文件的作用

- SPEC_GAP_AUDIT_POST_T036.md：逐条对照 SPEC 所有章节和 ROADMAP T001-T036 的完成状态
- PROGRESS.md：跨窗口交接，记录当前是 post-T036 closeout 阶段

## 6. 核心审计结论

### Completed 全部完成的阶段

| 阶段 | 任务范围 | 说明 |
|------|---------|------|
| M0 | T001-T020 | Rules-only Core MVP 全部完成 |
| M1 | T021 | Controlled LLM Report Writer 完成 |
| M1.2 | T022-T023 | RG1-lite + Governance Trigger 完成 |
| M1.5 | T026-T030 | Analyst Schemas/Verifier/Q&A/Planner/Eval 完成 |
| M1.7 | T031 | NL Intent Parser 完成 |
| M2 | T032-T036 | Semi-synthetic/Classifier/Ablation/Ambiguity 完成 |

### Conditionally Skipped（不是遗漏）

| 任务 | 原因 | 记录 |
|------|------|------|
| T024 Rule Registry + Rule Linter | RG2-full 触发条件未满足 | DECISIONS ADR-015 |
| T025 Rule Diff Report | 同 T024；仅 RG2-full 触发后才做 | DECISIONS ADR-015 |

### Completed with Caveat

| 项目 | Caveat |
|------|--------|
| T029 A1 LLM-assisted Q&A/Planner | 实现完成但未进入主线；T030 对照结论为 keep_A0 |
| T023.8 DeepSeek adapter | optional provider，不接入诊断主线 |
| T036 Ambiguity Explainer | verifier 在本地实现，未整合到共享 AnalystVerifier |

### Not Yet（属于第二/第三阶段）

Review UI、action_log、SQLite/Postgres 持久化、attribution delay、seasonality-aware baseline、更多公开数据底座、Streamlit demo（完整版）、LangGraph、RAG 等。

## 7. 关键判断

- T001-T036 current ROADMAP mainline 全部完成
- T024/T025 不是遗漏，是条件跳过
- A1 LLM Analyst 没有进入主线，这是 SPEC §5.6.1 对照原则的正确执行结果
- 当前项目不等于 SPEC 全部长期需求完成
- Negative result（A0 保持主线、M1 mock-only）是有效结论

## 8. 做了什么

1. 逐一读取 SPEC 全部章节
2. 逐一读取 PROGRESS.md 已完成任务记录
3. 对照每个 SPEC 章节确认实现状态
4. 生成 SPEC_GAP_AUDIT_POST_T036.md
5. 更新 PROGRESS.md 当前状态为 post-T036 Track A
6. 确认 ROADMAP.md post-T036 路线已由 owner 写入且结构正确

## 9. 没做什么

- 没有修改 SPEC.md
- 没有修改任何 src/adops_agent/ 下 Python 代码
- 没有修改 tests/
- 没有修改 workflow / tools / runbooks / analyst / rules / configs / reports
- 没有进入第二阶段实现
- 没有接真实 LLM / API
- 没有做 T038-T055

## 10. 验证

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

全量测试无退化（文档任务不改变代码）。

## 11. 下一步

按 Track A 推荐顺序：
T037 (完成) -> T038 Final Milestone Review -> T039 Resume Positioning -> T040 CLI Demo -> T041 Acceptance Packet

等待 owner 验收 T037 后再进入 T038。