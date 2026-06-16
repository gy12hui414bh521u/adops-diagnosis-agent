# T050 Session Review: Second-stage Scope Planning

## 1. 本轮任务是什么

从 SPEC 第二阶段中选择最值得做的方向，评估价值和风险，制定优先级，输出规划文档。不实现任何功能。

## 2. 为什么要做这个任务

Track A closeout 和 Track B polish 已完成。进入 Track C 前，需要先规划哪些方向值得做、哪些应该推迟、哪些属于 Track D 不应该进入当前范围。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T050: Second-stage Scope Planning。
SPEC §7.3, §9, §16-17, §21-22 覆盖第二阶段方向。

## 4. 改了哪些文件

- `docs/SECOND_STAGE_PLAN.md` (new)
- `ROADMAP.md` (updated Track C intro, T050 section, recommended execution order)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T050_second_stage_plan_review.md` (this file)

## 5. 每个文件的作用

- `SECOND_STAGE_PLAN.md`: 对 10 个候选方向的详细评估：what it does, current gap, resume/demo value, risk, complexity, dependencies, priority, decision
- `ROADMAP.md`: 更新了 Track C 开头描述和 T050 完成标准，更新了推荐执行顺序

## 6. 规划结论摘要

| Priority | Direction | Decision |
|----------|-----------|----------|
| P1 | T051 Diagnosis Log | Do now |
| P2 | T053 Attribution Delay Checker | Do now |
| P2 | T054 Seasonality-aware Baseline | Do now |
| P3 | T052 Review UI | Do later (depends on T051) |
| P4 | T055 Public Dataset Samples | Do later |
| P5 | Statistical significance, More runbooks | Do later |
| Defer | action_log / action_review | After T051/T052 stable |
| Track D | Postgres, LangGraph, RAG, ClickHouse, real API, real action execution | Not now |

推荐执行顺序：T051 → T053 → T054 → T052 → T055

## 7. 关键边界确认

- 不接真实广告 API
- 不做真实 action execution
- 不引入 Postgres / ClickHouse / RAG / LangGraph
- 不声称 production readiness
- 不声称真实业务提升
- 不让 LLM 进入诊断内核
- 不修改 SPEC.md / DECISIONS.md

## 8. ADR 考量

当前不需要新增 ADR。如果 T052 Review UI 引入新框架依赖（如 Streamlit），应在实现时提出新 ADR 记录框架选择理由。

## 9. 没有修改的内容

- 没有 src/ 代码修改
- 没有 tests/ 修改
- 没有 SPEC.md, DECISIONS.md 修改
- 没有实现任何第二阶段功能

## 10. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

因为没有代码修改，测试只验证没有退步。

## 11. 测试结果

- full suite: 696 passed, 6 skipped in 4.13s（无代码修改，验证无退步）

## 12. owner 应该能自己复述哪些判断

- T051 Diagnosis Log 是 P1，因为最小、低风险、高可见度，且 unblock T052
- T053 Attribution Delay 和 T054 Seasonality Baseline 是 P2，因为直接对应 SPEC 第二阶段工具需求，低风险独立原型
- T052 Review UI 是 P3，因为需要 T051 数据源
- action_log/action_review 推迟到 T051/T052 稳定后再考虑产品化方向
- Postgres、LangGraph、RAG 属于 Track D，当前不进入

## 13. 下一步是什么

Stop and wait for owner review. 推荐下一步是 T051 Lightweight Diagnosis Log per Track C sequence.