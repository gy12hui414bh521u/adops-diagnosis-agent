# T039 Session Review: README / Resume / Interview Positioning Polish

---

## 一、本轮任务总览

### 1. 本轮任务 ID

T039

### 2. 本轮任务标题

README / Resume / Interview Positioning Polish

### 3. 本轮任务属于哪个阶段

Track A — Project Closeout / Audit / Demo Polish

### 4. 本轮任务对应 SPEC.md 哪一节

不直接对应 SPEC 功能章节。对应 ROADMAP.md T039 任务定义，以及项目整体定位诚实性原则。

### 5. 本轮任务对应 ROADMAP.md 哪个任务

ROADMAP.md T039 README / Resume / Interview Positioning Polish

### 6. 本轮任务一句话总结

这轮把项目整理成适合简历和面试的定位文档，明确写了做什么、能展示什么、不能声称什么，并小范围调整了 README 的用词。

---

## 二、为什么要做这个任务

### 1. 它解决什么问题？

项目从 T001 到 T038 积累了大量技术模块，但没有一份面向简历/面试的定位文档。面试官或 recruiter 需要快速理解项目做的是什么、技术上有什么亮点、以及诚实的边界在哪里。

### 2. 如果不做这个任务，后面的模块会缺什么？

没有这份文档，owner 在简历和面试中可能：
- 遗漏亮点（ablation methodology、runtime/eval separation 等）
- 误夸大（声称生产可用、真实业务提升等）
- 无法快速用一句话定位项目

### 3. 它在整个数据流里的位置是什么？

这不是代码模块，而是文档层：

```text
项目代码 (T001-T036, T037, T038)
  ↓
简历定位文档 (T039)
  ↓
owner 的简历 / 面试 / portfolio
```

### 4. 它属于本版新增能力吗？

否。这是 Track A 项目收尾的文档任务，不涉及新增代码能力。

---

## 三、本轮到底改了哪些文件

### 1. 新增文件

- `docs/RESUME_POSITIONING.md`：简历/面试定位文档，包括一句话定位、6 条简历 bullet 草案、3 分钟面试叙事、"What not to claim" 边界清单、关键数字表、技术关键词列表

### 2. 修改文件

- `README.md`：在 Documentation 链接区新增 RESUME_POSITIONING.md 链接；Scope 段用词从 "demonstrates...does not prove" 改为 "demonstrates and evaluates...does not claim"

### 3. 没有改、也不应该改的文件

- 没有修改 SPEC.md（SPEC 是冻结的权威规格）
- 没有修改 DECISIONS.md（本轮没有新决策）
- 没有修改任何 src/adops_agent/ Python 代码
- 没有修改任何 tests/ 测试代码
- 没有修改 workflow / tools / runbooks / analyst / rules / configs

### 4. 是否超过 5 个文件？

否。只改了 4 个文件（其中 2 个是文档，1 个是 PROGRESS.md 更新，1 个是 session review）。

---

## 四、代码层面的解释

本轮没有代码改动。核心产出是文档，下面解释文档结构。

### 1. RESUME_POSITIONING.md 的输入是什么？

项目已有的所有模块、测试、ROADMAP、PROGRESS、DECISIONS、里程碑文档。

### 2. RESUME_POSITIONING.md 的输出是什么？

一份结构化的简历定位文档，包含：
- 一句话定位（用 "demonstrates / evaluates"，不用 "proves"）
- 6 条简历 bullet 草案
- 3 分钟面试叙事
- 8 条 "Do NOT claim" 边界
- 7 条 "CAN claim" 诚实声明
- 关键数字表
- 技术关键词列表

### 3. 关键结构流程

1. 读完 T038 milestone review、PROGRESS、DECISIONS
2. 确认用词修正：不用 "proves"，用 "demonstrates / evaluates"；不用 "36 tasks"，用 "T001-T036 mainline plus inserted support/reliability tasks"；不用 "5 stages"，用 "M0, M1, M1.2, M1.5, M1.7, M2"
3. 写出简历 bullets，每条聚焦一个技术亮点
4. 写出面试叙事，强调 rules-first、evidence grounding、safe action、runtime/eval separation、ablation negative result
5. 写出 "What not to claim"，诚实列出不能用词边界
6. 小范围更新 README.md：加链接、调 Scope 用词

### 4. 本轮最关键的 3 段是什么？

不适用（文档任务，无代码片段）。

### 5. 我需要掌握哪些知识？

- 项目整体架构和诊断流程
- rules-first 原则的含义
- evidence grounding 的含义
- safe action allowlist 的含义
- runtime/evaluation separation 的含义
- ablation 的含义和 keep_A0 决定
- "What not to claim" 为什么重要

### 6. 哪些文档我应该尝试自己写？

- 用自己的话写一段项目一句话定位
- 复述 "What not to claim" 的前 3 条

---

## 五、专项检查

### 1. Rule Governance 检查

不适用。本轮不涉及规则变更。

### 2. LLM Analyst Layer 检查

不适用。本轮不涉及 Analyst 代码变更。

### 3. NL Intent Parser 检查

不适用。

### 4. M2 ablation / semi-synthetic 检查

不适用。本轮不涉及代码变更。

---

## 六、测试与验证

### 1. 本轮运行了哪些测试命令？

```bash
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

### 2. 测试输出是什么？

638 passed（本轮无代码改动，全量回归测试确认无破坏）

### 3. 每个测试在验证什么？

本轮是文档任务。运行全量测试的目的是确认没有引入任何代码回归。

### 4. 有没有手动运行 demo？

不需要。本轮没有代码变更，demo 行为不变。

### 5. 我作为 owner 应该如何自己验证？

- 阅读 `docs/RESUME_POSITIONING.md`，确认每条 bullet 是否准确、是否有夸大
- 确认 "What not to claim" 列表是否完整
- 确认 README.md 的 Scope 段用词是否准确

---

## 七、边界情况和风险

### 1. 本轮处理了哪些边界情况？

- 用词精确性：已按 owner 修正，用 "demonstrates / evaluates" 而非 "proves"
- 任务数精确性：用 "T001-T036 mainline plus inserted support/reliability tasks" 而非 "36 tasks"
- 阶段精确性：用 "M0, M1, M1.2, M1.5, M1.7, M2" 而非 "5 stages"

### 2. 本轮没有处理哪些情况？为什么？

- 没有为特定岗位定制简历 bullet，因为岗位需求不同，owner 应在此基础上自行调整
- 没有写 LinkedIn profile 技能认证 endorsement，因为属于个人职业选择

### 3. 有没有潜在 bug 或技术债？

无。纯文档任务。

### 4. 这些风险是否已经记录到 PROGRESS.md 或 DECISIONS.md？

不需要。本轮没有代码变更和新决策。

---

## 八、与项目核心原则的关系

### 1. 本轮是否遵守 SPEC.md？

- 没有修改 SPEC.md
- 没有引入未批准依赖
- 没有跳到后续阶段
- 没有把 LLM 放到不该放的位置
- 没有让 runtime 读取 ground truth

### 2. 本轮是否符合 rules-first 原则？

不涉及代码逻辑。文档内容正确反映 rules-first 架构。

### 3. 本轮是否符合 evidence-grounded 原则？

不涉及代码逻辑。文档内容正确反映 evidence grounding。

### 4. 范围控制检查

- 本轮没有做 M1.2+ / M1.5+ / M2 代码内容
- 纯文档任务
- 没有让后续模块成为 M0 workflow 的依赖

---

## 九、给非技术 owner 的大白话总结

```text
这轮我们做了什么：写了一份简历/面试定位文档，整理了项目的核心亮点和不能声称的边界
为什么要做：面试时需要快速、诚实地说清楚项目做什么、技术亮点是什么、边界在哪
它接在谁后面：接在 T038 里程碑复盘之后
它会被谁使用：owner 的简历、面试、portfolio
怎么证明它做对了：读一遍 RESUME_POSITIONING.md，确认没有夸大、没有遗漏
你需要理解的重点：一句话定位、简历 bullets 的结构、"What not to claim" 的 8 条边界
本版 边界有没有遵守：遵守了，没有改代码，没有夸大
下一步是什么：T040 CLI Demo Entrypoint（需要 owner 批准）
```

---

## 十、更新记录

### 1. PROGRESS.md 是否已更新？

是。新增 T039 条目，更新当前状态。

### 2. DECISIONS.md 是否需要更新？

否。本轮没有新决策。

### 3. GLOSSARY.md 是否需要更新？

否。本轮没有新增术语。

### 4. 是否保存复盘到 docs/session_reviews/？

是。文件路径：docs/session_reviews/T039_resume_positioning_review.md

### 5. git 状态

待确认。

### 6. git commit

待提交：`T039: resume and interview positioning polish`

---

## 十一、下一步建议

### 1. 下一个 ROADMAP 任务是什么？

T040 CLI Demo Entrypoint

### 2. 为什么下一步做它？

方便在面试/demo中用一个简单命令替代很长的 PowerShell one-liner，展示当前 golden cases / ablation summary。

### 3. 下一步预计会修改哪些文件？

- `src/adops_agent/cli.py`（新增）
- `tests/test_cli.py`（新增）
- `PROGRESS.md`（更新）
- `docs/session_reviews/T040_xxx_review.md`（新增）

### 4. 下一步本轮不应该做什么？

- 不接真实 LLM / API
- 不修改 SPEC.md
- 不改业务逻辑
- 不声称生产可用