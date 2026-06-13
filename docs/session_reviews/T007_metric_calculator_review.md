# T007 教学复盘：实现 metric_calculator

## 一、本轮任务总览

任务 ID：T007

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §16.3 Tool 设计表、§16.4 metric_calculator、§21.3 Tool Unit Test、§28 M0-Step2；`ROADMAP.md` T007。

一句话总结：把 baseline/current 两组日报分别汇总，机械计算五个广告指标，并输出可追踪的结构化 evidence。

## 二、为什么要做

T006 只负责切出两个时间窗口，不计算表现。T007 把窗口变成后续模块可消费的指标事实：

```text
baseline_rows + current_rows
  -> 分别汇总原始字段
  -> CTR/CPC/CVR/CPA/ROAS
  -> 五条 metric evidence
  -> T008 anomaly_detector
```

指标公式必须由确定性代码计算，不能交给 LLM，也不能在本轮顺便判断是否异常。

## 三、修改文件

- `src/adops_agent/tools/metric_calculator.py`：窗口汇总、五个公式、除零和 evidence 输出。
- `tests/test_metric_calculator.py`：验证公式、聚合、除零、结构、确定性与隐藏信息隔离。
- `GLOSSARY.md`：补充 CPC、evidence_id、sample_size，并澄清 T007 evidence 不含诊断状态。
- `PROGRESS.md`：记录 T006 关闭、T007 完成和下一任务。
- `docs/session_reviews/T007_metric_calculator_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 `SPEC.md`、`ROADMAP.md` 或 `DECISIONS.md`。

## 四、输入与输出

输入：

- `baseline_rows`：历史对照窗口的 runtime rows。
- `current_rows`：当前窗口的 runtime rows。

每行只读取：

```text
impressions
clicks
cost
reported_conversions
revenue
```

输出：固定顺序的五条 evidence，指标顺序为 CTR、CPC、CVR、CPA、ROAS。

每条 evidence 包含：

```text
evidence_id
source_tool
metric
current_value
baseline_value
sample_size
```

## 五、核心代码流程

1. 检查 baseline/current rows 均非空。
2. 分别汇总五个原始字段。
3. 用同一套公式计算 baseline 和 current。
4. 分母为 0 时返回 `None`。
5. 按固定指标顺序生成确定性 evidence_id。
6. 复制 baseline/current sample size 到每条 evidence。
7. 返回五条结构化 evidence。

## 六、五个公式

```text
CTR  = clicks / impressions
CPC  = cost / clicks
CVR  = reported_conversions / clicks
CPA  = cost / reported_conversions
ROAS = revenue / cost
```

计算的是“汇总后的分子 / 汇总后的分母”，不是先算每行比例再取平均。后者会让小样本行和大样本行权重错误。

## 七、关键代码解释

### 1. 窗口汇总

```python
totals[field] += float(value)
```

每行的曝光、点击、花费、回传转化和收入累加到窗口总量。baseline 和 current 独立执行，不会混在一起。

### 2. 除零

```python
if denominator == 0:
    return None
```

`None` 表示没有足够分母计算该指标。返回 0 会把“无法计算”误写成“指标确实为零”。

### 3. 确定性 evidence ID

```python
"evidence_id": f"ev_metric_{metric}"
```

同一个指标始终得到同一个 ID，例如 CPA 为 `ev_metric_cpa`。本轮不使用随机 UUID，便于测试和后续引用。

## 八、sample_size

每条 evidence 都带相同的窗口汇总摘要：

```python
{
    "baseline": {
        "impressions": ...,
        "clicks": ...,
        "reported_conversions": ...,
        "cost": ...,
    },
    "current": {
        "impressions": ...,
        "clicks": ...,
        "reported_conversions": ...,
        "cost": ...,
    },
}
```

它记录指标背后的数据量，但 T007 不据此判断可靠性。可靠性属于后续任务。

## 九、测试与结果

专项测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_metric_calculator.py
```

结果：`6 passed in 0.04s`。

全量测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`40 passed in 0.11s`。

测试覆盖：

- 五个公式分别正确；
- baseline/current 分开汇总；
- 分母为 0 时返回 None；
- 不抛 ZeroDivisionError；
- 五条 evidence 字段完整；
- evidence_id 固定且重复调用结果相同；
- sample_size 包含两侧四个核心汇总字段；
- 不包含 change_pct、severity、reliability、evidence_status；
- 不读取 hidden metadata；
- 空窗口给出明确错误。

## 十、边界与明确未做

本轮没有：

- 判断指标是否上升、下降或异常；
- 输出 change_pct、severity、reliability 或 evidence_status；
- 使用 abnormal、spike、drop、significant 等诊断结论；
- 实现 T008 anomaly_detector；
- 实现 metric driver、segment、runbook、claim 或 action；
- 读取 ground truth、scenario_id 或 injection window；
- 做 segment/groupby；
- 进入 T008。

## 十一、owner 需要理解

metric_calculator 是“计算器”，不是“诊断医生”。它只算数并留下证据，不判断好坏。

owner 应能自己写出：

```text
CTR = clicks / impressions
CVR = reported_conversions / clicks
CPA = cost / reported_conversions
```

还应能复述：分母为 0 时 `None` 表示不可计算；evidence_id 用于引用；sample_size 说明这条指标用了多少数据。

小练习：cost=100、reported_conversions=5，则 CPA=20。

## 十二、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：已补充 CPC、evidence_id、sample_size。
- `DECISIONS.md`：无新决策，不更新。
- 教学复盘：已保存到本文件。
- 下一任务：T008 实现 anomaly_detector。
- 当前状态：停止在 T008 之前，等待 owner 另行批准。
