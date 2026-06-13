# PROGRESS.md

> 跨窗口交接文件。任何新会话必须先读本文件，了解项目做到哪一步。
>
> 每个任务结束必须更新本文件。没有更新 PROGRESS.md，不算任务完成。

---

## 0. 当前状态摘要

```text
项目名称：AdOps Diagnosis Agent
当前权威规格：SPEC.md（Integrated DevReady）
当前阶段：准备开发 / M0 尚未开始
当前任务：待执行 T001 初始化项目目录结构
当前主线：M0 Rules-only Core MVP
当前原则：先做无 LLM 的、可测试的、可解释的诊断闭环；M1.2+ 不得漏进 M0；Analyst LLM 必须 template-vs-LLM 对照
```

本版 关键新增：

```text
M1.2：Rule Governance Foundation
M1.5：Diagnosis Q&A + Investigation Planner
M1.7：NL Intent Parser
M2：Semi-synthetic + Ablation + Ambiguity Explainer
```

---

## 1. 必读文件状态

```text
[ ] SPEC.md 已放入项目根目录，并且内容为 Integrated DevReady
[ ] CLAUDE.md 已放入项目根目录
[ ] ROADMAP.md 已放入项目根目录
[ ] PROGRESS.md 已放入项目根目录
[ ] DECISIONS.md 已放入项目根目录
[ ] GLOSSARY.md 已放入项目根目录
[ ] SESSION_REVIEW_TEMPLATE.md 已放入项目根目录
```

> 新窗口必须先读以上 7 个文件，再提出计划。

---

## 2. 已完成任务

目前尚未开始代码开发。

```text
无。
```

---

## 3. 当前任务

```text
Task ID：T001
任务名称：初始化项目目录结构
所属阶段：M0-A 项目骨架与基础设施
状态：未开始
```

### T001 目标

```text
建立项目基础目录；
配置最小 Python 包结构；
建立 tests 目录；
不写业务逻辑；
不接 LLM；
不做 UI；
不碰真实数据。
```

### T001 预计允许修改

```text
pyproject.toml
README.md
src/adops_agent/__init__.py
src/adops_agent/...（只建空目录和 __init__.py）
tests/test_imports.py
```

---

## 4. 下一步

下一次 AI coding 会话应执行：

```text
1. 阅读 SPEC.md、CLAUDE.md、ROADMAP.md、PROGRESS.md、DECISIONS.md、GLOSSARY.md、SESSION_REVIEW_TEMPLATE.md。
2. 不立刻改代码。
3. 先向 owner 复述当前状态。
4. 提出 T001 的实施计划。
5. 等 owner 批准后再执行。
```

---

## 5. 最近一次任务记录

```text
暂无。项目尚未进入第一轮代码任务。
```

---

## 6. 最近一次教学复盘状态

```text
最近任务：无
复盘状态：未开始
```

复盘检查项：

```text
[ ] 已按照 SESSION_REVIEW_TEMPLATE.md 完成教学复盘
[ ] owner 已理解本轮改动
[ ] owner 能复述本轮模块的输入/输出/作用
[ ] 新术语已更新到 GLOSSARY.md
[ ] 新设计取舍已更新到 DECISIONS.md
[ ] 已运行测试并展示输出
[ ] 已 git commit
```

建议以后保存复盘到：

```text
docs/session_reviews/TXXX_task_name_review.md
```

---

## 7. 当前文件结构

预期初始结构：

```text
adops-diagnosis-agent/
  SPEC.md
  CLAUDE.md
  ROADMAP.md
  PROGRESS.md
  DECISIONS.md
  GLOSSARY.md
  SESSION_REVIEW_TEMPLATE.md
```

T001 完成后预期新增：

```text
adops-diagnosis-agent/
  pyproject.toml
  README.md
  src/
    adops_agent/
      __init__.py
  tests/
    test_imports.py
```

M1.2 后预期新增：

```text
configs/rules/
  rule_registry.yaml
  evidence_status_rules.yaml
  reliability_rules.yaml
  conflict_rules.yaml
  action_relevance_rules.yaml
src/adops_agent/rules/
  rule_registry.py
  rule_loader.py
  rule_linter.py
  policy_engine.py
  rule_diff.py
```

M1.5 / M1.7 / M2 后预期新增：

```text
src/adops_agent/analyst/
  intent_parser.py
  diagnosis_qa.py
  investigation_planner.py
  ambiguity_explainer.py
  evidence_selector.py
  analyst_schemas.py
  analyst_verifier.py
```

---

## 8. 已知问题 / 阻塞

```text
当前无代码阻塞。
需要 owner 决定：使用 pyproject.toml 还是 requirements.txt；推荐 pyproject.toml。
```

---

## 9. Owner 理解状态

当前 owner 需要理解的内容：

```text
1. SPEC.md 是唯一权威规格，并且现在应该使用 本版。
2. CLAUDE.md 约束 AI 行为。
3. ROADMAP.md 决定每轮做什么。
4. PROGRESS.md 用于换窗口续上下文。
5. DECISIONS.md 记录为什么这样做。
6. GLOSSARY.md 记录术语。
7. SESSION_REVIEW_TEMPLATE.md 保证每轮开发结束后 owner 能理解本轮所有改动。
8. 本版新增 Rule Governance，不是让规则消失，而是让规则可配置、可测试、可追踪。
9. 本版新增 LLM Analyst，不是让 LLM 决策，而是让 LLM 做受约束交互解释。
```

---

## 10. 更新模板

每轮结束后，把下面模板复制到“最近一次任务记录”中：

```text
## Session YYYY-MM-DD / TXXX

任务：
状态：完成 / 未完成 / 阻塞
所属阶段：M0 / M1 / M1.2 / M1.5 / M1.7 / M2
对应 SPEC：
对应 ROADMAP：

本轮完成：
- 

修改文件：
- 

测试命令：
- 

测试结果：
- 

教学复盘：
- [ ] 已按 SESSION_REVIEW_TEMPLATE.md 完成
- [ ] owner 已理解
- [ ] 复盘已保存到 docs/session_reviews/...

新术语：
- 无 / 已写入 GLOSSARY.md

新决策：
- 无 / 已写入 DECISIONS.md

下一步：
- 

Git commit：
- 
```
