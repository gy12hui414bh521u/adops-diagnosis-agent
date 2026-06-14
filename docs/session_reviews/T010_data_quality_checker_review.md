# T010 教学复盘：实现 data_quality_checker

## 一、本轮任务总览

任务 ID：T010

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §16.8 data_quality_checker、§17.5 CPA Spike Runbook 数据质量步骤、§28 M0-Step4；`ROADMAP.md` T010。

一句话总结：只使用 runtime-visible metric evidence，检查 reported conversions 是否存在需要优先排查的数据质量风险。

## 二、为什么要做

T009 能看到 CPA 是否由 CVR 下降解释，但 reported CVR 本身可能来自异常回传。T010 接在指标 driver 后面：

```text
T007 metric evidence
  -> T009 metric driver
  -> T010 data_quality_checker
  -> normal / suspicious / insufficient_signal
  -> T011 segment_analyzer
```

数据质量优先于优化建议：如果转化回传可疑，就不应直接把数字变化解释成真实投放问题。

## 三、修改文件

- `src/adops_agent/tools/data_quality_checker.py`：样本读取、hard failure、partial degradation 和安全降级。
- `tests/test_data_quality_checker.py`：覆盖正常、硬失败、无活跃流量、部分退化、低样本和泄漏边界。
- `GLOSSARY.md`：补充 data_quality_status、tracking_suspected、hard failure、partial degradation。
- `PROGRESS.md`：记录 T009 关闭、T010 完成和 T011 未开始。
- `docs/session_reviews/T010_data_quality_checker_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入是 T007 metric evidence 列表。检查器只读取：

```text
metric
evidence_id
current_value / baseline_value（CVR）
sample_size.baseline/current:
  impressions
  clicks
  reported_conversions
  cost
```

输出字段：

```text
evidence_id
source_tool
data_quality_status
reason
candidate_status
supporting_evidence_ids
sample_size
```

`candidate_status="data_quality_blocked"` 只是下游 policy 的候选输入，不是最终 `evidence_status`。

## 五、MVP 检查规则

### Hard failure

```text
current reported_conversions = 0
并且 current impressions/clicks/cost 至少一项 > 0
-> suspicious + candidate data_quality_blocked
```

如果 conversions、traffic 和 spend 都为零，则返回 `insufficient_signal`，不判断 tracking failure。

### Partial degradation

baseline 必须同时满足：

```text
reported_conversions >= 20
clicks >= 100
```

然后只有 reported CVR 相对 baseline 下降至少 50%，且 current traffic/spend 活跃，才返回 suspicious。

这些固定阈值是保守的 M0 检测规则，不是统计显著性、可靠性评分或最终 policy。

## 六、核心代码流程

1. 查找 T007 的 sample_size。
2. 校验 baseline/current 的 impressions、clicks、reported_conversions、cost。
3. current conversions 为零时，先判断 traffic/spend 是否仍活跃。
4. hard failure 命中时输出 suspicious 候选。
5. 非 hard failure 时检查 baseline conversions/clicks 是否足够。
6. 找到 CVR evidence 并安全计算变化率。
7. CVR 下降至少 50% 时输出 partial suspicious。
8. 无风险模式时输出 normal；输入不足时输出 insufficient_signal。

## 七、关键边界解释

### 1. 零转化不自动等于 tracking 故障

```python
current_active = impressions > 0 or clicks > 0 or cost > 0
```

没有流量和花费时，零转化可能只是没有业务活动，不能标记 hard failure。

### 2. Partial 判断需要充分 baseline

```python
baseline_conversions >= 20 and baseline_clicks >= 100
```

低样本下的大百分比变化容易误导，因此返回 insufficient_signal。

### 3. Candidate 不是最终状态

```python
"candidate_status": "data_quality_blocked"
```

T010 只提出候选，不创建最终 evidence_status，也不选择动作。最终 policy 属于后续层。

## 八、明确的数据隔离

检查器不读取：

```text
true_conversions
ground_truth
scenario_id
injection_window
primary_hidden_driver
```

因此它无法偷看 synthetic scenario 的正确答案。

## 九、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_data_quality_checker.py
```

结果：`12 passed in 0.04s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`75 passed in 0.15s`。

测试覆盖：

- 正常数据返回 normal；
- 有活跃流量但 current conversions=0 返回 suspicious；
- 无流量、无花费且 conversions=0 返回 insufficient_signal；
- 充分 baseline 下 CVR 大幅下降返回 partial suspicious；
- baseline conversions 或 clicks 不足时返回 insufficient_signal；
- 缺失、None、baseline CVR=0 时安全处理；
- 输出没有 final evidence_status、confirmed cause、claim 或 action；
- supporting evidence IDs 可追踪但没有 Evidence Store；
- 不读取 eval-only metadata。

## 十、明确未做

- 没有使用 true conversions 或 synthetic ground truth。
- 没有确认 tracking/root cause。
- 没有实现 segment_analyzer 或 reliability_scorer。
- 没有生成 evidence_status、claim 或 action。
- 没有实现 Evidence Store 或 Runbook。
- 没有做 attribution delay、API、pixel/CAPI 排查。
- 没有创建 LLM、analyst、rules/configs 或 UI。
- 没有进入 T011。

## 十一、owner 需要理解

data_quality_checker 像仪表盘故障检查：在根据数字做优化前，先判断仪表读数是否可疑。

owner 应能复述：

1. 零转化只有在流量或花费仍活跃时才是 hard failure 信号。
2. 无流量时的零转化只能算信号不足。
3. partial degradation 必须有充分 baseline。
4. suspicious 不等于 confirmed tracking failure。
5. candidate data_quality_blocked 不是最终 evidence_status。

## 十二、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 4 个术语。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T011 segment_analyzer 基础版。
- 当前状态：停止在 T011 之前，不进入 T011。
