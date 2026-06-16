# T041 Session Review: ROADMAP Patch — Add Optional Controlled Real LLM Demo Path

---

## 一、本轮任务总览

### 1. 本轮任务 ID

T041

### 2. 本轮任务标题

ROADMAP Patch: Add Optional Controlled Real LLM Demo Path

### 3. 本轮任务属于哪个阶段

Track A — ROADMAP 更新，无代码改动

### 4. 本轮任务对应 SPEC.md 哪一节

不直接对应 SPEC 功能章节。对应 ROADMAP 结构更新和 T042 任务定义。

### 5. 本轮任务对应 ROADMAP.md 哪个任务

ROADMAP.md T041 ROADMAP Patch

### 6. 本轮任务一句话总结

本轮只在 ROADMAP 中新增 T042（Optional Controlled Real LLM Report Demo）任务定义，并将原 T041 顺延为 T043，Track B 编号顺延。没有写任何功能代码。

---

## 二、为什么要做这个任务

### 1. 它解决什么问题？

Owner 需要一个可展示的真实 LLM 调用路径。T040 的 CLI demo 是纯 deterministic，不调用真实 LLM。T042 将在 T040 基础上增加 `--llm-report` flag，让面试时可以展示 LLM 输出如何经过验证链路。但 T042 的边界必须先写在 ROADMAP 里，确保实现时不越界。

### 2. 如果不做这个任务，后面会缺什么？

没有明确的 ROADMAP 任务定义，实现时可能无意中让 LLM 进入诊断内核。ROADMAP patch 的目的就是先把边界写清楚。

### 3. 它在整个数据流里的位置是什么？

不涉及数据流。只修改文档。

### 4. 它属于本版新增能力吗？

否。纯文档任务。

---

## 三、本轮到底改了哪些文件

### 1. 新增文件

无。

### 2. 修改文件

- `ROADMAP.md`：新增 T041 ROADMAP Patch 任务定义；新增 T042 Optional Controlled Real LLM Report Demo 任务定义（含 11 条边界要求）；原 T041 Final Repo Hygiene 重新编号为 T043；原 Track B T042-T045 重新编号为 T044-T047；更新推荐执行顺序
- `PROGRESS.md`：新增 T041 条目，更新当前状态

### 3. 没有改、也不应该改的文件

- 没有修改 SPEC.md
- 没有修改 DECISIONS.md
- 没有修改任何 src/adops_agent/ Python 代码
- 没有修改任何 tests/ 测试代码
- 没有修改 README.md 或 DEMO_GUIDE.md

### 4. 是否超过 5 个文件？

否。只改了 2 个文件（加上 session review 共 3 个）。

---

## 四、代码层面的解释

本轮没有代码改动。核心改动是 ROADMAP 结构。

### 1. ROADMAP 编号变更

| 原编号 | 新编号 | 内容 |
|--------|--------|------|
| T041 | T041 | （新增）ROADMAP Patch |
| — | T042 | （新增）Optional Controlled Real LLM Report Demo via DeepSeek Adapter |
| T041 | T043 | Final Repo Hygiene / Acceptance Packet |
| T042 | T044 | Integrate Ambiguity Explainer with Shared AnalystVerifier |
| T043 | T045 | Expand Golden / Eval Cases for M2 |
| T044 | T046 | Ablation Result Report |
| T045 | T047 | Optional DeepSeek Smoke Test, Skipped by Default |

### 2. T042 的 11 条边界要求

1. 默认 `python -m adops_agent.demo` 不调用真实 LLM
2. 只有显式 `--llm-report` 且 `DEEPSEEK_API_KEY` 存在时才允许真实 provider call
3. 不建议使用笼统的 `--llm`
4. 真实 LLM 只能用于 T021 Controlled LLM Report Writer 的 controlled report rendering
5. 必须复用现有 T023.8 DeepSeekAdapter
6. LLM 输出必须经过 schema validation、Report Verifier、bounded retry、deterministic fallback
7. LLM 不能改变 diagnosis、workflow output、evidence_status、evidence、claims、safe_actions
8. LLM 不能调用 tools / runbooks / workflow
9. LLM 不能规划内部工具顺序
10. LLM 不能读取 hidden ground truth、scenario_id、injection_window
11. 缺少 API key 或 provider failure 时必须安全 fallback 到 deterministic report，并清楚打印 fallback reason

---

## 五、专项检查

不适用（纯文档任务）。

---

## 六、测试与验证

### 1. 本轮运行了哪些测试命令？

```bash
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

### 2. 测试输出是什么？

654 passed（本轮无代码改动，全量回归测试确认无破坏）

### 3. 每个测试在验证什么？

确认 ROADMAP 文档修改没有引入任何代码回归。

### 4. 有没有手动运行 demo？

不需要。本轮只修改 ROADMAP 和 PROGRESS 文档。

### 5. 我作为 owner 应该如何自己验证？

- 阅读 ROADMAP.md 中 T041、T042、T043 三个任务定义
- 确认 T042 的 11 条边界要求与 owner 要求一致
- 确认编号无冲突：T041→T042→T043 是 Track A 顺序，T044-T047 是 Track B

---

## 七、边界情况和风险

### 1. 本轮处理了哪些边界情况？

- 编号冲突：明确 T041 为 ROADMAP patch，T042 为 LLM demo 实现，T043 为 Final Repo Hygiene
- Track B 编号顺延：T042→T044, T043→T045, T044→T046, T045→T047
- 推荐执行顺序更新为 T037→T038→T039→T040→T041→T042→T043

### 2. 本轮没有处理哪些情况？为什么？

- 没有实现 `--llm-report` flag（需要 T042 任务实现）
- 没有修改 DECISIONS.md（本轮没有新架构决策，只是 ROADMAP 结构更新）

### 3. 有没有潜在 bug 或技术债？

无。纯文档任务。

---

## 八、与项目核心原则的关系

### 1. 本轮是否遵守 SPEC.md？

- 没有修改 SPEC.md
- 没有引入未批准依赖
- 没有跳到后续阶段

### 2. 本轮是否符合 rules-first 原则？

T042 定义确认 LLM 只能用于 controlled report rendering，不能进入诊断内核。rules-first 原则不变。

### 3. 范围控制检查

- 本轮只修改了 ROADMAP 和 PROGRESS
- 没有修改任何 Python 代码
- 没有让后续模块成为 M0 workflow 的依赖

---

## 九、给非技术 owner 的大白话总结

```text
这轮我们做了什么：在 ROADMAP 里新增了一个任务定义，描述未来如何加一个真实 LLM 的 demo flag，但这次只写了任务定义，没有写代码
为什么要做：面试时需要演示真实 LLM 如何经过验证链路，但边界必须先写清楚，防止实现时越界
它接在谁后面：接在 T040 CLI demo 之后
它会被谁使用：T042 实现时会参照 ROADMAP 的边界要求
你需要理解的重点：LLM 只能用于报告渲染，不能改诊断、状态、证据、claims、actions；默认不会联网；缺少 key 或失败时回到 deterministic report
本版 边界有没有遵守：遵守了，没有代码改动
下一步是什么：T042 Optional Controlled Real LLM Report Demo（需要 owner 批准 Plan Packet）
```

---

## 十、更新记录

### 1. PROGRESS.md 是否已更新？

是。

### 2. DECISIONS.md 是否需要更新？

否。

### 3. GLOSSARY.md 是否需要更新？

否。

### 4. 是否保存复盘到 docs/session_reviews/？

是。文件路径：docs/session_reviews/T041_roadmap_patch_review.md

### 5. git 状态

待确认。

### 6. git commit

待提交：`T041: ROADMAP patch add optional controlled real LLM demo path`

---

## 十一、下一步建议

### 1. 下一个 ROADMAP 任务是什么？

T042 — Optional Controlled Real LLM Report Demo via DeepSeek Adapter

### 2. 为什么下一步做它？

Owner 需要可展示的真实 LLM 调用路径。ROADMAP 已经定义了边界。

### 3. 下一步预计会修改哪些文件？

- src/adops_agent/demo.py（添加 --llm-report flag）
- tests/test_demo_entrypoint.py（添加 --llm-report 测试）
- docs/DEMO_GUIDE.md（文档化新 flag）
- README.md（文档化新 flag）
- PROGRESS.md
- docs/session_reviews/T042_xxx_review.md

### 4. 下一步本轮不应该做什么？

- 不让 LLM 进入诊断内核
- 不修改 workflow.py
- 不修改 tools / runbooks / analyst / rules / configs
- 不修改 SPEC.md 或 DECISIONS.md