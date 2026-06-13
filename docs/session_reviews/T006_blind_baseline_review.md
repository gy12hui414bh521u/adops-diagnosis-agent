# T006 教学复盘：实现 blind baseline windowing

## 一、本轮任务总览

任务 ID：T006

所属阶段：M0-B 数据生成与 baseline。

对应规格：`SPEC.md` §5.1 No leakage / Baseline must be blind、§13.5 Evaluation Leakage Firewall、§13.6 Blind Baseline；`ROADMAP.md` T006。

一句话总结：只根据 runtime 数据中的日期，机械地选出最近 current window 和它之前的 baseline window。

## 二、为什么要做

T005 的 ground truth 知道异常从哪天开始，但真实诊断系统不会知道答案。T006 必须像现实系统一样，仅看日期：

```text
无序 runtime rows
  -> 提取并排序唯一日期
  -> 最近 N 天 = current window
  -> 之前 trailing N 天 = baseline window
```

如果 baseline 偷看 injection window，评测就相当于考试时看了答案。

## 三、修改文件

- `src/adops_agent/data/baseline.py`：实现唯一日期驱动的 blind window selection。
- `tests/test_baseline.py`：验证排序、同日多行、日期不足、禁止读取隐藏信息等行为。
- `GLOSSARY.md`：补充 current window、baseline window，并强化 blind baseline 定义。
- `PROGRESS.md`：记录 T005 关闭、T006 完成和下一任务。
- `docs/session_reviews/T006_blind_baseline_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 `SPEC.md`、`ROADMAP.md` 或 `DECISIONS.md`。

## 四、输入与输出

输入：

- `runtime_rows`：只要求每行有 `date` 的 runtime rows。
- `current_days`：current window 需要多少个唯一日期。
- `baseline_days`：baseline window 需要多少个唯一日期。

输出：

```python
{
    "baseline_rows": [...],
    "current_rows": [...],
    "baseline_dates": [...],
    "current_dates": [...],
}
```

日期元数据完全从 runtime rows 推导，不来自 T005 ground truth。

## 五、核心代码流程

1. 检查 current_days 和 baseline_days 至少为 1。
2. 检查输入非空且每行包含 date。
3. 把 ISO 日期字符串或 `date` 对象标准化为 Python date。
4. 对所有唯一日期排序。
5. 从末尾取最近 current_days 个日期。
6. 从 current 之前取 trailing baseline_days 个日期。
7. 保留这两个日期集合下的所有 rows，并按日期返回。
8. 若唯一日期总数不足，抛出明确错误。

## 六、关键代码解释

### 1. 唯一日期而不是行数

```python
unique_dates = sorted({row_date for row_date, _ in dated_rows})
```

集合先去除重复日期，再排序。因此两个 campaign 在同一天产生两行时，仍只占一天，不会错误地把“两行”当成“两天”。

### 2. 从数据末尾选择 current

```python
current_dates = unique_dates[-current_days:]
```

排序后的末尾就是数据中最近的日期。函数不知道异常从哪天开始，也不需要 ground truth。

### 3. 选择 current 之前的 baseline

```python
baseline_dates = unique_dates[
    -(current_days + baseline_days) : -current_days
]
```

该切片紧贴 current window 之前选择历史日期。它是纯时间规则，不读取 injection boundary。

## 七、为什么不会泄漏答案

主函数遍历每行时只执行两类日期操作：

```python
"date" in row
row["date"]
```

测试使用特殊 `DateOnlyRow`：只要代码尝试检查或读取 `scenario_id`、`ground_truth`、`injection_window`、`primary_hidden_driver`，测试就会立即失败。

函数也不接收 ground truth 参数，因此调用者无需、更不应该把场景答案传进来。

## 八、测试与结果

专项测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_baseline.py
```

结果：`10 passed in 0.04s`。

全量测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`34 passed in 0.09s`。

测试覆盖：

- 输入日期无序仍正确切窗；
- current 是最近 N 个唯一日期；
- baseline 是 current 之前 trailing N 个唯一日期；
- 同一日期多行全部保留；
- 支持 ISO 字符串和 Python date；
- 唯一日期不足时给出需要数和实际数；
- 缺失或非法日期给出明确错误；
- 不读取隐藏场景字段；
- 不修改 rows，也不新增指标字段。

## 九、边界与明确未做

本轮没有：

- 使用 T005 ground truth 或 injection window；
- 计算 CPA、CTR、CVR、ROAS；
- 实现 T007 metric_calculator；
- 实现 anomaly detector、runbook、evidence、claim 或 action；
- 处理日期缺口补齐、季节性、节假日、归因延迟或统计显著性；
- 引入 pandas；
- 进入 T007。

日期缺口不会被自动补齐；本轮的规则是选择“数据中存在的最近 N 个唯一日期”。

## 十、owner 需要理解

current window 是数据里最近 N 天，不是最近 N 行。baseline window 是 current 之前的 N 个历史日期。

owner 应能复述：

1. baseline 只能按 runtime 日期选择，不能看异常注入日期。
2. 同一天有多个 campaign 时，所有行都属于同一个日期窗口。
3. T006 只切数据，不计算广告指标。
4. T005 是出题者保存答案，T006 是不知道答案的 runtime 时间规则。

小练习：日期为 1、2、3、4、5，current_days=2、baseline_days=2，则 current 是 4、5，baseline 是 2、3。

## 十一、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：已补充 current/baseline window。
- `DECISIONS.md`：无新决策，不更新。
- 教学复盘：已保存到本文件。
- 下一任务：T007 实现 metric_calculator。
- 当前状态：停止在 T007 之前，等待 owner 另行批准。
