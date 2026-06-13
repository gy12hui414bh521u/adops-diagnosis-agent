# PROGRESS.md

> 跨窗口交接文件。任何新会话必须先读本文件，了解项目做到哪一步。
>
> 每个任务结束必须更新本文件。没有更新 PROGRESS.md，不算任务完成。

---

## 0. 当前状态摘要

```text
项目名称：AdOps Diagnosis Agent
当前权威规格：SPEC.md（Integrated DevReady）
当前阶段：M0 — Rules-only Core MVP
当前任务：待执行 T002 配置 Python 测试环境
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

### Session 2026-06-13 / T001

任务：初始化项目目录结构
状态：完成
所属阶段：M0-A 项目骨架与基础设施
对应 SPEC：§17A.3 模块边界；§21 目录结构
对应 ROADMAP：T001

本轮完成：
- 创建 pyproject.toml 项目配置文件
- 建立 src/adops_agent/ 下 8 个子包（data, tools, evidence, control, runbooks, agent, evaluation + 顶层）
- 每个子包有极简 __init__.py（只含 docstring，无业务逻辑）
- 创建 tests/test_imports.py（8 个 import smoke test）
- 安装开发依赖（pandas, numpy, pyyaml, pytest, pytest-cov）
- 所有 8 个测试通过
- 未创建 analyst/、rules/、configs/、Streamlit、LLM、真实数据相关目录

修改文件：
- pyproject.toml（新增）
- README.md（未修改）
- src/adops_agent/__init__.py（新增）
- src/adops_agent/data/__init__.py（新增）
- src/adops_agent/tools/__init__.py（新增）
- src/adops_agent/evidence/__init__.py（新增）
- src/adops_agent/control/__init__.py（新增）
- src/adops_agent/runbooks/__init__.py（新增）
- src/adops_agent/agent/__init__.py（新增）
- src/adops_agent/evaluation/__init__.py（新增）
- tests/test_imports.py（新增）

测试命令：python -m pytest tests/test_imports.py -v
测试结果：8 passed in 0.10s

教学复盘：已保存到 docs/session_reviews/T001_init_project_structure_review.md
新术语：无
新决策：无
Git commit：T001: initialize project structure

---

## 3. 当前任务

```text
Task ID：T002
任务名称：配置 Python 测试环境
所属阶段：M0-A 项目骨架与基础设施
状态：未开始
```

### T002 目标

```text
配置 pytest，使后续每个模块都能独立测试。
```

### T002 预计允许修改

```text
pyproject.toml（可能需要微调 pytest 配置）
pytest.ini（可选）
tests/test_imports.py（可能增强）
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

## Session 2026-06-13 / T001

任务：初始化项目目录结构
状态：完成
所属阶段：M0-A
对应 SPEC：§17A.3；§21
对应 ROADMAP：T001

本轮完成：
- pyproject.toml（项目配置）
- 8 个 adops_agent 子包 + 空 __init__.py
- tests/test_imports.py（8 个 smoke tests）
- pip install -e ".[dev]" 成功
- 8/8 tests passed

修改文件：
- pyproject.toml（新增）
- src/adops_agent/__init__.py（新增）
- src/adops_agent/data/__init__.py（新增）
- src/adops_agent/tools/__init__.py（新增）
- src/adops_agent/evidence/__init__.py（新增）
- src/adops_agent/control/__init__.py（新增）
- src/adops_agent/runbooks/__init__.py（新增）
- src/adops_agent/agent/__init__.py（新增）
- src/adops_agent/evaluation/__init__.py（新增）
- tests/test_imports.py（新增）

测试命令：python -m pytest tests/test_imports.py -v
测试结果：8 passed in 0.10s

教学复盘：
- [x] 已按 SESSION_REVIEW_TEMPLATE.md 完成
- [x] owner 已理解
- [x] 复盘已保存到 docs/session_reviews/T001_init_project_structure_review.md

新术语：无
新决策：无

下一步：T002 配置 Python 测试环境

Git commit：T001: initialize project structure

---

## 6. 最近一次教学复盘状态

```text
最近任务：T001 初始化项目目录结构
复盘状态：已保存到 docs/session_reviews/T001_init_project_structure_review.md
```

复盘检查项：

```text
[x] 已按照 SESSION_REVIEW_TEMPLATE.md 完成教学复盘
[x] owner 已理解本轮改动
[x] owner 能复述本轮模块的输入/输出/作用
[x] 新术语已更新到 GLOSSARY.md（本轮无新术语）
[x] 新设计取舍已更新到 DECISIONS.md（本轮无新决策）
[x] 已运行测试并展示输出
[ ] 已 git commit（待执行）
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

T001 完成后实际结构：

```text
E:\project4-ad-optimizer\
  SPEC.md
  CLAUDE.md
  ROADMAP.md
  PROGRESS.md
  DECISIONS.md
  GLOSSARY.md
  SESSION_REVIEW_TEMPLATE.md
  README.md
  pyproject.toml
  src/
    adops_agent/
      __init__.py          (含 __version__)
      data/
        __init__.py
      tools/
        __init__.py
      evidence/
        __init__.py
      control/
        __init__.py
      runbooks/
        __init__.py
      agent/
        __init__.py
      evaluation/
        __init__.py
  tests/
    test_imports.py
```

注意：analyst/、rules/、configs/ 目录未创建（属于 M1.2/M1.5 范围）。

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
