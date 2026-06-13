# ROADMAP.md

> 本文件把 `SPEC.md` 拆成小任务。AI 每次只能做一个任务。每个任务都必须可单独验收、可测试、可解释、可提交。
>
> 任务完成 = 代码/文档完成 + 测试通过 + PROGRESS 更新 + 必要 DECISIONS/GLOSSARY 更新 + 教学复盘完成 + owner 理解。

---

## 0. 全局任务规则

每个任务必须遵守：

```text
1. 只做当前任务，不提前做下一个任务。
2. 只修改“允许修改”的文件。
3. 如需修改范围外文件，先问 owner。
4. 每个代码任务必须有测试或可运行验证。
5. 每个任务结束必须按 SESSION_REVIEW_TEMPLATE.md 完成教学复盘。
6. 每个任务结束必须更新 PROGRESS.md。
7. 如有新设计取舍，更新 DECISIONS.md。
8. 如有新术语，更新 GLOSSARY.md。
9. owner 不能复述本轮内容时，不进入下一个任务。
10. 一任务一 git commit。
```

---

## 1. 当前阶段总览

```text
当前主线：M0 Rules-only Core MVP
当前目标：先做一个无 LLM 的、可测试的、结构化 evidence 诊断闭环。
暂不做：LLM control、LLM Analyst、完整 Rule Governance、LangGraph、ClickHouse、真实 API、真实公开数据集 ETL、Streamlit 完整 UI。
```

阶段顺序：

```text
M0：纯合成 + rules-only + tools + evidence + claims + action allowlist + tests
M1：受约束 LLM report writer + report verifier
M1.2：Rule Governance Lite（Full 条件触发）
M1.5：Diagnosis Q&A + Investigation Planner（template-first + LLM 对照）
M1.7：Natural Language Entry / NL Intent Parser
M2：半合成公开数据底座 + 三方 ablation + Ambiguity Explainer
第二阶段：更多 runbooks、review UI、Postgres、归因延迟等
第三阶段：真实只读数据、case memory、可选 LangGraph/ClickHouse
```

---

# M0 — Rules-only Core MVP

## M0-A. 项目骨架与基础设施

### T001 初始化项目目录结构

目标：建立项目基础目录，先不写业务逻辑。

允许修改：

```text
pyproject.toml
README.md
src/adops_agent/__init__.py
src/adops_agent/...（只建空目录和 __init__.py）
tests/test_imports.py
```

不允许修改：

```text
SPEC.md
业务逻辑模块的复杂实现
LLM 相关模块
Streamlit UI
真实数据相关代码
```

完成标准：

```text
项目目录存在；
src/adops_agent 可被 Python import；
tests 目录存在；
基础测试可运行；
更新 PROGRESS.md；
按 SESSION_REVIEW_TEMPLATE.md 完成教学复盘；
owner 能复述项目目录每一层的作用。
```

建议测试：

```bash
python -m pytest
```

---

### T002 配置 Python 测试环境

目标：配置 pytest，使后续每个模块都能独立测试。

允许修改：

```text
pyproject.toml
pytest.ini（可选，如果不放 pyproject）
tests/test_imports.py
```

完成标准：

```text
pytest 能运行；
至少有一个 import smoke test；
测试输出被展示；
更新 PROGRESS.md；
如出现 pytest/import/path 等新术语，更新 GLOSSARY.md；
完成教学复盘。
```

owner 需要理解：

```text
pytest 是什么；
为什么先配置测试；
为什么测试是 AI 开发的控制手段。
```

---

### T003 定义 daily_ad_metrics schema

目标：定义本项目最核心的数据表结构，但不生成数据。

允许修改：

```text
src/adops_agent/data/metrics_schema.py
src/adops_agent/data/__init__.py
tests/test_metrics_schema.py
GLOSSARY.md（如新增 schema/DataFrame 字段解释）
```

完成标准：

```text
定义 daily_ad_metrics 所需字段；
字段包括 date/campaign_id/impressions/clicks/cost/reported_conversions/revenue 等 MVP 必要字段；
明确 true_conversions 只用于 synthetic/eval，不默认暴露给 runtime；
有字段校验测试；
完成教学复盘；
owner 能说出一行 daily_ad_metrics 代表什么。
```

---

## M0-B. 数据生成与 baseline

### T004 实现最小 Synthetic Env 数据生成

目标：生成最小可用的 synthetic daily_ad_metrics，用于后续工具测试。

允许修改：

```text
src/adops_agent/data/synthetic_env.py
src/adops_agent/data/metrics_table.py
tests/test_synthetic_env.py
```

不允许做：

```text
不做复杂 latent variable；
不做半合成公开数据；
不做 Streamlit；
不做 LLM。
```

完成标准：

```text
能生成至少 1 个 campaign、若干天的 daily metrics；
包含 impressions/clicks/cost/reported_conversions/revenue；
能生成一个 clean case；
测试验证字段存在、行数正确、基本值合理；
完成教学复盘；
owner 能解释 synthetic env 为什么存在。
```

---

### T005 实现 CPA Spike clean scenario

目标：在 synthetic env 中生成一个简单 CPA_SPIKE 场景。

允许修改：

```text
src/adops_agent/data/scenario_generator.py
src/adops_agent/data/synthetic_env.py
tests/test_scenario_generator.py
```

完成标准：

```text
生成 baseline window 和 current window；
current window 的 CPA 明显高于 baseline；
隐藏 ground truth 与 runtime data 分离；
测试验证 scenario 可复现；
完成教学复盘；
owner 能解释 baseline/current/ground truth 的区别。
```

---

### T006 实现 blind baseline 计算

目标：实现不依赖 injection window 的 baseline 计算。

允许修改：

```text
src/adops_agent/data/baseline.py
tests/test_baseline.py
```

完成标准：

```text
current_window = 最近 N 天；
baseline_window = current 之前 trailing N 天；
不能使用 scenario_id / injection_window / ground truth；
测试覆盖正常、天数不足、日期排序；
完成教学复盘；
owner 能解释为什么 baseline 不能看注入窗口。
```

---

## M0-C. Tools 层

### T007 实现 metric_calculator

目标：计算基础广告指标并输出结构化 evidence。

允许修改：

```text
src/adops_agent/tools/metric_calculator.py
tests/test_metric_calculator.py
```

完成标准：

```text
支持 CTR = clicks / impressions；
支持 CPC = cost / clicks；
支持 CVR = reported_conversions / clicks；
支持 CPA = cost / reported_conversions；
支持 ROAS = revenue / cost；
能处理除零；
输出 evidence_id、sample_size、current/baseline values；
pytest 通过；
完成教学复盘；
owner 能自己写出 CTR/CVR/CPA 公式。
```

---

### T008 实现 anomaly_detector

目标：基于 current vs blind baseline 生成结构化 alert evidence。

允许修改：

```text
src/adops_agent/tools/anomaly_detector.py
tests/test_anomaly_detector.py
```

完成标准：

```text
能检测 CPA_SPIKE；
输出 alert_type、current_value、baseline_value、change_pct、severity、recommended_runbook；
不声称统计显著性；
支持最小样本保护；
测试覆盖正常异常、无异常、低样本；
完成教学复盘。
```

---

### T009 实现 metric_driver_analyzer

目标：拆解 CPA_SPIKE 是由 CPC 上升还是 CVR 下降解释。

允许修改：

```text
src/adops_agent/tools/metric_driver_analyzer.py
tests/test_metric_driver_analyzer.py
```

完成标准：

```text
能识别 CPA↑ + CVR↓ + CPC稳定 → metric_driver=CVR_DROP；
能识别 CPA↑ + CPC↑ → metric_driver=CPC_INCREASE；
输出 metric_driver 而不是 confirmed cause；
测试覆盖至少 3 个 driver case；
完成教学复盘；
owner 能解释 metric_driver 不等于真实因果。
```

---

### T010 实现 data_quality_checker

目标：检查 reported_conversions 是否存在 tracking/data quality 风险。

允许修改：

```text
src/adops_agent/tools/data_quality_checker.py
tests/test_data_quality_checker.py
```

完成标准：

```text
能识别 reported_conversions=0 或异常下降；
输出 data_quality_status；
tracking_suspected 时标记 data_quality_blocked 候选；
测试覆盖正常、硬失败、部分异常；
完成教学复盘；
owner 能解释为什么数据质量优先于优化建议。
```

---

### T011 实现 segment_analyzer 基础版

目标：按 device/creative/audience 维度定位异常贡献，但不声称因果。

允许修改：

```text
src/adops_agent/tools/segment_analyzer.py
tests/test_segment_analyzer.py
```

完成标准：

```text
能按 device 分组比较 current vs baseline；
输出 top_contributor、contribution、sample_size、reliability；
低样本时不输出强定位；
测试覆盖 dominant segment 和 low sample；
完成教学复盘。
```

---

### T012 实现 reliability_scorer

目标：根据样本量、数据质量、工具冲突，给 evidence 打 reliability。

允许修改：

```text
src/adops_agent/tools/reliability_scorer.py
configs/evidence_rules.yaml
tests/test_reliability_scorer.py
```

完成标准：

```text
支持 high/medium/low；
规则写入 evidence_rules.yaml；
LLM 不参与 reliability 打分；
测试覆盖样本充足、低样本、数据质量可疑；
完成教学复盘。
```

---

## M0-D. Evidence / Claim / Action

### T013 实现 Evidence Store

目标：收集所有 tool 输出，保证 evidence_id 可追踪。

允许修改：

```text
src/adops_agent/evidence/evidence_store.py
tests/test_evidence_store.py
```

完成标准：

```text
支持添加 evidence；
支持按 evidence_id 查找；
防重复 id；
只保存 runtime-visible evidence；
测试通过；
完成教学复盘。
```

---

### T014 实现 Claim Templates 与 Claim Builder

目标：核心 claim 由模板生成，不让 LLM 自由写数值方向。

允许修改：

```text
configs/claim_templates.yaml
src/adops_agent/evidence/claim_builder.py
src/adops_agent/evidence/claim_templates.py
tests/test_claim_builder.py
```

完成标准：

```text
claim 引用 supporting_evidence_ids；
数值和方向来自 evidence；
无匹配模板时输出 unsupported_pattern；
测试覆盖 CVR driver claim、tracking blocked claim、unsupported claim；
完成教学复盘。
```

---

### T015 实现 Safe Action Catalog 与 Action Selector

目标：只允许输出低风险、可评测的安全动作。

允许修改：

```text
configs/action_catalog.yaml
src/adops_agent/evidence/action_catalog.py
src/adops_agent/evidence/action_selector.py
tests/test_action_selector.py
```

完成标准：

```text
支持 check_tracking_setup、check_conversion_mapping、extend_observation_window、do_not_execute_budget_change 等；
禁止 pause_campaign、increase_budget、decrease_budget 等真实执行动作；
data_quality_blocked 时必须阻止预算类动作；
测试覆盖 allowlist 和 forbidden action；
完成教学复盘。
```

---

## M0-E. Runbooks / Workflow / Evaluation

### T016 实现 CPA Spike Runbook

目标：把 tools 串成一个固定 CPA_SPIKE 诊断流程。

允许修改：

```text
src/adops_agent/runbooks/cpa_spike.py
src/adops_agent/control/state.py
tests/test_cpa_spike_runbook.py
```

完成标准：

```text
Runbook 顺序固定：driver → data_quality → segment → reliability；
不使用 LLM planner；
能产出 evidence_store、claims、safe_actions、evidence_status 候选；
测试通过；
完成教学复盘。
```

---

### T017 实现 Tracking Health / Fallback Runbook

目标：数据质量异常优先走 tracking 排查；未知/低样本走 fallback。

允许修改：

```text
src/adops_agent/runbooks/tracking_health.py
src/adops_agent/runbooks/fallback.py
tests/test_tracking_health_runbook.py
tests/test_fallback_runbook.py
```

完成标准：

```text
reported_conversions=0 时优先 data_quality_blocked；
未知模式输出 insufficient_data 或 needs_human_review；
不推荐预算调整；
测试通过；
完成教学复盘。
```

---

### T018 实现 Report Template 与 Report Verifier 基础版

目标：不用 LLM 也能生成可读诊断报告，并验证报告没有越界。

允许修改：

```text
src/adops_agent/agent/report_writer.py
src/adops_agent/agent/report_verifier.py
tests/test_report_writer.py
tests/test_report_verifier.py
```

完成标准：

```text
报告由 claims / actions / evidence 渲染；
Verifier 检查 evidence_id、action_id、禁止因果措辞；
不接 LLM；
测试通过；
完成教学复盘。
```

---

### T019 实现 M0 Workflow Runner

目标：跑通 synthetic data → alert → runbook → evidence → claim → action → report。

允许修改：

```text
src/adops_agent/control/rules_control.py
src/adops_agent/control/evidence_gate.py
src/adops_agent/workflow.py
tests/test_m0_workflow.py
```

完成标准：

```text
能对 CPA_SPIKE clean case 产出完整诊断；
runtime 不读取 ground truth；
claim/action/report 都能通过 verifier；
测试通过；
完成教学复盘。
```

---

### T020 实现 M0 Evaluation Harness

目标：用 golden_cases / acceptable_outputs 自动评测 M0。

允许修改：

```text
src/adops_agent/evaluation/golden_cases.json
src/adops_agent/evaluation/acceptable_outputs.json
src/adops_agent/evaluation/eval_workflow.py
src/adops_agent/evaluation/eval_actions.py
src/adops_agent/evaluation/eval_leakage.py
tests/test_eval_workflow.py
```

完成标准：

```text
能评测 tracking-first、action safety、claim grounding、leakage；
能输出 pass/fail summary；
测试通过；
完成教学复盘。
```

---

# M1 — Controlled LLM Report Writer

### T021 实现受约束 LLM Report Writer

目标：在不改变诊断结论的前提下，让 LLM 只做报告润色。

允许修改：

```text
src/adops_agent/agent/llm_report_writer.py
src/adops_agent/agent/prompts.py
src/adops_agent/agent/schemas.py
tests/test_llm_report_writer_schema.py
```

完成标准：

```text
LLM 输入只能包含 claims/evidence/actions；
输出必须符合 schema；
失败可 retry/fallback；
Report Verifier 能拦截新增事实；
测试至少覆盖 mock LLM 输出；
完成教学复盘。
```

---

# M1.2 — Rule Governance Lite（Full 条件触发）

> 当前规则：M1.2 默认只做 RG1-lite；完整 Rule Linter / Rule Diff / Registry 只有在规则数量 > 20、规则频繁变更、安全测试失败，或 owner 明确选择展示型治理框架时才做。不要为了十几条规则提前造企业级框架。

### T022 建立 Rule Catalog Lite + Policy Engine Lite

目标：把少量最关键、最稳定的业务判断从散落代码收敛到统一入口，但不造完整规则平台。

允许修改：

```text
configs/rules/evidence_status_rules.yaml
configs/rules/action_relevance_rules.yaml
src/adops_agent/rules/rule_loader.py
src/adops_agent/rules/policy_engine.py
tests/test_rule_loader.py
tests/test_policy_engine.py
```

完成标准：

```text
只迁移 tracking blocks budget、low sample、action relevance 等少量规则；
PolicyEngine 是 evidence_status / allowed_actions / blocked_actions 的统一入口；
输出 matched_rule_ids / policy_trace；
golden cases 不退化；
测试通过；
完成教学复盘。
```

---

### T023 实现 Rule Governance Trigger Check

目标：判断是否真的需要进入 RG2-full，而不是默认继续造框架。

允许修改：

```text
src/adops_agent/rules/governance_trigger.py
tests/test_governance_trigger.py
DECISIONS.md（记录是否进入 RG2-full 的取舍）
```

完成标准：

```text
能根据 active_rules_count、weekly_rule_changes、safety_failures、owner_showcase_choice 判断是否进入 RG2-full；
默认规则少于等于 20 且没有频繁变更时，不进入 RG2-full；
测试通过；
完成教学复盘。
```

---

### T024（条件触发）实现 Rule Registry + Rule Linter

触发条件：T023 判断进入 RG2-full 后才允许做。

允许修改：

```text
configs/rules/rule_registry.yaml
src/adops_agent/rules/rule_registry.py
src/adops_agent/rules/rule_linter.py
tests/test_rule_registry.py
tests/test_rule_linter.py
```

完成标准：

```text
每条规则有 rule_id / owner / version / priority / required_tests；
检查非法 evidence_status、悬空 action_id、缺失 required_tests、重复 priority；
测试通过；
完成教学复盘。
```

---

### T025（条件触发）实现 Rule Diff Report

触发条件：T023 判断进入 RG2-full 后才允许做。

允许修改：

```text
src/adops_agent/rules/rule_diff.py
src/adops_agent/evaluation/eval_rule_diff.py
tests/test_rule_diff.py
```

完成标准：

```text
输出 changed_cases / new_failures / fixed_failures；
输出 evidence_status changes / action changes / safety metrics；
没有 diff report 不允许合并 RG2-full 规则变更；
测试通过；
完成教学复盘。
```

---

# M1.5 — Analyst Layer P0 Candidate（template-first + LLM 对照）

> 当前规则：Q&A / Planner 不能因为是“交互层”就免于对照。必须先做模板版 A0，再做 LLM 辅助版 A1，并用轻量评测比较。A1 打不过 A0 时，主线保留模板版。

### T026 实现 Analyst Schemas + Analyst Verifier

目标：先定义 Q&A / Planner 的输入输出契约和验证器。

允许修改：

```text
src/adops_agent/analyst/analyst_schemas.py
src/adops_agent/analyst/analyst_verifier.py
tests/test_analyst_verifier.py
```

完成标准：

```text
定义 DiagnosisQAInput/Output；
定义 InvestigationPlanInput/Output；
验证 evidence_id 存在；
验证 action_id 来自 safe_actions；
禁止 confirmed root cause 和 forbidden action；
测试通过；
完成教学复盘。
```

---

### T027 实现 Evidence Selector + A0 Template Diagnosis Q&A

目标：不用 LLM 也能回答高频追问，作为 Analyst baseline。

允许修改：

```text
src/adops_agent/analyst/evidence_selector.py
src/adops_agent/analyst/diagnosis_qa_template.py
tests/test_diagnosis_qa_template.py
```

完成标准：

```text
高频问题使用模板回答；
回答必须引用 evidence_id；
无法回答时 answerability=unanswerable；
不得新增 evidence 外事实；
测试通过；
完成教学复盘。
```

---

### T028 实现 A0 Template Investigation Planner

目标：不用 LLM 也能把 safe_actions 转成面向运营人员的排查步骤。

允许修改：

```text
src/adops_agent/analyst/investigation_planner_template.py
tests/test_investigation_planner_template.py
```

完成标准：

```text
规则 skeleton 决定 action_id 顺序；
模板生成 title/why/risk_notes；
每一步必须绑定 evidence_id；
tracking case 必须包含 tracking 检查和预算保护动作；
测试通过；
完成教学复盘。
```

---

### T029 实现 A1 LLM-assisted Q&A / Planner

目标：在同一 evidence/claims/actions 上让 LLM 改善表达和覆盖率，但不能改诊断结论。

允许修改：

```text
src/adops_agent/analyst/diagnosis_qa_llm.py
src/adops_agent/analyst/investigation_planner_llm.py
tests/test_analyst_llm_contract.py
```

完成标准：

```text
LLM 只生成解释话术和组织结构；
不得修改 evidence_status / claims / safe_actions；
输出必须通过 AnalystVerifier；
失败 fallback 到 A0 模板；
测试通过；
完成教学复盘。
```

---

### T030 实现 Analyst Template-vs-LLM Evaluation

目标：比较 A0 template 与 A1 LLM-assisted，决定 A1 是否进入主线。

允许修改：

```text
src/adops_agent/evaluation/eval_analyst_ablation.py
evaluation/analyst_eval_cases.json
tests/test_eval_analyst_ablation.py
DECISIONS.md（记录 A1 是否进入主线）
```

完成标准：

```text
比较 answerability accuracy、citation accuracy、unsupported_claim_rate、action_allowlist_pass_rate；
记录 coverage / human usefulness score / fallback_rate / latency 或成本；
A1 安全指标不得差于 A0；
A1 若无明显增益，默认主线保留 A0；
测试通过；
完成教学复盘。
```

---

# M1.7 — Natural Language Entry

### T031 实现 NL Intent Parser

目标：把用户自然语言解析成结构化诊断请求。

允许修改：

```text
src/adops_agent/analyst/intent_parser.py
src/adops_agent/analyst/analyst_schemas.py
tests/test_intent_parser.py
```

完成标准：

```text
支持 CPA/CVR/CTR/ROAS/tracking 五类诊断意图；
输出 intent / metric / segment_filter / time_window / candidate_runbook / needs_clarification；
不输出 root_cause / evidence_status / action_ids；
unsupported 请求拒绝；
测试覆盖 50-100 条 query 的子集或 fixtures；
完成教学复盘。
```

---

# M2 — Semi-synthetic + Ablation + Ambiguity

### T032 实现 public_dataset_etl 最小版

目标：接入至少一个公开数据集抽样并统一到 daily_ad_metrics。

允许修改：

```text
src/adops_agent/data/public_dataset_etl.py
configs/public_dataset_etl.yaml
tests/test_public_dataset_etl.py
```

完成标准：

```text
支持本地抽样文件；
聚合 campaign × day；
输出 daily_ad_metrics；
不自动下载超大数据；
测试使用小 fixture；
完成教学复盘。
```

---

### T033 实现 semi-synthetic injection

目标：在真实底座上注入受控异常并保留 hidden ground truth。

允许修改：

```text
src/adops_agent/data/injection.py
configs/injection_configs.yaml
tests/test_injection.py
```

完成标准：

```text
支持 CVR drop、tracking hard/partial、traffic mix shift；
runtime data 与 ground truth 分离；
测试覆盖 leakage firewall；
完成教学复盘。
```

---

### T034 实现 M0.5 Small Classifier Baseline

目标：训练一个小模型 baseline，作为 LLM control 的强对照。

允许修改：

```text
src/adops_agent/control/classifier_control.py
src/adops_agent/evaluation/eval_classifier.py
tests/test_classifier_control.py
```

完成标准：

```text
输入 evidence features；
输出 evidence_status / confidence bucket；
train/test split 不泄漏；
结果写入 ablation summary；
完成教学复盘。
```

---

### T035 实现 Three-way Ablation Runner

目标：比较 M0 rules-only、M0.5 classifier、M1 LLM control。

允许修改：

```text
src/adops_agent/evaluation/ablation_runner.py
src/adops_agent/evaluation/statistical_tests.py
src/adops_agent/evaluation/eval_calibration.py
tests/test_ablation_runner.py
```

完成标准：

```text
同一 evidence_store 输入三套系统；
输出 driver/action/status/calibration/tail-risk 对比；
能报告 negative / neutral / positive result；
测试通过；
完成教学复盘。
```

---

### T036 实现 Ambiguity Explainer

目标：在 conflicting / multi_factor / weak signals 下生成多假设解释。

允许修改：

```text
src/adops_agent/analyst/ambiguity_explainer.py
tests/test_ambiguity_explainer.py
```

完成标准：

```text
每个 hypothesis 有 supporting_evidence_ids 和 counter_evidence_ids；
禁止 confirmed root cause；
next_check 来自 safe_action_catalog；
高风险冲突 recommended_status=needs_human_review；
测试通过；
完成教学复盘。
```

---

## 暂不进入 ROADMAP 的内容

```text
真实广告平台 API；
真实预算执行；
ClickHouse / Grafana / Metabase；
LangGraph orchestration；
RAG / Graph Memory；
Creative Refresh Brief；
Historical Case Adaptation；
Batch Summary；
Action Review Summarizer。
```
