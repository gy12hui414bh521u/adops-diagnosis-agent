# T012 教学复盘：实现 reliability_scorer

## 一、本轮任务总览

任务 ID：T012

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §13.8 Sample size 与 reliability rules、§16.9 reliability_scorer、§28 M0-Step4；`ROADMAP.md` T012。

一句话总结：用 YAML 中的确定性规则，综合样本量、数据质量和工具冲突，为证据链输出 high/medium/low reliability。

## 二、为什么要做

前面的工具分别回答指标、异常、driver、data quality 和 segment，但下游还需要知道这些证据整体有多可靠：

```text
metric evidence
data quality evidence
segment evidence
  -> T012 reliability_scorer
  -> high / medium / low + reason_codes
  -> T013 Evidence Store
```

T012 只评分，不生成最终 evidence_status，不选择 action。

## 三、修改文件

- `src/adops_agent/tools/reliability_scorer.py`：加载规则、检查样本、合并 data quality 和 conflict 信号。
- `configs/evidence_rules.yaml`：T012 专用的简单 reliability 阈值与 reason code。
- `tests/test_reliability_scorer.py`：覆盖三档评分、冲突、畸形输入和隔离边界。
- `GLOSSARY.md`：补充 global reliability、reason code、tool conflict。
- `PROGRESS.md`：记录 T011 关闭、T012 完成和 T013 未开始。
- `docs/session_reviews/T012_reliability_scorer_review.md`：本教学复盘。

本轮修改 6 个 owner 明确批准的文件。没有创建 `configs/rules/`，也没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入：

```text
metric_evidence
data_quality_evidence
可选 segment_evidence
```

输出：

```text
evidence_id
source_tool
reliability
reason_codes
supporting_evidence_ids
```

输出不包含 evidence_status、confidence、claim 或 action。

## 五、规则配置

`configs/evidence_rules.yaml` 只包含：

```text
metric-specific sample thresholds
data quality -> reliability 映射
稳定 reason code 字符串
```

主要样本门槛：

```text
CTR: baseline/current impressions >= 1000
CVR: baseline/current clicks >= 300 且 conversions >= 20
CPA: baseline/current conversions >= 20
ROAS: baseline/current cost >= 100 且 conversions >= 20
```

这不是 Rule Governance。没有 rule registry、loader、linter、diff 或 PolicyEngine。

## 六、核心评分流程

1. 加载 `evidence_rules.yaml`。
2. 按固定优先顺序选择可评分 metric：CPA、CVR、CTR、ROAS。
3. 对 baseline/current 同时检查 metric-specific sample threshold。
4. 样本不足时 reliability 降为 low。
5. data quality normal 保持当前档位。
6. data quality insufficient_signal 最多为 medium。
7. data quality suspicious 降为 low。
8. segment 已 LOCALIZED 但 data quality suspicious 时追加 tool conflict reason code。
9. 缺失配置或 malformed evidence 安全返回 low。

## 七、确定性 reason codes

可能输出：

```text
sample_sufficient
sample_insufficient
data_quality_normal
data_quality_insufficient
data_quality_suspicious
tool_conflict_segment_vs_data_quality
malformed_evidence
```

reason code 的顺序固定：先样本，再数据质量，最后工具冲突。

## 八、T011 local reliability 与 T012 global reliability

T011 的 `reliability` 只表示 device localization 的局部强度。

T012 明确不读取该字段。即使 T011 是 medium，只要全局样本足够且 data quality 正常，T012 仍可输出 high；反之 data quality suspicious 会把全局 reliability 降为 low。

## 九、边界情况

- metric evidence 缺失：low + malformed_evidence。
- sample_size 缺失或格式错误：low + malformed_evidence。
- data_quality_status 缺失或未知：low + malformed_evidence。
- YAML 无法加载或结构错误：low，不静默给 high。
- hidden metadata：完全不读取。

## 十、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_reliability_scorer.py
```

结果：`10 passed in 0.09s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`94 passed in 0.24s`。

测试覆盖：

- 样本充分且 data quality normal 返回 high；
- 低样本返回 low；
- insufficient data-quality signal 返回 medium；
- suspicious data quality 返回 low；
- segment localization 与 suspicious data quality 冲突时追加 reason code；
- T011 local reliability 不被读取或继承；
- malformed/missing evidence 安全返回 low；
- 输出字段完整且确定；
- 不输出 evidence_status、confidence、claim、action；
- 不创建或依赖 `configs/rules/`；
- 不读取 hidden/eval metadata。

## 十一、明确未做

- 没有输出 final evidence_status 或 confidence。
- 没有生成 claim 或 action。
- 没有实现 Evidence Store、Runbook 或 T013。
- 没有实现 Rule Governance、Registry、Loader、Linter、Diff、PolicyEngine。
- 没有创建 `configs/rules/`。
- 没有统计显著性、校准或 LLM。
- 没有读取 synthetic ground truth。

## 十二、owner 需要理解

reliability_scorer 像证据质检员：它不决定案件结论，只说明当前证据是否够稳。

owner 应能复述：

1. 样本不足会降低 reliability。
2. data quality suspicious 必须降为 low。
3. segment 强定位与 data quality 可疑同时出现就是 tool conflict。
4. reason_codes 说明为什么升降级。
5. reliability 不是 evidence_status，也不是 confidence。

## 十三、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 3 个术语。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T013 Evidence Store。
- 当前状态：停止在 T013 之前，不进入 T013。
