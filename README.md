# AdOps Diagnosis Agent

> 当前文档状态：最终开发版。

# AdOps Diagnosis Agent

> 基于证据约束与消融评测的广告运营异常诊断系统。
>
> 当前根目录中的 `SPEC.md` 必须使用 最新内容。旧版 SPEC / 带版本号的 SPEC 文件只能归档，不能作为开发依据。

---

## 1. 项目一句话说明

本项目不是自动投广告系统，也不是 Google Ads / Meta Ads 替代品。它是一个 **rules-first、evidence-grounded 的广告异常诊断 Agent / Copilot 原型**：

```text
广告指标异常
  ↓
确定性 Tools 取证
  ↓
Runbooks 组织诊断流程
  ↓
Evidence / Claim / Safety 层约束结论和动作
  ↓
Rule Governance 管理规则增长
  ↓
LLM Analyst Layer 做受约束解释、追问、排查计划
  ↓
Evaluation / Ablation 判断 LLM 是否真的有价值
```

---

## 2. 当前开发状态

```text
当前权威规格：SPEC.md
当前阶段：准备开发 / M0 尚未开始
当前任务：T001 初始化项目目录结构
当前主线：M0 Rules-only Core MVP
当前原则：先做无 LLM、可测试、可解释、可评测的诊断闭环
```

---

## 3. 必读文件

每个新开发窗口必须先读：

```text
SPEC.md                    项目唯一权威规格
AGENTS.md                  AI / Codex 开发工作宪法
ROADMAP.md                 小任务路线图
PROGRESS.md                跨窗口进度交接
DECISIONS.md               设计决策记录
GLOSSARY.md                owner 可理解的术语表
SESSION_REVIEW_TEMPLATE.md 每轮教学复盘模板
```

---

## 4. 本版 相比旧版新增了什么

本版 不是简单补充，而是把新增能力放入主架构：

```text
1. M1.2 Rule Governance Foundation
   - Rule Registry
   - Rule Loader
   - Rule Linter
   - Policy Engine
   - Rule Diff Report

2. M1.5 LLM Analyst Layer P0
   - Diagnosis Q&A
   - Investigation Planner
   - Evidence Selector
   - Analyst Verifier

3. M1.7 Natural Language Entry
   - NL Intent Parser
   - 自然语言诊断入口

4. M2 Ambiguity Explainer
   - 冲突证据多假设解释
   - supporting / counter evidence
   - recommended_status
```

---

## 5. 最重要边界

```text
MVP 不接真实广告 API。
MVP 不做真实预算调整。
MVP 不做 LLM Tool Planner。
MVP 不做 LangGraph。
MVP 不做 ClickHouse。
MVP 优先 Python workflow + Pandas + CSV/JSON + pytest。
LLM 不算指标。
LLM 不自由生成核心数值 claim。
LLM 不自由生成 action。
claim 必须 evidence-grounded。
action 必须来自 Safe Action Allowlist。
runtime 不能读取 ground truth。
baseline 必须 blind。
LLM control layer 必须通过三方 ablation 才能进入主线。
```

---

## 6. 推荐启动命令

T001 完成前，项目可能还不能运行。T001 的目标只是建立项目骨架。

T001 之后，建议验证：

```bash
python -m pytest
```

---

## 7. owner 需要能复述

```text
这个项目先不追求“自动优化广告”，而是先做“广告异常诊断”。
它的核心不是让 LLM 自由发挥，而是让规则、工具、证据和评测先站稳。
本版新增的 Rule Governance 是为了避免规则越来越多后变成 if-else 地狱。
本版新增的 LLM Analyst 是为了做自然语言追问和排查计划，但不能改诊断结论。
```
