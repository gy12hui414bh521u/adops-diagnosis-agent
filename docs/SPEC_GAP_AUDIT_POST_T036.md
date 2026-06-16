# SPEC Gap Audit — Post-T036

> 本文档对照 SPEC.md 和 ROADMAP.md，确认 T001-T036 的完成状态、跳过原因、部分完成说明和未来阶段归属。
> T001-T036 current ROADMAP mainline complete 不等于 all long-term SPEC complete。

---

## 1. 审计方法

1. 逐一对照 SPEC 全部章节和 ROADMAP T001-T036；
2. 标注完成状态：Completed / Conditionally Skipped / Partial with Caveat / Deferred to Stage 2+ / Not in Current Scope；
3. 对每个标注说明当前实现覆盖了什么、缺少什么、为什么缺少是合理的。

---

## 2. M0 — Rules-only Core MVP

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T001 项目骨架 | §28 M0-Step1 | Completed | 目录结构、import smoke test |
| T002 pytest 配置 | §28 M0-Step1 | Completed | pytest 配置、import test |
| T003 daily_ad_metrics schema | §12, §13 | Completed | runtime/eval 字段、true_conversions eval-only |
| T004 Synthetic Env | §12 Tier A, §13.2 | Completed | latent variable 生成、clean case |
| T005 CPA Spike scenario | §13.3, §28 M0-Step2 | Completed | baseline/current window、hidden ground truth |
| T006 Blind baseline | §13.4, §28 M0-Step2 | Completed | 不使用 injection window 的 trailing baseline |
| T007 metric_calculator | §14, §28 M0-Step3 | Completed | CTR/CPC/CVR/CPA/ROAS、除零保护 |
| T008 anomaly_detector | §14, §28 M0-Step3 | Completed | CPA_SPIKE alert、severity、sample protection |
| T009 metric_driver_analyzer | §14, §28 M0-Step4 | Completed | CVR_DROP/CPC_INCREASE/MIXED_DRIVER |
| T010 data_quality_checker | §14, §28 M0-Step4 | Completed | tracking hard/partial failure、data_quality_blocked |
| T011 segment_analyzer | §14, §28 M0-Step4 | Completed | device dimension localization、low sample protection |
| T012 reliability_scorer | §14, §28 M0-Step4 | Completed | high/medium/low、YAML 规则配置 |
| T013 Evidence Store | §19.1, §28 M0-Step5 | Completed | add/get/list、防重复、hidden metadata 拒绝 |
| T014 Claim Templates | §19.3, §19.4, §28 M0-Step5 | Completed | CVR_DROP/data_quality.yaml 模板、unsupported pattern |
| T015 Safe Action Catalog | §20.1, §20.2, §28 M0-Step5 | Completed | 5 safe actions、forbidden action 拒绝 |
| T016 CPA Spike Runbook | §17, §28 M0-Step6 | Completed | 固定编排、EvidenceStore、Claim Builder |
| T017 Tracking/Fallback Runbooks | §17, §28 M0-Step6 | Completed | tracking first、fallback safe degradation |
| T018 Report Template + Verifier | §5, §18, §28 M0-Step7 | Completed | deterministic template、forbidden language/action check |
| T019 Workflow Runner + EvidenceGate | §19, §28 M0-Step7 | Completed | 固定 runbook 选择、final evidence_status 集中入口 |
| T020 Evaluation Harness | §21, §28 M0-Step7 | Completed | 3 golden cases、leakage/safety/grounding check |

M0 所有 20 个任务已完成。SPEC §28 M0-Step1~7 全部覆盖。

---

## 3. M1 — Controlled LLM Report Writer

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T021 Controlled LLM Report Writer | §6.2.2, §18, §28 M1-Step8 | Completed | schema/bounded retry/deterministic fallback/Report Verifier |

M1 任务全部完成。SPEC §18 受约束 LLM 报告链路实现。

---

## 4. M1.2 — Rule Governance Lite (Full 条件触发)

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T022 Rule Catalog Lite + Policy Engine Lite | §5.5.1 RG1, §22 | Completed | YAML configs、rule_id/priority/trace、tracking blocks budget |
| T023 Governance Trigger Check | §5.5.1 RG2 触发条件 | Completed | 当前 4 rules/1 change/0 failure → RG1-lite 继续 |
| T024 Rule Registry + Rule Linter | §5.5.1 RG2-full | Conditionally Skipped | RG2-full 触发条件未满足（4 rules、无安全失败）；详见 DECISIONS ADR-015 |
| T025 Rule Diff Report | §5.5.1 RG2-full | Conditionally Skipped | 同 T024；仅在 RG2-full 触发后才允许做 |

T024/T025 不是遗漏，是条件跳过。当前 4 条规则、无频繁变更、无安全测试失败、owner 未选择展示路线，按 SPEC §5.5.1 和 DECISIONS ADR-015 继续使用 RG1-lite。

---

## 5. M1.5 — Analyst Layer (template-first + LLM 对照)

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T026 Analyst Schemas + Verifier | §18A.7, §8.5, §8.6 | Completed | schema 验证、forbidden action/language 检查 |
| T027 Evidence Selector + A0 Q&A | §18A.3, §8.5 | Completed | 模板版 Q&A、answerability、unanswerable |
| T028 A0 Investigation Planner | §18A.4, §8.6 | Completed | 固定 plan skeleton、evidence/action 引用 |
| T029 A1 LLM-assisted Q&A/Planner | §18A.3, §8.5, §18A.4 | Completed | provider-neutral wrapper、bounded retry、fallback to A0 |
| T030 Analyst Template-vs-LLM Eval | §18A.8 | Completed | A0 9/9、A1 final 9/9 但 fallback 5/9；recommendation = keep_A0；ADR-016 |

A1 LLM-assisted wrappers 已完成（T029）但 T030 对照结论为 keep_A0。A1 保留为受控实验组件，未自动进入主线。这不是遗漏，是 SPEC §5.6.1 对照原则的严格执行结果。

---

## 6. M1.7 — Natural Language Entry

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T031 NL Intent Parser | §6.2.5, §7.2 M1.7 | Completed | 5 类意图、segment_filter、time_window、needs_clarification、unsupported 拒绝 |

---

## 7. M2 — Semi-synthetic + Ablation + Ambiguity Explainer

| Task | SPEC 参考章节 | 状态 | 说明 |
|------|-------------|------|------|
| T032 public_dataset_etl | §12 Tier B, §13.3 | Completed | CSV/YAML 映射、聚合、schema 校验、不下载大数据 |
| T033 semi-synthetic injection | §12 Tier B, §13.4, §13.5 | Completed | CVR drop/tracking hard+partial/traffic mix shift、hidden ground truth 分离 |
| T034 classifier baseline | §22, §28 M2-Step26 | Completed | deterministic fit/predict、leakage protection、eval summary |
| T035 three-way ablation runner | §22, §28 M2-Step26 | Completed | M0/M0.5/M1 对比、statistical tests、calibration、tail risk |
| T036 Ambiguity Explainer | §18A.6, §8.8, §30.6 | Completed | 四种 conflict pattern、multi-hypothesis、forbidden causal、safe action、verifier |

M2 当前 ROADMAP 全部 5 个任务已完成。SPEC §18A.6 和 §8.8 的验收标准满足。

---

## 8. 额外插拔任务（非 ROADMAP 主线编号）

| Task | 状态 | 说明 |
|------|------|------|
| T023.5 M0/M1/M1.2 Milestone Review + Demo Prep | Completed | 复盘、README、Demo Guide、Architecture Overview |
| T023.6 Demo Rehearsal | Completed | 3 case summary、demo script、talking points |
| T023.7 Pre-demo Setup Fix | Completed | README/Demo Guide 可靠性改进 |
| T023.8 DeepSeek Provider Adapter | Completed | 可选 provider adapter；不接入诊断主线；不默认启用 |

T023.8 是 optional provider adapter，仅用于受约束 LLM 报告渲染（T021），不参与诊断逻辑、不修改 evidence_status、不自由生成 claim/action。

---

## 9. SPEC 长期需求状态（不属于当前 ROADMAP）

以下 SPEC 章节描述的内容属于第二阶段/第三阶段，不属于 T001-T036 ROADMAP：

| SPEC 领域 | 章节参考 | 当前状态 | 说明 |
|-----------|---------|---------|------|
| Review UI | §7.3, §28 M2 | Not Yet | 需要 Streamlit/Web UI；Post-T036 Track C |
| action_log / action_review | §7.3 | Not Yet | 需要真实或模拟 action feedback |
| SQLite / Postgres 持久化 | §7.3 | Not Yet | 当前 in-memory；轻量存储是 Track B/C |
| attribution delay checker | §7.3 | Not Yet | 归因延迟场景；Post-T036 T053 |
| seasonality-aware baseline | §7.3 | Not Yet | weekday/holiday baseline；Post-T036 T054 |
| alert consolidation | §28 M2-Step28 | Not Yet | CPA_SPIKE + CVR_DROP 合并；Post-T036 |
| multi_factor / conflicting 分离 | §28 M2-Step28 | Not Yet | Conflict Handler；Post-T036 |
| creative fatigue case | §28 M2-Step28 | Not Yet | 低样本/fatigue 特殊 case |
| Streamlit demo (full) | §28 M2-Step29 | Not Yet | 完整 demo UI；Post-T036 Track C T052 |
| budget_impact_estimator | §7.3 | Not Yet | 方向性、not-causal；第二阶段 |
| experiment_planner | §7.3 | Not Yet | 需要真实实验反馈 |
| ClickHouse / Grafana / Metabase | §15 | Not Yet | 重型基建；第三阶段 |
| LangGraph orchestration | §7.3 | Not Yet | 复杂编排；第三阶段可选 |
| RAG / Graph Memory | §7.3 | Not Yet | 需要 reviewed case memory |
| Historical Case Adaptation | §5.6 | Not Yet | 需要 reviewed case memory |
| Creative Refresh Brief | §5.6 | Not Yet | M3 以后 |
| Batch Summary | §5.6 | Not Yet | 需要多个 case 和 review log |
| Action Review Summarizer | §5.6 | Not Yet | 需要真实或模拟 action feedback |
| real long-tail validation | §5.3, §7.4 | Not Yet | 第三阶段真实数据 |
| real read-only ad data | §7.4 | Not Yet | 第三阶段 |

---

## 10. 部分完成 / 有 Caveat 的项目

| 项目 | 当前状态 | Caveat |
|------|---------|--------|
| Ambiguity Explainer (T036) | Completed, verifier local | 验证逻辑在 ambiguity_explainer.py 内部实现，复用 analyst_verifier 共享常量；但尚未整合为 AnalystVerifier 共享接口。Post-T036 Track B T042 计划整理 |
| A1 LLM-assisted Q&A/Planner | Completed, not in mainline | T029 实现已完成，T030 对照结论保持 A0；A1 保留为受控实验组件 |
| DeepSeek adapter (T023.8) | Completed, optional | 不默认启用，不参与诊断主线，真实调用可能产生费用 |
| RG2-full (T024/T025) | Conditionally Skipped | 触发条件未满足；ADR-015 明确记录决定 |
| Pre-registration files | Not Yet | SPEC §22.3 提到 M0 rules freeze pre-registration；当前 evaluation harness 有 frozen golden cases 但没有独立的 pre-registration YAML |
| More realistic public dataset | Not Yet | 当前只有最小 CSV mapping fixture；SPEC §12 提到 Criteo/iPinYou/Avazu 真实分布底座，T032 实现了 ETL 框架但只有最小测试 fixture |
| Confuser / ambiguous families (held-out) | Not Yet | SPEC §12 提到 Tier B confuser/ambiguous families + held-out；当前 T033 实现了注入框架，T035 实现了 ablation runner，但没有独立的 confuser family 生成 |
| LLM Control Layer (M1 ablation) | Offline mock only | T035 ablation runner 包含 M1 LLM-style variant slot，使用 conservative offline fake；真实 LLM provider 需要可选 adapter（如 T023.8） |

---

## 11. 关键结论

1. **T001-T036 current ROADMAP mainline 全部完成。**
2. **T024/T025 是条件跳过，不是遗漏。** RG2-full 触发条件明确记录在 DECISIONS ADR-015。
3. **A1 LLM Analyst 没有进入主线。** T030 对照结论为 keep_A0（ADR-016），A1 保留为受控实验。
4. **DeepSeek adapter 是 optional provider。** 不接入诊断主线。
5. **T036 Ambiguity Explainer 已完成但 verifier 尚未整合到共享 AnalystVerifier。** 这是 Track B T042 的工作。
6. **当前项目不等于 SPEC 全部长期需求完成。** Review UI、持久化、归因延迟、季节性 baseline、更多真实数据底座、Streamlit、SQLite/Postgres 等都属于第二/第三阶段。
7. **Negative result 是有效结论。** A0 保持主线、M1 LLM-style offline mock 是项目设计原则的严格执行结果。

---

## 12. 推荐后续动作

按 Post-T036 ROADMAP Track A：

```text
T037 (本任务) -> T038 Final Milestone Review -> T039 Resume Positioning -> T040 CLI Demo -> T041 Acceptance Packet
```

Track B 和 Track C 在 Track A 完成后按需选择。