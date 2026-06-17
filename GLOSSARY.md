# GLOSSARY.md

> 项目术语表。这里用 owner 能理解的大白话解释开发中遇到的概念。
>
> 每次出现新术语，都应该补到这里。目标不是写教科书，而是帮助 owner 能复述项目。

---

## 使用规则

每个术语尽量包含：

```text
它是什么意思；
本项目里怎么用；
为什么重要；
我需要能怎么复述。
```

---

# A. 项目管理与开发流程术语

## SPEC

意思：项目唯一权威规格文件。

本项目里：`SPEC.md` 说明这个项目做什么、为什么做、哪些不做、架构是什么、评测怎么做。当前必须使用 Integrated DevReady 版本。

为什么重要：AI 只能按 SPEC 实现，不能自己改项目方向。

我需要能复述：

```text
SPEC 是项目宪法，不是普通笔记；AI 不能随便改。
```

---

## AGENTS.md

意思：Codex 和其他 AI coding agent 的工作规则文件。

本项目里：规定 AI 每次怎么开始、怎么计划、怎么测试、什么时候必须停下来问 owner。

为什么重要：它防止 AI 自己发挥、扩大范围。

我需要能复述：

```text
AGENTS.md 是项目唯一的 AI 工作规则入口，用来管住 Codex 和其他 coding agent。
```

---

## ROADMAP

意思：任务路线图。

本项目里：把 SPEC 里的大设计拆成一个个小任务，例如 T001 初始化项目、T007 实现 metric_calculator、T022 建立 Rule Catalog。

为什么重要：AI 每次只能做一个 ROADMAP 任务，防止大爆炸式开发。

我需要能复述：

```text
ROADMAP 告诉 AI 下一步具体做什么。
```

---

## PROGRESS

意思：进度交接记录。

本项目里：记录已经做了什么、当前任务是什么、下一步是什么、最近一次教学复盘是否完成。

为什么重要：换窗口时不会丢上下文。

我需要能复述：

```text
PROGRESS 是新窗口续上的命脉。
```

---

## DECISIONS / ADR

意思：设计决策记录。ADR = Architecture Decision Record。

本项目里：记录为什么做某个选择，比如为什么 MVP 不接真实 API、为什么不先做 LLM、为什么 本版后要引入 Rule Governance。

为什么重要：帮助 owner 理解“为什么这么做”，而不是只看到结果。

我需要能复述：

```text
DECISIONS 记录项目取舍的原因。
```

---

## SESSION REVIEW / 教学复盘

意思：每个任务结束后，AI 必须用大白话解释本轮所有改动。

本项目里：由 `SESSION_REVIEW_TEMPLATE.md` 规定格式，解释本轮做了什么、为什么做、改了哪些文件、代码怎么跑、测试怎么验证、owner 要掌握什么。

为什么重要：它保证 owner 不是等项目结束后才理解，而是在每一轮同步理解。

我需要能复述：

```text
教学复盘就是每轮开发后的“讲给我听”，没有复盘不算完成。
```

---

## owner review / owner 验收

意思：owner 对本轮任务是否完成、是否理解、是否可以进入下一步的确认。

本项目里：即使测试通过，如果 owner 还不能复述本轮模块作用，也不进入下一个任务。

为什么重要：项目不是只要 AI 写完，而是 owner 要能理解和控制。

我需要能复述：

```text
我点头之前，AI 不应该进入下一个任务。
```

---

## acceptance / 验收标准

意思：判断一个任务是否完成的条件。

本项目里：每个 ROADMAP 任务都有完成标准，比如测试通过、更新 PROGRESS、完成教学复盘。

为什么重要：先有标准，后有代码，避免 AI 写完才临时解释。

我需要能复述：

```text
验收标准就是“做到什么才算做完”。
```

---

## git commit

意思：把当前项目状态保存成一个可回退的版本。

本项目里：每个 ROADMAP 任务完成后应该形成一个 commit，比如 `T003: define daily ad metrics schema`。

为什么重要：出错时可以回滚到上一个稳定点。

我需要能复述：

```text
commit 就是给项目打一个可回退的存档点。
```

---

## pytest

意思：Python 最常用的测试框架。

本项目里：每个模块写好后，用 pytest 自动运行测试，验证模块功能是否正确。T002 专门配置了它。

为什么重要：pytest 是项目的质量安全网——AI 每改一次代码，pytest 就自动检查有没有搞坏之前的功能。没有它，AI 写代码就没人盯、没法验证。

运行方式：

```bash
python -m pytest
```

它会自动去 `tests/` 目录找到所有 `test_` 开头的文件，运行所有 `test_` 开头的函数，然后报告哪些通过、哪些失败。

我需要能复述：

```text
pytest 是自动验证代码对错的工具。跑一次就能看到所有模块是否正常。
```

---

## smoke test / 冒烟测试

意思：最基础的一类测试，只检查"能不能加载、能不能跑"，不检查复杂逻辑。

本项目里：`tests/test_imports.py` 就是 smoke test —— 它只验证 8 个子包能不能 import，不验证包里面的业务逻辑对不对。

为什么重要：如果连 import 都失败，那后面的复杂测试也没有意义。smoke test 是最早的防线。

我需要能复述：

```text
smoke test 就是"能不能通电"，不检查"功能好不好用"。
```

---

## test discovery / 测试自动发现

意思：pytest 不需要你手动列出所有测试文件——它会自动扫描 `tests/` 目录，找到符合命名规则的测试。

本项目里：pyproject.toml 配置了 `testpaths = ["tests"]` 和 `python_files = ["test_*.py"]`，所以 pytest 会自动跑 `tests/` 下所有 `test_` 开头的文件。

为什么重要：后续每个模块都有自己的测试文件（test_metric_calculator.py、test_anomaly_detector.py 等），不用每次手动指定文件名，pytest 自动全跑。

我需要能复述：

```text
test discovery 就是 pytest 自己去 tests 文件夹找该测的东西，不用人手把手指定。
```

---

## import test / 导入测试

意思：最轻量的测试——只检查 Python 能不能找到并加载一个模块（import），不检查它输出的结果对不对。

本项目里：T001 的 8 个测试全是 import test，验证每个子包都有 `__init__.py` 且能被 Python 找到。

为什么重要：它是项目的第一道验证线。如果 import 失败，说明目录结构、包名或安装有问题，后续任何代码都跑不了。

我需要能复述：

```text
import test 就是"我能找到这个模块吗"，是最低门槛的检查。
```

---

# B. 广告诊断核心术语

## AdOps

意思：广告运营。包括看报表、发现异常、排查问题、提出优化建议。

本项目里：系统模拟广告运营人员发现 CPA、CTR、CVR、ROAS 异常后的诊断流程。

为什么重要：本项目做的是 AdOps 诊断，不是真实自动投放。

我需要能复述：

```text
AdOps 就是广告投放后的运营和排查工作。
```

---

## CPA

意思：Cost Per Acquisition，单次转化成本。

公式：

```text
CPA = cost / reported_conversions
```

本项目里：CPA 上升是 MVP 的核心异常之一。

我需要能复述：

```text
CPA 越高，说明拿到一个转化越贵。
```

---

## CTR

意思：Click Through Rate，点击率。

公式：

```text
CTR = clicks / impressions
```

本项目里：CTR 下降可能与素材疲劳、流量变化有关，但不能直接说是因果。

我需要能复述：

```text
CTR 是看到广告的人里有多少人点了。
```

---

## CPC

意思：Cost Per Click，单次点击成本。

公式：

```text
CPC = cost / clicks
```

本项目里：metric_calculator 会分别计算 baseline 和 current 的 CPC；clicks 为 0 时 CPC 为不可计算（`None`），不是 0。

我需要能复述：

```text
CPC 是平均每次点击花了多少钱。
```

---

## CVR

意思：Conversion Rate，转化率。

公式：

```text
CVR = reported_conversions / clicks
```

本项目里：CPA 上升常常可以被 CVR 下降解释，但这只是指标层 driver，不等于真实根因。

我需要能复述：

```text
CVR 是点击广告的人里有多少人转化了。
```

---

## ROAS

意思：Return On Ad Spend，广告花费回报。

公式：

```text
ROAS = revenue / cost
```

本项目里：ROAS 是第二阶段更复杂的结果指标。

我需要能复述：

```text
ROAS 是花 1 块广告费带来多少收入。
```

---

## daily_ad_metrics

意思：按天聚合后的广告指标表。

本项目里：一行通常代表某个 campaign / creative / segment 在某一天的广告表现。

为什么重要：所有诊断工具都从这张表取数据。

我需要能复述：

```text
daily_ad_metrics 是系统看广告表现的主表。
```

---

## public dataset ETL

意思：把公开数据样本的原始列读取、校验、转换并汇总成项目统一数据结构的过程。

本项目里：T032 只读取 owner 已放在本地的小型 CSV sample，输出 runtime-visible
`daily_ad_metrics`。它不自动下载数据，也不注入异常或生成 ground truth。

我需要能复述：

```text
public dataset ETL 是把外部样本整理成项目能读的统一日指标表。
```

---

## field mapping

意思：说明外部 CSV 的哪个列名对应项目里的哪个标准字段。

本项目里：例如外部列 `spend` 可以映射到标准字段 `cost`，匿名 campaign 列可以
映射到 `campaign_id`。映射只统一名称，不证明该匿名字段是真实业务 campaign。

我需要能复述：

```text
field mapping 是外部列名和项目标准列名之间的对照表。
```

---

## local sample

意思：已经存在于本地磁盘的小型数据样本。

本项目里：T032 测试使用 `tmp_path` 动态生成 local sample；ETL 不负责联网下载
Criteo、Avazu、iPinYou 或其他大型公开数据。

我需要能复述：

```text
local sample 是本地已有的小文件，不是 ETL 自动从网络下载的数据集。
```

---

## aggregation / 聚合

意思：把属于同一分组的多行记录合并，并对数值字段求和或计算汇总值。

本项目里：T032 按 `campaign_id × date` 分组，对 impressions、clicks、cost、
reported_conversions、revenue 求和，再计算该日的派生指标。

我需要能复述：

```text
聚合就是把同一个 campaign 同一天的多行合成一行。
```

---

## semi-synthetic injection / 半合成注入

意思：在已有的真实或公开数据分布上，用可重复的配置人为制造一个已知异常。

本项目里：T033 接收 T032 产生的 runtime rows，只修改配置选中的日期、campaign 或 segment，
并把“注入了什么”单独保存在 hidden ground truth。诊断系统只能看 runtime rows，不能偷看答案。

我需要能复述：

```text
半合成注入是在较真实的数据底座上制造可控考题，同时把题目和答案分开。
```

---

## injection config / 注入配置

意思：描述注入类型、日期窗口、目标对象、缩放因子和评测元数据的配置。

本项目里：`configs/injection_configs.yaml` 定义 CVR drop、tracking hard/partial failure 和
traffic mix shift。配置必须先通过严格校验，且不能被写入 runtime rows。

我需要能复述：

```text
injection config 是出题说明书；runtime 只看到改过的数据，看不到说明书。
```

---

## traffic mix shift / 流量结构迁移

意思：某个 segment 在总流量中的占比发生变化，而不是该 segment 的单行效率必然发生变化。

本项目里：T033 可以放大或缩小指定 device 等 segment 的行权重，同时保持输出字段仍是普通
runtime metrics。它是受控评测场景，不证明真实业务里该 segment 是根因。

我需要能复述：

```text
traffic mix shift 是流量构成变了，不等于某个 device 已被证明造成了问题。
```

---

## schema / 数据结构契约

意思：规定一张表必须有哪些字段，以及哪些字段允许在哪种场景出现。

本项目里：`daily_ad_metrics` schema 分成 runtime 字段和 eval-only 字段。runtime 是诊断系统正常运行时能看到的字段；eval-only 只用于合成数据和评测。

为什么重要：后续数据生成、指标计算和诊断工具必须使用同一套字段名称，同时不能把评测答案泄漏给 runtime。

我需要能复述：

```text
schema 就是表格的字段说明书；runtime 不能看到 true_conversions 这类评测答案。
```

---

## reported_conversions

意思：平台或 tracking 系统记录到的转化数。

本项目里：runtime 默认只能看到 reported_conversions，不能偷看 hidden ground truth。

为什么重要：如果 tracking 坏了，reported_conversions 可能不可信。

我需要能复述：

```text
reported_conversions 是系统报出来的转化，不一定等于真实发生的转化。
```

---

## true_conversions

意思：模拟环境里“真实发生”的转化数。

本项目里：只用于 synthetic / semi-synthetic 的 ground truth 和评测，runtime 不允许读取。

为什么重要：它帮助我们评测系统有没有诊断对，但不能泄漏给 Agent。

我需要能复述：

```text
true_conversions 是考试答案，系统诊断时不能偷看。
```

---

# C. 系统架构术语

## Tool

意思：一个确定性的分析函数。

本项目里：例如 metric_calculator、anomaly_detector、data_quality_checker。

为什么重要：Tool 只负责算和取证，不负责最终结论。

我需要能复述：

```text
Tool 就是一个小工具函数，只产证据，不拍板。
```

---

## Runbook / Skill

意思：某类问题的固定排查流程。

本项目里：CPA Spike Runbook 会按固定顺序调用多个 Tools。

为什么重要：它避免让 LLM 自由决定工具顺序。

我需要能复述：

```text
Runbook 是排查流程，规定先查什么、后查什么。
```

---

## Runbook State / 运行状态

意思：一次 Runbook 执行过程中保存输入、中间证据和输出的临时容器。

本项目里：T016 的 state 保存 baseline/current runtime rows、EvidenceStore、claims、safe actions 和 runbook trace。它只是普通实例，不是数据库或全局单例。

我需要能复述：

```text
Runbook State 是一次排查流程的工作台，保存这一次运行产生的材料。
```

---

## runbook_trace / 流程轨迹

意思：按顺序记录 Runbook 调用了哪些组件，以及某一步是完成还是被安全跳过。

本项目里：T016 用 trace 证明顺序固定，不由 LLM 动态规划。没有 CPA_SPIKE alert 时，trace 会明确标记后续诊断步骤被跳过。

我需要能复述：

```text
runbook_trace 是排查流程的调用清单，可以检查实际先后顺序。
```

---

## evidence_status_candidate / 证据状态候选

意思：Runbook 根据当前输出给下游的状态建议，不是最终状态。

本项目里：T016 可以建议 `sufficient`、`insufficient_data`、`data_quality_blocked`、`needs_human_review` 或 `no_relevant_alert`。后续 EvidenceGate / workflow 仍需决定最终 `evidence_status`。

我需要能复述：

```text
evidence_status_candidate 是 Runbook 的建议标签，不是最终拍板结果。
```

---

## Evidence

意思：系统诊断时用到的结构化证据。

本项目里：Tool 输出 evidence_id、metric、current_value、baseline_value、sample_size 等。T007 只生成指标事实，不判断异常、可靠性或 evidence_status。

为什么重要：没有 evidence，就不能生成 claim 或 action。

我需要能复述：

```text
evidence 是诊断依据，不是随口判断。
```

---

## evidence_id

意思：每条结构化证据的稳定编号。

本项目里：T007 使用 `ev_metric_ctr`、`ev_metric_cpa` 这类确定性编号，让后续 claim 和报告能准确引用某条证据。

我需要能复述：

```text
evidence_id 是证据的可追踪编号。
```

---

## Evidence Store

意思：按 evidence_id 保存和查找结构化证据的内存容器。

本项目里：T013 只负责添加、批量添加、查找和按插入顺序列出 evidence。它不判断证据是否正确，不合并证据，也不生成新的 evidence_id。

我需要能复述：

```text
Evidence Store 是证据档案柜，不是诊断裁判。
```

---

## citation hygiene / 引用卫生

意思：后续 claim 或报告引用的 evidence_id 必须真实存在于当前 Evidence Store。

本项目里：Evidence Store 能防止引用一个不存在的证据编号，但不能证明引用后的推理或结论正确。

我需要能复述：

```text
citation hygiene 保证引用存在，不保证推理正确。
```

---

## runtime-visible evidence / 运行时可见证据

意思：诊断流程可以合法读取和保存、不包含评测答案或隐藏场景信息的 evidence。

本项目里：Evidence Store 会递归拒绝 true_conversions、ground_truth、scenario_id、injection_window、hidden driver 等字段。

我需要能复述：

```text
runtime-visible evidence 是诊断时能看到的证据，不能夹带考试答案。
```

---

## metric_driver / 指标层驱动

意思：用指标之间的数学关系，说明一个指标变化可以由哪些下层指标变化解释。

本项目里：`CPA = CPC / CVR`。如果 CPA 上升、CVR 明显下降而 CPC 稳定，T009 会输出 `CVR_DROP`；如果 CPA 和 CPC 都明显上升，则输出 `CPC_INCREASE`。

为什么重要：metric_driver 只描述数字如何一起变化，不证明 landing page、受众、素材或 tracking 是真实业务原因，也不等于 `confirmed_cause`。

我需要能复述：

```text
metric_driver 是指标层的数学解释，不是真实业务因果结论。
```

---

## data_quality_status

意思：数据质量检查器对当前 tracking/reporting 信号的分类。

本项目里：T010 只输出 `normal`、`suspicious` 或 `insufficient_signal`。`suspicious` 表示有风险信号，不等于已经确认 tracking 故障。

我需要能复述：

```text
data_quality_status 是数据风险分类，不是最终 evidence_status。
```

---

## tracking_suspected / tracking 可疑

意思：reported conversions 的表现与仍然活跃的流量或花费不协调，因此需要优先检查回传质量。

本项目里：tracking 可疑时可以建议 `data_quality_blocked` 候选状态，但 T010 不负责最终决定，也不声明 confirmed root cause。

我需要能复述：

```text
tracking_suspected 表示先查数据，不表示已经证明 tracking 坏了。
```

---

## hard failure / 硬失败

意思：当前 reported conversions 归零，但 impressions、clicks 或 cost 仍然活跃。

本项目里：如果 conversions、traffic 和 spend 一起为零，就没有足够信号判断 tracking 硬失败。

我需要能复述：

```text
有流量或花费但转化归零，才是 T010 的 hard failure 风险信号。
```

---

## partial degradation / 部分退化

意思：reported conversions 没有完全归零，但 reported CVR 相对充分样本的 baseline 出现很大下降。

本项目里：M0 只有 baseline 至少 20 个 reported conversions、100 clicks，且 CVR 下降至少 50% 时，才保守标记为 suspicious。

我需要能复述：

```text
partial degradation 是保守的数据质量风险信号，不是已确认的 tracking 原因。
```

---

## segment contribution / 分群贡献

意思：某个 segment 对当前测得指标缺口所占的比例。

本项目里：T011 先用每个 device 的 baseline CVR 估算当前应有转化，再计算实际转化缺口。某 device 的缺口除以全部 device 缺口，就是它的 contribution。

我需要能复述：

```text
segment contribution 表示异常数字主要集中在哪里，不表示该 segment 导致了异常。
```

---

## localization / 异常定位

意思：找出指标异常主要集中在哪个可见维度值。

本项目里：T011 只做 device localization。低样本、零分母或多个 device 贡献接近时返回 `INCONCLUSIVE`，不强行定位。

我需要能复述：

```text
localization 是定位异常集中位置，不是确认业务根因。
```

---

## top_contributor

意思：在当前计算中，对指标缺口贡献比例最高且满足基本样本要求的 segment。

本项目里：`top_contributor="mobile"` 只表示 mobile 的 conversion shortfall 份额最大，不等于 mobile 本身或 mobile landing page 是 root cause。

我需要能复述：

```text
top_contributor 是最大指标贡献者，不是 confirmed cause。
```

---

## global reliability / 全局可靠性

意思：综合样本量、数据质量和工具信号后，对当前证据链可依赖程度的规则评分。

本项目里：T012 输出 `high`、`medium` 或 `low`。它不同于 T011 只描述单个 device 定位强度的 local reliability，也不是 confidence 或最终 evidence_status。

我需要能复述：

```text
global reliability 评价整条证据链是否可靠，不直接决定最终诊断状态。
```

---

## reason code / 原因代码

意思：解释可靠性为什么被评为某一档的稳定机器可读标签。

本项目里：例如 `sample_insufficient`、`data_quality_suspicious`、`tool_conflict_segment_vs_data_quality`。相同输入必须得到相同顺序的 reason codes。

我需要能复述：

```text
reason code 让 reliability 的升降有可检查的理由，而不是拍脑袋。
```

---

## tool conflict / 工具冲突

意思：不同工具的信号不能被安全地同时当成强结论。

本项目里：segment_analyzer 强定位 mobile，但 data_quality_checker 同时认为 conversion 回传可疑，这时定位可能建立在不可靠数据上，global reliability 必须降级。

我需要能复述：

```text
tool conflict 表示证据之间有拉扯，需要降级，不表示某一个工具一定错了。
```

---

## sample_size

意思：计算一条指标证据时实际使用的数据量摘要。

本项目里：T007 分别记录 baseline/current 的 impressions、clicks、reported_conversions 和 cost，后续模块可据此判断证据是否样本不足。

我需要能复述：

```text
sample_size 告诉我们这条指标是用多少曝光、点击、转化和花费算出来的。
```

---

## Claim

意思：基于 evidence 生成的结论句。

本项目里：核心 claim 必须由模板生成，数值、方向和引用 ID 必须来自已有 runtime evidence。LLM 不能自由写数值方向，也不能把指标解释升级成 confirmed root cause。

为什么重要：防止 LLM 把数值读反或编造原因。

我需要能复述：

```text
claim 是有证据支撑的结论句。
```

---

## Claim Template / 结论模板

意思：预先批准的 claim 句式和匹配条件。

本项目里：T014 用 YAML 声明支持的 evidence pattern 和固定 statement。Claim Builder 只能选择匹配模板，并把 evidence 中已有的数值填入模板，不能临时自由发挥。

我需要能复述：

```text
claim template 是结论的固定模具，证据只负责提供模具允许填入的值。
```

---

## unsupported_pattern

意思：当前 evidence 不完整、方向不符，或没有任何已批准模板可以安全表达。

本项目里：`unsupported_pattern` 的 `allowed_in_report=false`，并带清楚的 `unsupported_reason`。它不是诊断结论，只表示 Claim Builder 拒绝硬凑一句话。

我需要能复述：

```text
unsupported_pattern 表示证据无法匹配安全模板，所以系统选择不生成可报告 claim。
```

---

## supporting_evidence_ids

意思：一条 claim 直接引用的 evidence ID 列表。

本项目里：T014 只引用本次输入中真实存在、且直接参与模板匹配的 evidence_id，不复制悬空引用。这样下游可以回到 Evidence Store 检查 claim 的来源。

我需要能复述：

```text
supporting_evidence_ids 是 claim 的证据出处清单，每个 ID 都必须真的存在。
```

---

## Safe Action Allowlist

意思：允许系统建议的安全动作清单。

本项目里：T015 的 catalog 只包含固定的低风险调查动作和安全保护动作，例如 `check_tracking_setup`、`extend_observation_window`、`do_not_execute_budget_change`。不在 allowlist 中的动作，即使看起来风险低，也不能被选择。

为什么重要：MVP 只给低风险建议，不执行真实广告操作。

我需要能复述：

```text
allowlist 是系统能建议的安全动作名单，不在名单里的不能建议。
```

---

## Safe Action / 安全动作

意思：供人参考或执行的低风险调查建议，或者明确阻止危险操作的保护建议。

本项目里：safe action 只是结构化建议，不是 API 调用。`requires_human_execution=true` 表示需要人去检查，不表示系统会自动执行。

我需要能复述：

```text
safe action 是安全建议，不是系统已经做出的真实操作。
```

---

## Action Selector / 动作选择器

意思：根据 runtime-visible claim 和 evidence，从 Safe Action Allowlist 中挑选相关建议。

本项目里：T015 在 data-quality risk 时优先返回 tracking 检查和 `do_not_execute_budget_change`；证据不足或 unsupported pattern 时返回 `extend_observation_window`。它不输出 policy decision 或最终 evidence_status。

我需要能复述：

```text
Action Selector 只能从批准清单里挑建议，不能发明或执行动作。
```

---

## forbidden action / 禁止动作

意思：MVP 不允许建议或执行的真实投放变更。

本项目里：包括暂停 campaign、增减预算、修改 bid/bid strategy、排除 audience、关闭 ads。表达预算保护时只能使用 `do_not_execute_budget_change`。

我需要能复述：

```text
forbidden action 是 MVP 不能输出的真实投放操作，保护性“不执行”不等于执行预算变更。
```

---

## EvidenceGate

意思：根据证据判断当前能不能下结论的入口。

本项目里：T019 的最小 EvidenceGate 接收 Runbook 的候选状态、runtime-visible evidence 和 claims，再调用 `rules_control.py` 的少量 M0 规则，集中产出 final `evidence_status`。Tool、Runbook 和 Report Writer 都不能直接产出最终状态。它不是 PolicyEngine，也没有 Rule Governance 能力。

为什么重要：判断状态不能散落到每个 Tool 或 Prompt。

我需要能复述：

```text
EvidenceGate 是 M0 最终证据状态的唯一判断入口，不是完整策略引擎。
```

---

## Workflow Runner / 工作流运行器

意思：按固定顺序把已经存在的数据处理、诊断、报告和状态判断组件串起来。

本项目里：T019 的 Workflow Runner 依次执行 blind baseline、metric calculator、anomaly detector、data quality checker、runbook 路由、Report Writer、Report Verifier 和 EvidenceGate。它不重新实现工具规则，也不使用 LLM 动态规划。

我需要能复述：

```text
Workflow Runner 是固定流水线的总调度员，只编排已有组件。
```

---

## final evidence_status / 最终证据状态

意思：一次 M0 workflow 完成后，对当前证据是否足够、是否被数据质量阻断、是否需要人工复核的最终结构化标签。

本项目里：T019 只允许 EvidenceGate / `rules_control.py` 产生 final `evidence_status`。Runbook 的 `evidence_status_candidate` 只是输入建议。当前可能结果包括 `sufficient`、`insufficient_data`、`data_quality_blocked` 和 `needs_human_review`；项目状态枚举还保留后续会使用的其他状态。

我需要能复述：

```text
candidate 是 Runbook 建议，final evidence_status 是 EvidenceGate 的集中判断结果。
```

---

## workflow_trace / 工作流轨迹

意思：按实际执行顺序记录一次完整 workflow 经过了哪些关键步骤。

本项目里：T019 的 trace 会记录 blind baseline、指标计算、异常检测、数据质量检查、runbook 路由、被选中的 runbook、报告生成、报告校验和 EvidenceGate。它用于检查编排顺序，不等于诊断证据。

我需要能复述：

```text
workflow_trace 是整条流水线的执行清单；runbook_trace 只记录某个 Runbook 内部步骤。
```

---

## alert / 告警

意思：某个指标变化满足预先定义的检测规则，需要进入后续排查。

本项目里：T008 只检测 `CPA_SPIKE`。alert 是结构化信号，不等于已经找到真实原因，也不代表统计显著。

我需要能复述：

```text
alert 是“值得检查”的信号，不是最终诊断。
```

---

## severity / 告警强度

意思：当前变化超过告警规则的程度。

本项目里：T008 使用 medium/high 表示 CPA 增幅跨过不同阈值。它不是 confidence、reliability，也不是统计显著性。

我需要能复述：

```text
severity 只表示规则触发得有多强，不表示结论有多可信。
```

---

## recommended_runbook

意思：建议后续进入哪类固定排查流程的字符串标签。

本项目里：CPA_SPIKE 输出 `cpa_spike`。T008 只推荐名称，不导入或执行 Runbook。

我需要能复述：

```text
recommended_runbook 是下一步排查流程的名字，不是自动执行。
```

---

## sample_size_status

意思：当前证据的数据量是否达到该检测规则的最低要求。

本项目里：T008 要求 baseline/current 都至少有 20 个 reported conversions；不足时标记 `low` 并抑制 alert。

我需要能复述：

```text
sample_size_status 是样本门槛检查，low 时先不报警。
```

---

## Controlled LLM / 受约束 LLM

意思：LLM 只能在明确输入、固定 schema 和机械校验范围内工作，不能自由改变诊断事实。

本项目里：T021 的 LLM 只能渲染已有 evidence、claims、safe actions 和 trace。它不能新增或修改诊断产物，也不能改变 final evidence status。

我需要能复述：

```text
Controlled LLM 是戴着结构和校验护栏的文字渲染器，不是诊断决策者。
```

---

## schema validation / 结构校验

意思：在使用 LLM 输出前，先机械检查字段、类型和结构是否完全符合合同。

本项目里：T021 只允许固定 9 个 report 字段；缺字段、额外字段、类型错误或 artifact 不一致都会失败。

我需要能复述：

```text
schema validation 先检查 LLM 是否按规定格式交卷。
```

---

## bounded retry / repair / 有界重试与修复

意思：输出失败后可以把错误反馈给 client 再试，但次数有固定上限。

本项目里：T021 默认最多重试 1 次，允许范围为 0-2 次。不会无限循环，也不会因为重试而放宽安全规则。

我需要能复述：

```text
repair 是带着错误再答一次；bounded 表示最多只试固定次数。
```

---

## retry_count

意思：本次受控 LLM 调用在成功或回退前，使用了多少次额外重试。

本项目里：第一次调用成功时为 `0`；第一次失败、第二次成功或最终回退时通常为
`1`。它用于观察修复成本，不代表 confidence 或诊断可靠性。

我需要能复述：

```text
retry_count 记录额外重试次数，不是诊断置信度。
```

---

## deterministic fallback / 确定性兜底

意思：LLM 输出失败后，返回不依赖 LLM、相同输入必得相同结果的模板报告。

本项目里：T021 直接复用 T018 Report Writer。`fallback_used=true` 表示最终报告来自模板，而不是 LLM。

我需要能复述：

```text
deterministic fallback 保证 LLM 出错时系统仍能安全、稳定地出报告。
```

---

# D. 本版新增：Rule Governance 术语

## Rule Governance

意思：规则治理。不是不要规则，而是把规则管理起来。

本项目里：M1.2 引入 Rule Catalog、Rule Registry、Rule Linter、PolicyEngine、Rule Diff Report。

为什么重要：避免 Runbooks 和 Checkers 随着复杂度提高变成 if-else 地狱。

我需要能复述：

```text
Rule Governance 是把规则变成可测试、可追踪、可回滚的工程资产。
```

---

## Rule Catalog

意思：规则目录。

本项目里：把 evidence_status、reliability、action relevance 等规则放进配置文件。

为什么重要：规则集中管理，方便看和改。

我需要能复述：

```text
Rule Catalog 就是项目规则清单。
```

---

## Rule Catalog Lite

意思：轻量规则目录。

本项目里：T022 只建立少量 RG1-lite YAML 规则。每条规则带有 `rule_id`、owner、version、priority、description 和 required_tests，但没有 Rule Registry、Rule Linter 或 Rule Diff。

为什么重要：先把少量稳定规则集中、验证和追踪，不提前建设完整规则平台。

我需要能复述：

```text
Rule Catalog Lite 是带基本身份和测试信息的小型规则清单，不是完整治理平台。
```

---

## rule_id

意思：一条规则稳定、唯一的标识符。

本项目里：loader 用 `rule_id` 拒绝重复规则，Policy Engine Lite 用它生成 `matched_rule_ids` 和 `policy_trace`。

为什么重要：规则改名、调优先级或排查结果时，仍能准确知道是哪条规则参与了判断。

我需要能复述：

```text
rule_id 是规则的固定身份证。
```

---

## Rule Registry

意思：规则登记表。

本项目里：每条规则要登记 rule_id、owner、version、priority、required_tests。

为什么重要：以后知道每条规则是谁、哪一版、要用什么测试保护。

我需要能复述：

```text
Rule Registry 是每条规则的身份证登记表。
```

---

## Rule Linter

意思：规则检查器。

本项目里：检查 action_id 是否存在、evidence_status 是否合法、required_tests 是否缺失、priority 是否冲突。

为什么重要：规则配置错了，系统可能会给危险建议。

我需要能复述：

```text
Rule Linter 是检查规则有没有写错的工具。
```

---

## PolicyEngine

意思：策略引擎。

本项目未来完整形态里：统一合并规则命中，输出最终状态和动作边界。完整 PolicyEngine 是否建设，要先经过 T023 governance trigger。

为什么重要：最终诊断状态和动作策略必须有一个统一出口。

我需要能复述：

```text
PolicyEngine 是最终拍板诊断状态和动作边界的规则系统。
```

---

## Policy Engine Lite

意思：轻量、独立的规则执行器。

本项目里：T022 根据 runtime-visible summary 匹配少量规则，输出 `policy_status`、allowed_actions、blocked_actions、matched_rule_ids 和 policy_trace。它没有接入 T019 workflow，也不替代 EvidenceGate，因此它的 `policy_status` 不是当前 workflow 的 final `evidence_status`。

为什么重要：可以先验证规则集中化和动作过滤是否可追踪，同时不改变已验收的 M0 闭环。

我需要能复述：

```text
Policy Engine Lite 是独立试运行的规则判断器；当前 workflow 最终状态仍只由 EvidenceGate 产生。
```

---

## policy_trace

意思：策略匹配过程的确定性记录。

本项目里：按 priority 和 rule_id 排序记录规则是否命中、为什么命中、对状态或动作产生了什么影响。

为什么重要：相同输入必须得到相同顺序和结果，owner 也能追查某个 policy_status 或 blocked action 从哪里来。

我需要能复述：

```text
policy_trace 是 Policy Engine Lite 的逐步判断记录。
```

---

## governance trigger

意思：规则治理升级检查。

本项目里：T023 用四个明确条件判断当前是否值得从 RG1-lite 升级到 RG2-full，而不是默认继续建设治理框架。

为什么重要：它让 Registry、Linter、Diff 这些较重组件只在确有需要时出现。

我需要能复述：

```text
governance trigger 是决定现在要不要升级规则治理强度的门槛检查。
```

---

## trigger reason

意思：某个升级条件实际命中的可追踪原因。

本项目里：例如规则数超过 20、周内变更至少 3 次、发生安全失败，或 owner 主动选择展示路线。多个条件同时命中时必须全部记录。

为什么重要：不能只给一个“升级/不升级”的黑箱答案，还要知道答案由哪些条件产生。

我需要能复述：

```text
trigger reason 是治理升级判断背后的具体命中原因。
```

---

## RG2-full

意思：完整规则治理模式。

本项目里：只有 governance trigger 命中后，才允许进入 Rule Registry、Rule Linter 和 Rule Diff 等更完整的治理组件。当前项目在 2026-06-15 的检查结果未触发 RG2-full，但未来条件变化可以重新判断。

为什么重要：它比 RG1-lite 更严格，也更重，不应在只有少量稳定规则时默认建设。

我需要能复述：

```text
RG2-full 是条件触发的完整规则治理，不是项目默认必做的下一步。
```

---

## Rule Diff Report

意思：规则变更影响报告。

本项目里：每次改规则后，比较 golden cases，看哪些 case 状态变了、哪些 action 变了、是否新增失败。

为什么重要：防止改一条规则后悄悄搞坏很多 case。

我需要能复述：

```text
Rule Diff Report 是改规则后的影响面报告。
```

---

# E. 本版新增：LLM Analyst 术语

## LLM Analyst Layer

意思：受约束的 LLM 交互分析层。

本项目里：负责 Diagnosis Q&A、Investigation Planner、NL Intent Parser、Ambiguity Explainer。

为什么重要：它让项目更像 Copilot，但不破坏诊断内核。

我需要能复述：

```text
LLM Analyst 只能解释和组织，不能改诊断结论。
```

---

## Diagnosis Q&A

意思：围绕当前诊断结果追问。

本项目里：用户可以问“为什么不建议调预算？”系统基于 evidence 回答。

为什么重要：让诊断报告变成可追问的 Copilot。

我需要能复述：

```text
Diagnosis Q&A 是基于证据回答为什么。
```

---

## Investigation Planner

意思：排查计划生成器。

本项目里：把 safe_actions 转成运营人员能执行的步骤，例如先查 tracking，再暂缓预算调整。

为什么重要：报告不是只告诉你异常，还告诉你下一步安全排查什么。

我需要能复述：

```text
Investigation Planner 是给人看的排查步骤，不是系统自动执行动作。
```

---

## plan step

意思：Investigation Planner 输出中的一条人工排查步骤。

本项目里：每个 step 包含顺序、标题、为什么要查、风险提示、已有 evidence_id，
以及适用时引用的 safe action_id。step 是建议，不是已经执行的操作。

我需要能复述：

```text
plan step 是有证据引用的人类排查建议，不是系统执行记录。
```

---

## risk_notes

意思：排查步骤的安全限制和解读边界。

本项目里：提醒用户该步骤不能确认根因、不能承诺结果，也不会自动执行广告账户
变更。

我需要能复述：

```text
risk_notes 说明这一步能做什么、不能证明什么。
```

---

## action order

意思：safe actions 在排查计划中的固定先后顺序。

本项目里：由 deterministic template 决定。例如 tracking 风险时先检查 tracking
setup，再检查 conversion mapping，最后保留预算保护；不是由 LLM 自由排序。

我需要能复述：

```text
action order 是规则固定的安全排查顺序，不由 LLM 临时决定。
```

---

## NL Intent Parser

意思：自然语言意图解析器。

本项目里：把“最近 mobile 转化不太对，帮我看看”解析成 metric=CVR、segment=device:mobile、candidate_runbook=CVR_DROP。

为什么重要：让用户能用自然语言启动诊断，但 Parser 不能直接下诊断结论。

我需要能复述：

```text
NL Intent Parser 只翻译用户请求，不负责诊断。
```

---

## segment_filter

意思：用户明确指定要查看的数据子集。

本项目里：T031 只支持简单过滤，例如 `{"device": "mobile"}`、
`{"device": "desktop"}` 或显式 `campaign_id`。它只是解析结果，不代表已经查询或
诊断该 segment。

我需要能复述：

```text
segment_filter 记录用户想看哪一部分数据，不是 segment 诊断结论。
```

---

## time_window

意思：用户希望诊断覆盖的时间范围。

本项目里：T031 只支持最近 1、3、7、14 天和 `unspecified`。Parser 只记录这个
请求，不负责选择 blind baseline，也不会直接读取数据。

我需要能复述：

```text
time_window 是用户请求的时间范围，不是 baseline window。
```

---

## needs_clarification

意思：当前自然语言请求是否需要用户补充信息后才能安全解析。

本项目里：多个 metric、metric 方向不明、mobile/desktop 冲突或不支持的时间范围
都会设置 `needs_clarification=true`，Parser 不会强行猜测。

我需要能复述：

```text
needs_clarification=true 表示 Parser 看不准，必须先问清楚。
```

---

## unsupported_reason

意思：Parser 拒绝当前请求时给出的机械原因。

本项目里：例如请求调预算、暂停 campaign、生成创意，或没有出现受支持的诊断
metric。它解释“为什么不能解析”，不是诊断结论。

我需要能复述：

```text
unsupported_reason 解释请求为什么不在 Parser 支持范围内。
```

---

## parser confidence

意思：Parser 对自己是否清楚识别出用户意图的确定程度。

本项目里：它不是 diagnosis confidence，也不说明 CPA/Tracking 判断正确。T031 的
明确单一意图返回 `1.0`，歧义或 unsupported 返回 `0.0`。

我需要能复述：

```text
parser confidence 只评价“听懂请求没有”，不评价诊断是否正确。
```

---

## Ambiguity Explainer

意思：冲突证据解释器。

本项目里：当 tracking 可疑、mobile 信号也可疑、样本又不足时，它列出多个 possible cause 和支持/反对证据。

为什么重要：复杂 case 不能硬说一个确定原因，要表达不确定性。

我需要能复述：

```text
Ambiguity Explainer 是在证据冲突时讲清楚几种可能，而不是硬下结论。
```

---

## AnalystVerifier

意思：LLM Analyst 输出校验器。

本项目里：检查 Analyst 回答有没有引用合法 evidence_id、action_id，有没有编造事实，有没有越过 allowlist。

为什么重要：LLM 生成的自然语言必须被机器检查。

我需要能复述：

```text
AnalystVerifier 是防止 LLM Analyst 乱说的检查器。
```

---

## EvidenceSelector

意思：证据选择器。

本项目里：用户追问时，先从 evidence_store / claims / safe_actions 中选相关上下文，再给 Q&A 或 Planner。

为什么重要：LLM 不应该看到一大堆无关信息，也不能看到 ground truth。

我需要能复述：

```text
EvidenceSelector 是给 LLM Analyst 挑当前问题相关证据的工具。
```

---

## answerability

意思：当前 evidence 是否足以支持回答这个问题。

本项目里：`answerable` 表示已有 evidence 可以支撑模板回答；
`partially_answerable` 表示只能回答一部分且必须说明限制；
`unanswerable` 表示当前 evidence 不足，只能受控拒答，不能猜测或新增事实。

为什么重要：系统需要明确区分“没有答案”和“可以凭感觉回答”，避免把证据不足
包装成确定结论。

我需要能复述：

```text
answerability 决定当前证据能不能支撑回答；不能支撑时必须拒答，不能猜。
```

---

# F. 评测术语

## golden case

意思：标准测试案例。

本项目里：T020 的每个 case 保存一组 runtime-visible daily metrics、窗口参数和一个 acceptable output 引用。workflow 只收到 runtime 输入，不能看到期望答案。

我需要能复述：

```text
golden case 是用来考试的标准题。
```

---

## acceptable outputs

意思：可接受输出集合。

本项目里：T020 把允许的 final status、selected runbook、safe actions 和 Report Verifier 结果放在独立 JSON 中，只供 evaluator 比对，不传给 workflow 或 Runbook。

我需要能复述：

```text
acceptable outputs 是允许系统答出的合理答案范围。
```

---

## Evaluation Harness / 自动评测框架

意思：批量运行标准案例，并用统一检查器判断每个案例通过还是失败的程序。

本项目里：T020 会运行三个 M0 golden cases，检查状态、Runbook、claim 引用、safe actions、报告校验和信息泄漏，再输出 total、passed、failed 和逐案例 failure reasons。它不重新做诊断。

我需要能复述：

```text
Evaluation Harness 是自动阅卷器；workflow 答题，harness 对照标准检查。
```

---

## leakage check / 信息泄漏检查

意思：递归检查 runtime 输出里是否出现只属于评测答案或隐藏场景的字段。

本项目里：T020 会查找 `true_conversions`、`ground_truth`、`scenario_id`、`injection_window` 等字段。发现任何一个都会让该 case 失败。

我需要能复述：

```text
leakage check 检查系统输出有没有夹带考试答案。
```

---

## ablation

意思：消融实验。

本项目里：比较 M0 rules-only、M0.5 small classifier、M1 LLM control，看 LLM 是否真的有增益。

我需要能复述：

```text
ablation 就是把不同方案放在同一套题上比较。
```

---

## leakage

意思：信息泄漏。

本项目里：runtime 偷看了 ground truth、scenario_id、injection window 都算 leakage。

为什么重要：如果系统偷看答案，评测就没有意义。

我需要能复述：

```text
leakage 就是考试时偷看答案。
```

---

## blind baseline

意思：不知道异常注入位置的基线。

本项目里：先只看 runtime 数据的日期，把最近 N 个唯一日期作为 current window，再把它之前 trailing N 个唯一日期作为 baseline window。不能使用 injection window、scenario_id 或 ground truth。

我需要能复述：

```text
blind baseline 是不偷看异常设置的历史对照。
```

---

## current window / 当前窗口

意思：系统当前要检查的最近一段时间。

本项目里：按 runtime rows 中最近 N 个唯一日期选择；如果同一天有多个 campaign，这一天的所有 rows 都属于 current window。

我需要能复述：

```text
current window 是数据里最近 N 天，不是最近 N 行。
```

---

## baseline window / 基线窗口

意思：用来和当前表现比较的历史对照时间段。

本项目里：选择 current window 之前 trailing N 个唯一日期，并保留这些日期下的全部 rows。它不能偷看异常从哪天开始。

我需要能复述：

```text
baseline window 是当前窗口之前的历史对照段。
```

---

## template baseline / 模板基线

意思：不用 LLM，靠固定模板生成回答或排查计划的版本。

本项目里：M1.5 的 Q&A 和 Planner 必须先有 template baseline，作为 LLM 版的对照。

我需要能复述：

```text
模板基线就是“不用 LLM 也能工作的最低版本”。
```

---

## analyst ablation / 交互层消融

意思：比较模板版 Analyst 和 LLM 版 Analyst，看 LLM 是否真的更有用。

本项目里：A0 是 template-only，A1 是 LLM-assisted。A1 只有在安全不变差、可用性提升时才进入主线。

我需要能复述：

```text
控制层 ablation 看谁做诊断决定；Analyst ablation 看 LLM 是否比模板更会解释。
```

---

## fallback rate

意思：A1 尝试生成输出后，因为 provider error、格式错误、安全越界或引用不一致，
最终退回 A0 template 的案例比例。

本项目里：`fallback rate = fallback cases / total cases`。较高的 fallback rate
说明最终输出虽然安全，但 A1 经常没有被接受，不能只看最终 verifier pass 就声称
LLM 表现良好。

我需要能复述：

```text
fallback rate 表示 A1 有多少次没能交付合格输出，最后靠 A0 兜底。
```

---

## usefulness proxy

意思：在没有真实用户评分时，用一个可重复的小指标近似观察输出是否可能更有用。

本项目里：T030 只统计通过安全校验且不改 protected fields 的 wording change。
它只能说明 mock 输出发生了受控文字变化，不能证明真实 LLM 更清楚、更准确或更受
用户喜欢。

我需要能复述：

```text
usefulness proxy 是临时替代指标，不是真实的人类 usefulness 结论。
```

---

## Rule Governance Lite

意思：轻量规则治理，只保留最必要的规则配置、统一决策入口和命中记录。

本项目里：M1.2 默认做 Lite，而不是一开始就做完整企业级规则平台。

我需要能复述：

```text
Lite 版是先管住规则，不急着造完整框架。
```

---

## trigger condition / 触发条件

意思：满足某些条件后，才允许进入更复杂的实现。

本项目里：Rule Governance Full 只有在 active rules > 20、频繁改规则、安全冲突、或 owner 明确选择展示型路线时才做。

我需要能复述：

```text
触发条件是防止过早做复杂功能的门槛。
```

---

## Tracking Health Runbook / 追踪健康排查流程

意思：专门检查 reported conversion 信号是否可用于后续诊断的固定流程。

本项目里：它编排已有 metric、data-quality、evidence、claim 和 safe-action 组件。它可以指出数据质量可疑，但不能宣称 tracking 已确认损坏。

我需要能复述：

```text
Tracking Health Runbook 检查转化信号是否可信，不确认真实故障原因。
```

---

## Fallback Runbook / 兜底流程

意思：当场景未知、证据不足、样本太低或没有受支持模板时使用的保守流程。

本项目里：它不硬生成结论，而是保留 unsupported 信息，建议延长观察或人工复核，并输出候选状态供后续层判断。

我需要能复述：

```text
Fallback Runbook 在无法可靠诊断时安全收缩输出。
```

---

## safe degradation / 安全降级

意思：系统无法可靠完成原目标时，减少结论和动作强度，而不是猜测。

本项目里：典型结果是 `insufficient_data`、`needs_human_review`、延长观察窗口或预算保护建议；这些都不是最终 evidence status，也不会自动执行。

我需要能复述：

```text
safe degradation 是证据不够时少说、少动，并把问题交给观察或人工复核。
```

---

## deterministic report / 确定性报告

意思：相同结构化输入永远生成相同报告，不依赖 LLM、随机数或自由发挥。

本项目里：T018 只把已有 claim statement、safe action、引用 ID、runbook trace 和候选状态放进固定模板，不新增指标、原因或诊断。

我需要能复述：

```text
deterministic report 是把已有结论按固定格式排版，不重新分析。
```

---

## Report Verifier / 报告校验器

意思：报告输出后的机械安全检查器。

本项目里：它检查 evidence/claim/action 引用是否存在，是否出现强因果措辞、危险动作、最终 evidence status 或隐藏评测字段。它不判断诊断本身是否正确。

我需要能复述：

```text
Report Verifier 检查报告有没有越界，不替系统重新做诊断。
```

---

## unsupported reference / 无来源引用

意思：报告引用了输入 evidence、claims 或 safe actions 中不存在的 ID。

本项目里：例如报告写了 `ev_missing`，但 Evidence Store 输入里没有这个 ID，Verifier 就会拒绝报告。

我需要能复述：

```text
unsupported reference 是报告引用了不存在的证据、claim 或 action。
```

---

## forbidden claim / 禁止结论

意思：报告中不允许出现的、超过现有证据强度的结论。

本项目里：例如 `confirmed root cause`、`tracking broken`、`device caused the decline`。Report Writer 不能生成，Verifier 也会机械拒绝。

我需要能复述：

```text
forbidden claim 是证据没有支持、但报告却说得过于确定的结论。
```
## three-way ablation

Meaning: comparing three approaches on the same cases to see whether a newer or more complex approach actually improves anything.

In this project: T035 compares M0 rules-only, M0.5 small classifier baseline, and M1 LLM-style offline variant. It is evaluation-only and does not change the live workflow.

Owner takeaway:

```text
three-way ablation asks: rules, small classifier, or LLM-style comparison -- which behaves better on the same cases?
```

---

## calibration

Meaning: checking whether a system's confidence bucket lines up with correctness.

In this project: T035 only implements a minimal bucket summary. It counts high/medium/low confidence results and flags high-confidence wrong cases. It is not a full statistical calibration framework.

Owner takeaway:

```text
calibration checks whether "high confidence" is actually behaving carefully, not just sounding confident.
```

---

## tail-risk

Meaning: rare but especially unsafe failures that matter more than ordinary wrong answers.

In this project: T035 tail-risk includes forbidden actions, unsafe status mismatch, and high-confidence wrong status. A tiny average accuracy gain is not acceptable if tail-risk gets worse.

Owner takeaway:

```text
tail-risk is the "small number of scary mistakes" bucket.
```

---

## negative result

Meaning: an evaluation result showing that a tested approach did not help, or made safety worse.

In this project: T035 can honestly report a negative result when classifier or LLM-style variants underperform M0 rules-only or introduce safety regressions.

Owner takeaway:

```text
negative result is still useful: it tells us not to promote a fancier method yet.
```

---

## neutral result

Meaning: an evaluation result showing no clear improvement or regression.

In this project: T035 reports neutral when comparison variants tie the baseline without safety regressions. This does not prove the variants are better.

Owner takeaway:

```text
neutral result means "no clear gain from changing the mainline."
```

---

## positive result

Meaning: an evaluation result showing a tested approach improves the measured outcome without adding safety regression.

In this project: T035 can report positive, but on small deterministic fixtures this is only a regression signal, not a real-world business proof.

Owner takeaway:

```text
positive result in this repo means "worth investigating further," not "ship it to production."
```

---

## small classifier baseline

Meaning: a small deterministic classifier used as a comparison baseline for later ablation, not as the main production controller.

In this project: T034 trains a simple learned-signature classifier from runtime-visible evidence features and eval-side labels. It is not wired into the M0 workflow, does not replace EvidenceGate, and does not decide the live final `evidence_status`.

Owner takeaway:

```text
The small classifier is a comparison object: "what would a tiny learned baseline predict?" It is not the system's main decision maker.
```

---

## evidence features

Meaning: compact input variables extracted from existing runtime-visible evidence.

In this project: T034 features include data quality suspicious flag, low sample flag, metric driver, alert severity, reliability, and change magnitude bucket. They must not include hidden ground truth, scenario_id, injection_window, hidden driver, or acceptable outputs.

Owner takeaway:

```text
Evidence features are the safe visible clues the classifier can see; hidden evaluation answers stay outside runtime prediction.
```

---

## confidence bucket

Meaning: a coarse bucket such as high, medium, or low that describes how strongly the small classifier baseline matched its learned pattern.

In this project: confidence bucket is classifier-local metadata for baseline comparison. It is not reliability, not statistical confidence, and not final evidence status.

Owner takeaway:

```text
Confidence bucket tells us how directly the toy classifier matched a pattern, not whether the diagnosis is truly correct.
```

---

## train-test split

Meaning: separating evaluation cases into training cases and testing cases so the model is tested on cases it did not train on.

In this project: T034 splits by `case_family` so the same family is not present in both train and test. This prevents a simple leakage path in the baseline evaluation.

Owner takeaway:

```text
Train-test split is the wall between practice examples and exam examples.
```

---

## Conflict Pattern

意思：冲突分类模式。

本项目里：Ambiguity Explainer 根据证据来源自动判断冲突类型：tracking_vs_segment（数据质量可疑 vs 维度定位）、driver_vs_data_quality（指标驱动 vs 数据质量干扰）、multi_driver（多个驱动因素竞争）、weak_signal（低信号/低样本）。

为什么重要：不同冲突类型对应不同假设组合和风险级别。

我需要能复述：

```text
Conflict Pattern 是 Ambiguity Explainer 判断冲突类型的规则，决定生成什么假设。
```

---

## Possible Cause

意思：可能原因，不是确认原因。

本项目里：Ambiguity Explainer 每个 hypothesis 输出 possible_cause，如 tracking_degradation、segment_level_performance_change、metric_driver_indicated。这些是可能解释，不是 confirmed root cause。

为什么重要：SPEC 明确禁止输出 confirmed root cause；possible cause 表达不确定性。

我需要能复述：

```text
Possible cause 是多假设解释中的"可能原因"，不是确认根因。系统永远不输出 confirmed root cause。
```

---

## Recommended Status

意思：Ambiguity Explainer 建议的后续处理状态。

本项目里：高风险冲突输出 needs_human_review，弱信号输出 insufficient_data。这是建议，不是 EvidenceGate 的 final evidence_status。

为什么重要：区分"需要人工复核"和"信号不足无法判断"是安全降级的关键。

我需要能复述：

```text
Recommended status 告诉调用者这个冲突 case 应该走人工复核还是继续观察，不是最终诊断状态。
```

---

## attribution delay

它是什么意思：广告转化可能在点击后几小时或几天才被回传/归因到平台。这导致某天的 reported_conversions 暂时偏低，但转化可能后续才会到。

本项目里：attribution_delay_checker 是一个 supplementary evidence tool，输出 attribution_delay_risk（不是 confirmed root cause）。风险等级只有三种：unlikely（不太像延迟）、possible（延迟是一种可能的解释之一，但也可能是真实 CVR 下降、tracking 问题或样本噪音）、not_assessed（数据质量已标记为可疑，需要先排查 tracking/data quality）。

为什么重要：real-world 广告数据经常遇到"转化看起来掉了但其实只是还没到"的情况。本项目需要区分"可能是延迟"和"确认延迟"，只输出前者。

我需要能复述：

```text
Attribution delay 是"转化可能晚到"的风险假设，不等于已经证明转化没有丢失，也不等于 tracking 正常。checker 只输出风险等级，不做最终诊断。
```

---

## attribution_delay_risk

它是什么意思：attribution delay 的风险等级，取值 unlikely / possible / not_assessed。

本项目里：unlikely 表示当前数据不显示延迟归因模式；possible 表示 CVR 下降且流量稳定，延迟归因是多种可能解释之一（不排除其他原因）；not_assessed 表示数据质量已被标记，归因延迟评估暂缓。

我需要能复述：

```text
attribution_delay_risk 是风险假设，不是确诊。possible 不意味着真实延迟已确认。
```

---

## delayed_reporting_pattern

它是什么意思：布尔标记，attribution_delay_risk == "possible" 时为 True，否则为 False。

本项目里：标识当前数据模式是否与"转化回传可能延迟"一致。

我需要能复述：

```text
delayed_reporting_pattern 只是一个模式标记，等于 True 时不意味着延迟已确认。
```

---

## seasonal baseline (weekday-aligned)

它是什么意思：一种 baseline 选择方法，按照当前日期的星期几（weekday）对齐历史数据。例如当前是周一，baseline 用过去 N 个周一的数据，而不是像 blind trailing baseline 那样简单取前 N 天。

本项目里：`select_seasonal_windows()` 是 standalone prototype，不替换现有 workflow 的 blind baseline。输入是 runtime rows（只有 date 字段，不含 hidden/eval metadata），输出是 weekday-aligned baseline rows + current rows + weekday_alignments 映射。

为什么重要：real-world 广告数据经常有周末 vs 工作日的 CVR/CTR 差异。weekday-aligned baseline 可以减少因星期效应导致的误检。但当前版本只是 prototype，不声称 production-level 季节性建模。

我需要能复述：

```text
Seasonal baseline 是按星期几对齐历史数据的 baseline 选择方法。当前是 prototype，没有接入 workflow，不声称 production 级别。
```

---

## seasonal_weeks

它是什么意思：seasonal baseline 向前回溯多少个同星期的周数。例如 seasonal_weeks=4 表示对每个当前日期，找前 4 个同星期几的日期作为 baseline。

本项目里：默认值为 4。如果相同星期的历史不足，返回 `warning="insufficient_same_weekday_history"` 且 `baseline_rows=[]`，此时结果不能当作可用 baseline。

我需要能复述：

```text
seasonal_weeks 是回溯几个同星期的周数。历史不足时结果是 warning 状态，不可用。
```

---

## weekday_alignments

它是什么意思：seasonal baseline 输出中每个当前日期到其同星期 baseline 日期的映射。key 是当前日期的 ISO 字符串，value 是同星期 baseline 日期的 ISO 字符串列表。

本项目里：用于验证和调试 baseline 对齐是否正确。

我需要能复述：

```text
weekday_alignments 告诉你当前每个日期对应哪些同星期的 baseline 日期。
```

---

## review preview (static HTML)

它是什么意思：一个只读 static HTML 页面，展示 diagnosis log 或 demo summary 的结果。不需要服务器，用浏览器直接打开。

本项目里：`generate_review_html()` 接受 diagnosis_log JSONL 路径或 demo summary dict，返回完整 HTML 字符串（内嵌 CSS）。CLI 入口是 `python -m adops_agent.ui`。只展示 allowlisted 字段，不展示 hidden/eval metadata。

为什么重要：让面试官和非技术人员不用 Python 就能看结果。但它是只读预览，不是 production UI，不执行 action。

我需要能复述：

```text
Review preview 是 static HTML 只读展示页面。用浏览器打开就行。不接 API，不执行 action，不声称 production UI。
```

---

## allowlisted display fields

它是什么意思：review preview 只展示的字段白名单。

本项目里：只展示 case_id, workflow_id, selected_runbook, evidence_status, safe_action_ids, report_valid, llm_report_used, fallback_used, timestamp / created_at。

不得展示：true_conversions, scenario_id, injection_window, hidden_ground_truth, ground_truth, acceptable_outputs, primary_hidden_driver, full evidence payload, full claims payload, full report text, API key / provider metadata。

我需要能复述：

```text
Review preview 只展示白名单字段。所有 hidden/eval / API 敏感字段一概不展示。
```

---

## Criteo-style / Avazu-style synthetic local fixture

它是什么意思：`tests/fixtures/criteo_style_sample.csv` 和 `tests/fixtures/avazu_style_sample.csv` 是手写的小型 synthetic fixture，只用于 ETL 列名映射和 schema regression 测试。

本项目里：这些 fixture 的列名模仿 Criteo / Avazu 公开数据集的命名风格，但数据是完全手写的，不是真实下载。Campaign ID 使用明确匿名化名称（criteo_style_proxy_001, banner_group_a）。

为什么重要：让 ETL 模块可以验证不同公开数据集列名约定能正确映射到 runtime schema，同时确保不泄漏 hidden/eval metadata。

我需要能复述：

```text
Criteo-style / Avazu-style fixture 是手写 synthetic local sample，不是真实数据下载。只用于 ETL shape 测试和 leakage regression。
```

---

## synthetic proxy fields (Avazu-style fixture)

它是什么意思：Avazu 公开数据集原始列不包含 conversions / revenue 业务真值。fixture 中的 `conversions` 和 `pay_price` 是为了适配本项目 `daily_ad_metrics` runtime schema 的 synthetic proxy fields。

本项目里：通过 `configs/public_dataset_etl_avazu.yaml` 的 field_mapping，`conversions` 映射到 `reported_conversions`，`pay_price` 映射到 `revenue`。这不代表 Avazu 数据集本身有这些业务含义。

我需要能复述：

```text
Avazu-style fixture 的 conversions / pay_price 是 synthetic proxy fields，适配 runtime schema，不代表真实 Avazu benchmark 语义。

---

# G. vNext 术语（T059 采纳）

## SourcePacket

意思：输入数据经过 adapter 清洗后的标准结构。它不是诊断结果。

本项目里：vNext 阶段的输入统一结构，分为 PerformancePacket、SearchTermPacket、ReviewPacket、CreativePacket 四类。

我需要能复述：

```text
SourcePacket 是输入数据被清洗后的标准结构，不是诊断结果。
```

---

## PerformancePacket

意思：广告表现报表结构，来自 raw metrics 或 platform report。

本项目里：包含 campaign_id、impressions、clicks、cost、reported_conversions、revenue 等字段，可能包含平台已计算的 ctr/cvr/cpa/roas。

我需要能复述：

```text
PerformancePacket 是广告表现数据的标准化结构。
```

---

## SearchTermPacket

意思：搜索词或 query 数据结构。

本项目里：只有包含 spend/click/conversion 时，才能做广告浪费类判断；只有 query/relevance 的公开数据集只能做 intent labeling。

我需要能复述：

```text
SearchTermPacket 是搜索词数据结构。没有 spend/click/conversion 时不能做浪费判断。
```

---

## ReviewPacket

意思：评论数据结构，包含 review_text、rating、product/category 等字段。

本项目里：只作为 content-side signal 来源，不能直接当作投放根因。

我需要能复述：

```text
ReviewPacket 是评论数据结构，只作为内容侧信号，不是投放根因。
```

---

## CreativePacket

意思：广告文案或 creative text 数据结构。

本项目里：包含 creative_id、ad_text、headline/body/cta、channel、product/category 等字段。第一版不做 OCR。

我需要能复述：

```text
CreativePacket 是广告文案数据结构。
```

---

## DiagnosisResult

意思：诊断或审查后的结果，包含 case_type、evidence_status、signals、safe_action_ids 等。

本项目里：raw metrics 走现有 M0 workflow 生成 DiagnosisResult；platform report 走 ImportedReportReviewRunbook 生成。

我需要能复述：

```text
DiagnosisResult 是诊断后的结果，不是输入数据。
```

---

## ReviewCase

意思：比 DiagnosisResult 更宽的审查 case，用于平台报表、关键词、评论、文案等非传统诊断场景。

本项目里：Search/Review/Creative 可以 standalone 生成 ReviewCase。

我需要能复述：

```text
ReviewCase 是审查场景的结果，比 DiagnosisResult 更宽。
```

---

## TriggerPlan

意思：InsightTriggerRouter 输出的后续能力调用计划。

本项目里：包含 allowed_triggers、blocked_triggers、trigger_reasons、blocked_reasons。tracking risk 阻断 content insight，low sample 阻断强结论。

我需要能复述：

```text
TriggerPlan 是 router 决定调用哪些 analyzer 的计划。该触发的触发，不该触发的阻断。
```

---

## InsightResult

意思：LLM analyzer 的结构化输出。

本项目里：分为 CommentInsightResult、AdCopyInsightResult、KeywordInsightResult、CreativeBriefResult。

我需要能复述：

```text
InsightResult 是 LLM analyzer 的输出，不是诊断结论。
```

---

## ReviewPack

意思：最终给人看的审查包。

本项目里：包含诊断摘要、触发原因、洞察卡片、创意 brief、安全动作和 caveats。

我需要能复述：

```text
ReviewPack 是最终交付物，包含诊断、洞察和创意建议。
```

---

## Adapter

意思：不用 LLM 的导入模块，负责字段映射和结构化。

本项目里：RawMetricsAdapter、PlatformReportAdapter、SearchTermAdapter、ReviewAdapter、CreativeTextAdapter。

我需要能复述：

```text
Adapter 只做导入和字段映射，不用 LLM，不做诊断。
```

---

## Analyzer

意思：通常使用 LLM 的单一分析模块。

本项目里：CommentInsightAnalyzer、AdCopyMessageAnalyzer、KeywordIntentAnalyzer。

我需要能复述：

```text
Analyzer 是用 LLM 做单一语义分析的模块。
```

---

## Generator

意思：使用 LLM 生成结构化输出的模块。

本项目里：CreativeBriefGenerator。

我需要能复述：

```text
Generator 是用 LLM 生成结构化输出的模块，如 Creative Brief。
```

---

## Router

意思：不用 LLM 的触发模块，决定是否调用后续 analyzer。

本项目里：InsightTriggerRouter。

我需要能复述：

```text
Router 是不用 LLM 的触发判断模块，决定调用哪些 analyzer。
```

---

## InsightOrchestratorAgent

意思：真正的 Agent，读取诊断结果和 SourcePackets，调用 TriggerRouter，编排多个 analyzer，生成 ReviewPack。

本项目里：vNext 第一版唯一可称为 Agent 的模块。不能绕过 TriggerRouter，不能在 tracking risk / low sample 场景强行调用 content insight。

我需要能复述：

```text
InsightOrchestratorAgent 是编排诊断、触发、分析和生成 ReviewPack 的真正 Agent。
```

---

## SafeActionReviewTool

意思：审查平台建议或 LLM 输出是否包含高风险动作的 deterministic tool。

本项目里：increase_budget / pause_campaign / bid_change 等高风险建议会被标记为 needs_human_review 或 block。

我需要能复述：

```text
SafeActionReviewTool 审查高风险动作，不用 LLM，不让高风险建议自动执行。
```

---

## content-side signal

意思：评论、文案、搜索词中反映的用户顾虑或表达问题。

本项目里：只能作为可能线索，不能被写成 confirmed root cause。

我需要能复述：

```text
content-side signal 是内容侧的可能线索，不是确认根因。
```

---
