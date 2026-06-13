# SESSION_REVIEW_TEMPLATE.md

> 用途：每个开发窗口 / 每个小任务结束时，AI 必须填写本模板。
>
> 目标：让非技术 owner 不只是“看到代码完成”，而是理解本轮到底做了什么、为什么这么做、代码怎么运行、怎么验证、下一步是什么。
>
> 本版 更新：本模板显式支持 M1.2 Rule Governance、M1.5 Diagnosis Q&A / Investigation Planner、M1.7 NL Intent Parser、M2 Ambiguity / Ablation。

---

# 一、本轮任务总览

## 1. 本轮任务 ID

```text
例如：T003
```

## 2. 本轮任务标题

```text
例如：定义 daily_ad_metrics schema
```

## 3. 本轮任务属于哪个阶段

```text
M0 / M1 / M1.2 / M1.5 / M1.7 / M2 / 第二阶段 / 第三阶段
```

## 4. 本轮任务对应 SPEC.md 哪一节

```text
例如：SPEC.md §13.1 daily_ad_metrics 字段；§21.3 Tool Unit Test；§17A Rule Governance；§18A LLM Analyst Layer
```

## 5. 本轮任务对应 ROADMAP.md 哪个任务

```text
例如：ROADMAP.md T003 定义 daily_ad_metrics schema
```

## 6. 本轮任务一句话总结

```text
用一句大白话说明：这轮到底完成了什么。
例如：这轮定义了广告系统最核心的数据表结构，让后续工具知道每一行广告数据应该长什么样。
```

---

# 二、为什么要做这个任务

## 1. 它解决什么问题？

```text
请用大白话解释。
```

## 2. 如果不做这个任务，后面的模块会缺什么？

```text
例如：没有 metrics schema，synthetic_env 生成的数据就没有统一格式，metric_calculator 也不知道该读哪些字段。
```

## 3. 它在整个数据流里的位置是什么？

请画一个小流程图：

```text
输入数据
  ↓
本轮模块
  ↓
输出结果
  ↓
下游模块
```

示例：

```text
daily_ad_metrics
  ↓
metric_calculator
  ↓
metric evidence，包括 CTR/CVR/CPA/ROAS
  ↓
anomaly_detector / Evidence Store
```

## 4. 它属于 本版新增能力吗？

```text
否：属于原 M0/M1 主线。
是：属于 M1.2 Rule Governance / M1.5 LLM Analyst / M1.7 NL Intent Parser / M2 Ambiguity & Ablation。
```

如果是 本版新增能力，说明它为什么没有破坏 rules-first：

```text
例如：Investigation Planner 只把 safe_actions 变成人类排查步骤，不生成新 action，也不修改 evidence_status。
```

---

# 三、本轮到底改了哪些文件

## 1. 新增文件

```text
列出新增文件，并解释每个文件干什么。
```

## 2. 修改文件

```text
列出修改文件，并解释为什么要修改。
```

## 3. 没有改、也不应该改的文件

```text
例如：
- 没有修改 SPEC.md，因为 SPEC 是冻结的唯一权威规格。
- 没有修改 runbooks/，因为本轮只做 tool，不做诊断流程。
- 没有加入 LLM，因为 M0 阶段不需要 LLM。
```

## 4. 是否超过 5 个文件？

```text
否。
是：说明为什么必须超过 5 个文件，并确认 owner 是否批准。
```

---

# 四、代码层面的解释

> 这一节非常重要。AI 必须解释到 owner 能复述“这个模块是怎么工作的”。

## 1. 这个模块的输入是什么？

```text
请说明输入的数据结构、关键字段、每个字段是什么意思。
```

## 2. 这个模块的输出是什么？

```text
请说明输出结构、字段含义、下游谁会使用。
```

## 3. 核心代码流程是什么？

用 3-8 步说明：

```text
1. 读取输入数据；
2. 检查必需字段是否存在；
3. 计算 CTR = clicks / impressions；
4. 处理除零情况；
5. 生成 evidence_id；
6. 返回结构化结果。
```

## 4. 本轮最关键的 3 段代码是什么？

请列出代码片段，并逐行解释。

```python
# 代码片段 1
```

解释：

```text
第 1 行做什么；
第 2 行做什么；
为什么要这样写；
如果不这样写会有什么问题。
```

## 5. 我需要掌握哪些 Python / 工程知识？

```text
例如：
- DataFrame 是什么；
- 函数参数和返回值是什么；
- 为什么要处理 None / 0；
- pytest 怎么验证函数；
- evidence_id 为什么要唯一。
```

## 6. 哪些代码我应该尝试自己手写？

```text
列出 1-3 个小练习，不要太大。
```

---

# 五、专项检查

## 1. 如果本轮属于 Rule Governance，需要检查

```text
[ ] 新规则是否有 rule_id
[ ] 是否记录 owner / version / priority / required_tests（M1.2-lite 建议，RG2-full 强制）
[ ] 是否更新 configs/rules/*.yaml
[ ] M1.2-lite 是否运行 policy_engine / golden cases 回归测试
[ ] 是否有 policy_trace / matched_rule_ids
[ ] 是否判断 RG2-full 触发条件是否满足
[ ] 只有进入 RG2-full 时，是否运行 rule_linter 并输出完整 rule_diff_report
[ ] 是否避免把规则散落到 Tool / Report / Prompt / Analyst
```

## 2. 如果本轮属于 LLM Analyst Layer，需要检查

```text
[ ] LLM 是否只消费 evidence / claims / safe_actions / runbook_trace
[ ] 是否没有修改 evidence_status
[ ] 是否没有新增 evidence
[ ] 是否没有新增 claim
[ ] 是否没有生成 action_catalog 外动作
[ ] 是否没有做内部 Tool Planner
[ ] 是否通过 analyst_verifier
[ ] 是否有 fallback 模板
```

## 3. 如果本轮属于 NL Intent Parser，需要检查

```text
[ ] Parser 是否只输出 intent / metric / segment_filter / time_window / candidate_runbook / needs_clarification
[ ] 是否没有输出 root_cause
[ ] 是否没有输出 evidence_status
[ ] 是否没有输出 action_ids
[ ] unsupported 请求是否能拒绝
```

## 4. 如果本轮属于 M2 ablation / semi-synthetic，需要检查

```text
[ ] runtime 是否没有读取 ground truth
[ ] injection_window 是否没有进入 baseline
[ ] data_tier 是否只在 eval/report metadata 中出现，不泄漏给诊断逻辑
[ ] 是否比较 M0 / M0.5 / M1
[ ] 是否能报告 negative / neutral / positive result
```

---

# 六、测试与验证

## 1. 本轮运行了哪些测试命令？

```bash
例如：pytest tests/test_metric_calculator.py -v
```

## 2. 测试输出是什么？

请贴出关键输出：

```text
例如：5 passed in 0.32s
```

## 3. 每个测试在验证什么？

```text
例如：
- test_ctr_formula：验证 CTR 公式是否正确。
- test_zero_impressions：验证 impressions=0 时不会崩溃。
- test_missing_column：验证缺字段时能给出清晰错误。
```

## 4. 有没有手动运行 demo？

```text
如果有，请写命令和输出。
如果没有，请说明为什么本轮不需要 demo。
```

## 5. 我作为 owner 应该如何自己验证？

```text
给出我可以复制粘贴的命令。
```

---

# 七、边界情况和风险

## 1. 本轮处理了哪些边界情况？

```text
例如：
- impressions = 0；
- clicks = 0；
- reported_conversions = 0；
- revenue 缺失；
- 输入字段缺失。
```

## 2. 本轮没有处理哪些情况？为什么？

```text
例如：
- 没有处理真实 API 数据，因为 MVP 不接真实广告平台；
- 没有处理 attribution delay，因为这是第二阶段；
- 没有处理季节性，因为 M0 先做 blind rolling baseline。
```

## 3. 有没有潜在 bug 或技术债？

```text
如实说明，不要假装没有。
```

## 4. 这些风险是否已经记录到 PROGRESS.md 或 DECISIONS.md？

```text
是 / 否。若否，请补充。
```

---

# 八、与项目核心原则的关系



## 4. 范围控制检查

```text
本轮是否误做了 M1.2+ / M1.5+ / M2 内容？
如果是 M1.5 Analyst 任务：是否已有 template baseline？是否做了 template-vs-LLM 对照？
如果是 M1.2 Rule Governance 任务：本轮是 RG1-lite 还是 RG2-full？RG2 是否满足触发条件？
本轮是否让后续模块成为 M0 workflow 的依赖？
```

## 1. 本轮是否遵守 SPEC.md？

```text
请逐条说明：
- 是否没有修改 SPEC.md；
- 是否没有引入未批准依赖；
- 是否没有跳到后续阶段；
- 是否没有把 LLM 放到不该放的位置；
- 是否没有让 runtime 读取 ground truth。
```

## 2. 本轮是否符合 rules-first 原则？

```text
说明哪些逻辑是规则/确定性代码完成的，而不是交给 LLM。
```

## 3. 本轮是否符合 evidence-grounded 原则？

```text
说明是否输出 evidence_id、sample_size、reliability 等结构化信息。
如果本轮还没到 evidence 层，请说明原因。
```

## 4. 本轮是否符合 本版 Rule Governance / Analyst 边界？

```text
如果相关，请说明；如果不相关，说明本轮还没到该阶段。
```

---

# 九、给非技术 owner 的大白话总结

请用不超过 10 行解释本轮：

```text
这轮我们做了什么：
为什么要做：
它接在谁后面：
它会被谁使用：
怎么证明它做对了：
你需要理解的重点：
本版 边界有没有遵守：
下一步是什么：
```

---

# 十、更新记录

## 1. PROGRESS.md 是否已更新？

```text
是 / 否
更新了哪些内容：
```

## 2. DECISIONS.md 是否需要更新？

```text
是 / 否
如果有新取舍，请写 ADR 编号：
```

## 3. GLOSSARY.md 是否需要更新？

```text
是 / 否
新增术语：
```

## 4. 是否保存复盘到 docs/session_reviews/？

```text
是 / 否
文件路径：docs/session_reviews/TXXX_task_name_review.md
```

## 5. git 状态

```bash
git status
```

## 6. git commit

```bash
git add ...
git commit -m "T003: define daily ad metrics schema"
```

如果没有提交，请说明原因。

---

# 十一、下一步建议

## 1. 下一个 ROADMAP 任务是什么？

```text
例如：T004 实现最小 Synthetic Env 数据生成。
```

## 2. 为什么下一步做它？

```text
例如：有了 schema 之后，下一步需要生成符合 schema 的测试数据。
```

## 3. 下一步预计会修改哪些文件？

```text
列出预计文件。
```

## 4. 下一步本轮不应该做什么？

```text
例如：不做 runbook、不做 LLM、不做 UI。
```
