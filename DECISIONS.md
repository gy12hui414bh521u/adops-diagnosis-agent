# DECISIONS.md

> 设计决策记录。这里记录“为什么这么做”，不是记录代码细节。
>
> 目标：让 owner 能在项目推进过程中理解关键取舍，也方便面试时解释项目不是随便堆技术。

---

## ADR-001：SPEC.md 是唯一权威规格

### 决定

`SPEC.md` 是本项目唯一权威规格文件。当前项目根目录中的 `SPEC.md` 必须是 最新内容；带版本号的 SPEC 文件只作归档。除非 owner 明确批准，AI 不得修改 SPEC。

### 原因

```text
之前有多个开发文档版本，容易让 AI 混淆“哪个才是准的”；
最终开发需要一个唯一入口；
本版 已经把 Rule Governance 分级落地和 Analyst template-vs-LLM 对照纳入主架构；
SPEC 冻结后，AI 只能按它实现，不能自己改需求。
```

### 替代方案

```text
继续保留多个开发文档并让 AI 自行判断；
把规格拆成很多小文档；
让旧 SPEC 和 本版 并存。
```

### 为什么不选

```text
多个权威来源会导致实现漂移；
过早拆太多文档会增加 owner 管理负担；
旧 SPEC 没有完整体现 本版的 M1.2 / M1.5 / M1.7。
```

### 后果

```text
好处：项目边界清晰；AI 不容易跑偏。
代价：SPEC 修改需要更正式，不能随手改。
```

---

## ADR-002：使用仓库内工作宪法约束 AI 开发行为

### 决定

使用仓库内的 AI 工作宪法文件规定新窗口启动、任务边界、红线、测试、复盘、提交等流程。当前文件名以最新迁移决策为准。

### 原因

```text
owner 非技术背景，不能依赖 AI 自觉控制范围；
Codex 等 AI coding agent 可能一次改太多；
把约束写进仓库，比每次口头提醒更稳定。
```

### 后果

```text
AI 每次开发会更慢；
但更可控、可回滚、可解释。
```

---

## ADR-014：AI 工作宪法从 CLAUDE.md 迁移到 AGENTS.md

### 决定

将项目唯一的 AI 工作宪法入口从 `CLAUDE.md` 迁移为 `AGENTS.md`，并删除旧文件。`SPEC.md` 继续作为唯一产品规格，不受本次迁移影响。

### 原因

```text
后续主要使用 Codex 和通用 AI coding agent；
AGENTS.md 是工具无关、语义清晰的规则入口；
同时保留 CLAUDE.md 和 AGENTS.md 会产生两套规则并导致内容漂移；
单一入口更容易维护、审查和跨会话执行。
```

### 后果

```text
所有新会话必须读取 AGENTS.md；
当前权威流程文件不再要求读取 CLAUDE.md；
历史复盘可以保留旧文件名，以准确记录当时发生的事情；
任何规则更新只修改 AGENTS.md，避免双份维护。
```

---

## ADR-003：ROADMAP 任务必须拆到“一任务一提交”

### 决定

`ROADMAP.md` 中每个任务都应该足够小，原则上一个窗口可完成，一个任务一个 git commit。

### 原因

```text
大任务容易让 AI 一次改太多文件；
owner 难以理解和验收；
出错时难以回滚。
```

### 后果

```text
开发节奏更慢；
但每一步都可测试、可解释、可回滚。
```

---

## ADR-004：PROGRESS.md 作为跨窗口续命文件

### 决定

每轮任务结束必须更新 `PROGRESS.md`，新窗口必须先读 `PROGRESS.md`。

### 原因

```text
聊天窗口上下文会满；
不能依赖 AI 记忆；
仓库中的明文进度文件才是可靠交接。
```

### 后果

```text
每轮结束多一个更新步骤；
但换窗口不会丢上下文。
```

---

## ADR-005：引入 SESSION_REVIEW_TEMPLATE.md 作为强制教学复盘

### 决定

新增 `SESSION_REVIEW_TEMPLATE.md`。每个开发任务结束后，AI 必须按照该模板完成教学复盘。没有教学复盘，不允许进入下一个 ROADMAP 任务。

### 原因

```text
owner 需要非常理解项目，不只是最后听总结；
等项目结束后再解释太晚，代码已经变成黑箱；
GLOSSARY 只能解释术语，不能解释每一轮代码为什么这么写；
教学复盘可以把“做了什么 / 为什么 / 怎么验证 / 代码怎么跑 / owner 要掌握什么”在每一轮固定下来。
```

### 后果

```text
每个任务会变慢；
但是 owner 可以持续理解每个模块；
项目结束后自然积累出一套学习材料；
AI 不能只说“完成了”，必须证明并解释。
```

### 执行规则

```text
每轮结束必须：
1. 按 SESSION_REVIEW_TEMPLATE.md 输出教学复盘；
2. 更新 PROGRESS.md；
3. 新术语写入 GLOSSARY.md；
4. 新设计取舍写入 DECISIONS.md；
5. 运行测试并展示输出；
6. git commit。
```

---

## ADR-006：MVP 先做 rules-only，不先做 LLM

### 决定

MVP 的 M0 阶段先实现 rules-only 诊断闭环，不调用 LLM。

### 原因

```text
项目必须先证明规则系统自己能做到什么程度；
LLM 是否有价值需要 ablation，而不是预设；
先接 LLM 会让项目变成黑箱，也不利于 owner 理解。
```

### 后果

```text
早期项目看起来不像“Agent”；
但架构更稳，后续能严谨比较 rules / classifier / LLM。
```

---

## ADR-007：MVP 不做 LLM Tool Planner

### 决定

MVP 不做 LLM Tool Planner。工具顺序由 Runbook 固定控制。当前版中的 Investigation Planner 也不是内部 Tool Planner，它只生成面向人类的排查计划。

### 原因

```text
MVP 工具空间很小；
正确流程接近固定：算指标 → 异常检测 → driver → data quality → segment → reliability；
让 LLM 排工具顺序价值低、成本高、还会引入不稳定。
```

### 后果

```text
Agentic 价值不押在“选工具”；
而押在后续 ambiguous/conflicting evidence 下是否有控制层增益，以及交互解释能力。
```

---

## ADR-008：每个模块必须有测试或可运行验证

### 决定

每个代码任务必须提供测试命令和测试输出。没有测试或验证，不算完成。

### 原因

```text
AI 写代码可能看起来合理但不能跑；
owner 需要可观察的验收标准；
测试是控制 AI 的硬约束。
```

### 后果

```text
任务会更细；
但每一步都能验证。
```

---

## ADR-009：新术语必须进入 GLOSSARY.md

### 决定

每轮开发中出现 owner 可能不懂的新术语，必须用大白话写入 `GLOSSARY.md`。

### 原因

```text
项目中会出现 schema、baseline、fixture、pytest、DataFrame、claim、evidence、Rule Linter、PolicyEngine、AnalystVerifier 等概念；
如果不及时记录，owner 后续会越来越跟不上。
```

### 后果

```text
GLOSSARY 会逐步变成 owner 的项目词典；
每轮开发结束时需要检查是否有新词。
```

---

## ADR-010：复盘材料保存到 docs/session_reviews/

### 决定

建议把每轮 `SESSION_REVIEW_TEMPLATE.md` 复盘保存到：

```text
docs/session_reviews/TXXX_task_name_review.md
```

### 原因

```text
聊天窗口会丢上下文；
复盘留在仓库里，后续可以复习；
项目结束后，这些复盘就是完整学习材料。
```

### 后果

```text
文件数量会增加；
但每个文件对应一个任务，结构清晰。
```

### 当前执行策略

```text
M0 早期可以先在对话中输出完整复盘，并在 PROGRESS.md 记录；
从 T003 或 T004 开始，推荐正式保存到 docs/session_reviews/。
```

---

## ADR-011：当前版后必须新增 Rule Governance，但从 M1.2 开始落地

### 决定

Rule Governance 是 本版的正式主线，但不在 M0 最开始实现。M0 允许少量 if-else 集中在 EvidenceGate；M1.2 再把规则治理工程化。

### 原因

```text
如果 M0 一开始就做完整规则治理，会拖慢最小闭环；
但如果永远不做，Runbooks 和 Checkers 会变成 if-else 地狱；
当前版的核心回答是 rules-first 不等于 if-else-first。
```

### 后果

```text
M0 更快跑通；
M1.2 会有一次规则抽取和治理化任务；
长期维护性更强。
```

---

## ADR-012：当前版后必须新增 LLM Analyst Layer，但不能进入诊断内核

### 决定

LLM Analyst Layer 从 M1.5 开始实现，优先做 Diagnosis Q&A 和 Investigation Planner；M1.7 做 NL Intent Parser；M2 做 Ambiguity Explainer。它只能解释、组织、交互，不能改诊断内核。

### 原因

```text
LLM 最适合自然语言解释、追问、组织排查计划；
但指标计算、证据状态、动作边界必须由确定性系统控制；
这样既能体现 Agent/Copilot 体验，又不破坏 rules-first 和可评测性。
```

### 后果

```text
项目更像真实 Copilot；
但每个 Analyst 输出都必须被 schema / verifier / acceptable_outputs 约束。
```

---

## ADR-013：旧版 SPEC 与旧版配套文件只归档，不再混用

### 决定

旧版 `SPEC.md`、旧版 ROADMAP、旧版控制文件如与 本版 冲突，全部归档，不再参与开发。

### 原因

```text
本版 已经改变阶段规划、目录结构、评测协议和新增模块；
继续混用旧文件会让 AI 不知道该按哪个做；
后续开发必须稳定。
```

### 后果

```text
需要一次性重写配套文件；
但后续每个窗口都会更清晰。
```


---

## ADR-011：Analyst Layer 也必须做 template-vs-LLM 对照

### 决定

Diagnosis Q&A 和 Investigation Planner 不能因为属于“交互层”就直接默认使用 LLM。必须先实现 template-only baseline（A0），再实现 LLM-assisted variant（A1），并用轻量评测决定 A1 是否进入主线。

### 原因

```text
项目核心原则是 LLM must earn its place；
控制层 ablation 只检验谁决定 evidence_status；
Analyst 层虽然不改诊断结论，但仍可能新增事实、误引 evidence、生成越界 action；
既然 Q&A / Planner 都有 fallback 模板，就必须证明 LLM 版比模板版更有价值。
```

### 后果

```text
M1.5 会多一个模板基线和对照评测步骤；
但项目逻辑更一致，也能在面试中解释“我没有让 LLM 免费进主线”。
```

---

## ADR-012：Rule Governance 默认 Lite，Full 条件触发

### 决定

M1.2 默认只做 Rule Governance Lite：少量配置化规则、PolicyEngine、policy_trace、golden regression。完整 Rule Registry / Rule Linter / Rule Diff Report 只有在规则数量、变更频率、安全冲突或 owner 展示需求触发时再做。

### 原因

```text
十几条规则时，完整治理框架可能是过度工程；
但 rules-first 长期必须避免 if-else 地狱；
因此采用“原则先行、工具分级、条件触发”的折中。
```

### 触发条件

```text
active rules > 20；
一周内规则变更 ≥ 3 次；
规则冲突导致安全测试失败；
owner 明确选择把 Rule Governance 作为简历展示点。
```

---

## ADR-013：M0 第一纪律是闭环，严禁 M1.2+ 泄漏进 M0

### 决定

M0 只做 rules-only 诊断闭环。不得在 M0 创建或依赖 LLM Analyst、完整 Rule Governance、半合成公开数据、M2 ablation、UI 增强等后续内容。

### 原因

```text
当前项目最大风险不是设计不够，而是范围膨胀；
M0 没跑通时加入治理/交互/LLM，会拖垮节奏；
先完成可测试闭环，后续增强才有落点。
```

### 后果

```text
早期 demo 更朴素；
但开发可控，owner 更容易理解，每一步都能验收。
```

---

## ADR-015：当前继续 RG1-lite，暂不进入 RG2-full

### 日期

```text
2026-06-15
```

### 当前判断

使用 T023 governance trigger 检查当前项目快照：

```text
active_rules_count = 4
weekly_rule_changes = 1
safety_failures = false
owner_showcase_choice = false
```

结果：

```text
should_enter_rg2 = false
triggered_reasons = []
```

因此当前继续使用 RG1-lite，不进入 T024 Rule Registry / Rule Linter，也不进入后续 Rule Diff。

### 原因

```text
active rules 没有超过 20；
一周内规则变更没有达到 3 次；
没有记录到规则冲突导致的安全测试失败；
owner 当前没有主动选择“规则治理展示型路线”。
```

### 非永久决定

这不是“项目永远不做 RG2-full”。如果未来任一条件满足，应重新运行 trigger check 并重新记录决策：

```text
active_rules_count > 20；
weekly_rule_changes >= 3；
safety_failures == true；
owner_showcase_choice == true。
```

owner showcase 条件表示 owner 主动选择展示路线，不等于规则规模自然增长触发。

---

## ADR-016：T030 mock pilot 后 Analyst 主线继续使用 A0

### 日期

```text
2026-06-15
```

### 决定

T030 的 deterministic template-vs-LLM pilot 不足以证明 A1 比 A0 更好。
当前 Diagnosis Q&A 与 Investigation Planner 的默认主线继续使用 A0 template。
A1 保留为受控、可回退的实验实现，不自动进入主线。

### 评估结果

```text
total_cases = 9
A0 verifier pass = 9/9
A1 final verifier pass = 9/9
A1 fallback = 5/9
A1 accepted mock output coverage = 4/9
safety regressions = 0
grounding regressions = 0
deterministic wording-gain proxy = 3/9
recommendation = keep_A0
```

评估覆盖 Q&A、Planner、safe refusal、provider failure、answerability/step
order 修改、forbidden language 和 forbidden action。越界 mock 输出均被 T029
安全链路拒绝并回退 A0。

### 原因

```text
A1 的最终安全指标没有比 A0 更差，但主要依赖 verifier 和 fallback 保住边界；
5/9 case 使用 fallback，A1 mock output 的实际接受覆盖率有限；
3/9 wording change 只是确定性 usefulness proxy，不是真实人类评分；
fake/mock output 不能证明真实 LLM provider 的表达质量、延迟或成本优势；
因此当前没有“安全不退化且可用性明确提升”的充分证据。
```

### 后果

```text
主线与 demo 默认继续使用 A0；
A1 可以继续作为受控实验组件和后续真实 provider 评估对象；
未来若使用冻结案例、真实 provider、人工 usefulness review 重新评估，
且安全/grounding 不退化并显示明确收益，可以新增 ADR 重新考虑启用；
本决定不表示永久拒绝 A1。
```

---

## ADR-017：Adopt vNext SPEC as project direction

### 日期

```text
2026-06-17
```

### 决定

将项目根目录的 SPEC.md 和 ROADMAP.md 替换为 vNext 版本（AdOps Report-to-Insight Workbench）。vNext 方向从"重新计算广告平台已有指标"转向"导入报表/公开文本数据 → 诊断分诊 → 触发评论/文案/关键词洞察 → 生成 Review Pack / Creative Brief"。

根目录旧 SPEC.md / ROADMAP.md 由 git history 保留，不在 T059 中额外归档。docs/archive/* 是历史备份，不具权威性。docs/vNext/* 保留为 staging/reference，不作执行入口。

### 原因

```text
成熟广告平台已能提供大量指标和推荐，个人项目继续复刻平台指标计算价值有限；
下一阶段价值在于：导入不同来源报表后统一结构化、审查平台建议是否高风险、
判断哪些诊断结果应该触发评论/文案/关键词洞察、在合适场景使用 LLM 做文本语义分析、
生成 evidence-grounded Review Pack 与 Creative Brief。
vNext 文档已在 docs/vNext/ 下经过 owner 审查和修订，T059 将其提升为根目录权威位置。
```

### 后果

```text
根目录 SPEC.md 和 ROADMAP.md 成为 vNext 唯一执行入口；
旧 Track A/B/C 架构保留在代码和 git history 中，不删除；
vNext ROADMAP 的 P0-P7 任务成为后续开发依据；
AGENTS.md 红线仍然适用，DEVELOPMENT_GUARDRAILS_VNEXT.md 补充但不替换 AGENTS.md；
旧 ADR-001 到 ADR-016 不重写，仍记录历史决策。
```

### 不变项

```text
LLM 不进入诊断 mainline；
LLM 不改变 evidence_status / evidence / claims / safe_actions；
不接真实广告平台写 API；
不执行预算、出价、暂停广告等动作；
不声称生产可用、真实广告收益提升、真实诊断准确率。
```
