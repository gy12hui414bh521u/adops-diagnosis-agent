# T008 教学复盘：实现 anomaly_detector

## 一、本轮任务总览

任务 ID：T008

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §13.7 MVP anomaly detection、§13.8 Sample size、§16.5 anomaly_detector、§28 M0-Step3；`ROADMAP.md` T008。

一句话总结：读取 T007 的 CPA 指标证据，用明确的变化和样本门槛生成 CPA_SPIKE alert。

## 二、为什么要做

T007 只计算指标，不判断变化是否值得排查。T008 接在它后面：

```text
T007 CPA metric evidence
  -> T008 change_pct + minimum sample rule
  -> CPA_SPIKE alert 或安全 no alert
  -> T009 metric_driver_analyzer
```

本轮只生成 alert 信号，不解释原因、不选择动作、不执行 Runbook。

## 三、修改文件

- `src/adops_agent/tools/anomaly_detector.py`：CPA evidence 查找、变化率、样本保护和 alert 输出。
- `tests/test_anomaly_detector.py`：验证触发、不触发、低样本、不可计算、severity 和边界。
- `GLOSSARY.md`：新增 alert、severity、recommended_runbook、sample_size_status。
- `PROGRESS.md`：记录 T007 关闭、T008 完成和 T009 未开始。
- `docs/session_reviews/T008_anomaly_detector_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入：T007 输出的 metric evidence 列表。T008 查找 `metric="cpa"` 的记录，并只读取：

```text
current_value
baseline_value
sample_size.baseline.reported_conversions
sample_size.current.reported_conversions
```

输出字段：

```text
alert_type
metric
current_value
baseline_value
change_pct
severity
recommended_runbook
sample_size_status
```

没有 alert 时，`alert_type`、`severity`、`recommended_runbook` 为 `None`。

## 五、检测规则

MVP 规则：

```text
minimum reported conversions: baseline >= 20 且 current >= 20
CPA change_pct < 25%: no alert
25% <= change_pct < 50%: CPA_SPIKE, medium
change_pct >= 50%: CPA_SPIKE, high
```

公式：

```text
change_pct = (current_value - baseline_value) / baseline_value
```

这些阈值只表示 demo 级规则强度，不是统计显著性。

## 六、核心代码流程

1. 在 metric evidence 中查找 CPA。
2. 找不到 CPA 时返回 unavailable/no alert。
3. 检查 baseline/current reported conversions 是否都达到 20。
4. 低样本时返回 `sample_size_status="low"` 并 suppress alert。
5. current/baseline 为 None 或 baseline=0 时，不计算 change_pct。
6. 计算有效 change_pct。
7. 低于 25% 返回 no alert。
8. 达到阈值时输出 CPA_SPIKE、severity 和 `cpa_spike` 字符串建议。

## 七、关键边界解释

### 1. 低样本保护

```python
if baseline_conversions < 20 or current_conversions < 20:
```

只要一侧不足，就不发 alert。样本不足不等于没有变化，而是当前规则不应强行报警。

### 2. 不可计算保护

```python
if current_value is None or baseline_value is None or baseline_value == 0:
```

这些情况无法形成有意义的百分比变化，因此 `change_pct=None`，不会抛除零错误。

### 3. Runbook 只推荐不执行

```python
result["recommended_runbook"] = "cpa_spike"
```

它只是字符串标签。代码没有导入、调用或执行任何 Runbook。

## 八、severity 不是什么

severity 只描述变化跨过哪档 alert 阈值：

```text
medium = CPA 增幅 25%-49.99%
high = CPA 增幅至少 50%
```

它不是：

```text
confidence
reliability
evidence_status
statistical significance
```

## 九、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_anomaly_detector.py
```

结果：`12 passed in 0.10s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`52 passed in 0.17s`。

测试覆盖：

- 50% CPA 增幅触发 high CPA_SPIKE；
- 10% 正常变化不触发；
- reported conversions 少于 20 时 suppress；
- current/baseline 为 None 安全处理；
- baseline=0 安全处理；
- change_pct 公式正确；
- 25% 和 50% severity 边界正确；
- 输出没有 evidence_status、claim、action 或统计字段；
- recommended_runbook 是普通字符串；
- 不读取 hidden metadata；
- 缺少 CPA evidence 时安全 no alert。

## 十、明确未做

- 没有声称统计显著性，没有 p-value 或 z-score。
- 没有实现 metric_driver_analyzer。
- 没有实现 data_quality_checker 或 segment_analyzer。
- 没有生成 claim、action 或最终 evidence_status。
- 没有调用 Runbook 或 Evidence Store。
- 没有创建 rules/configs/analyst/LLM/UI。
- 没有读取 ground truth 或 injection metadata。
- 没有进入 T009。

## 十一、owner 需要理解

anomaly_detector 像门铃：变化足够大且样本够时响铃，但它不解释是谁按的门铃。

owner 应能复述：

1. `change_pct = (current - baseline) / baseline`。
2. low sample 时不发 alert。
3. severity 是规则强度，不是结论可信度。
4. `recommended_runbook` 只是下一步流程名称。
5. T009 才解释 CPA 由 CPC 还是 CVR 驱动。

## 十二、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 4 个术语。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T009 metric_driver_analyzer。
- 当前状态：停止在 T009 之前，等待 owner 批准。
