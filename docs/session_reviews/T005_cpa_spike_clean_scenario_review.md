# T005 教学复盘：实现 CPA Spike clean scenario

## 一、本轮任务总览

任务 ID：T005

所属阶段：M0-B 数据生成与 baseline。

对应规格：`SPEC.md` §12.1 Tier A 纯合成数据、§13.4 Ground truth、§13.5 Evaluation Leakage Firewall、§28 M0-Step1；`ROADMAP.md` T005。

一句话总结：在 T004 干净日报上构造一个明确的 CPA 上升场景，同时把场景答案与 runtime 数据彻底分开。

## 二、为什么要做

T004 只有正常数据，无法测试后续系统能否发现 CPA 异常。T005 提供第一道可控测试题：

```text
T004 clean runtime rows
  -> T005 降低 current reported conversions
  -> current CPA 明显高于 baseline CPA
  -> 后续 T006/T007/T008 使用 runtime rows
```

hidden ground truth 相当于标准答案，只供未来 evaluation 使用，不能交给诊断 runtime。

## 三、修改文件

- `src/adops_agent/data/scenario_generator.py`：生成 runtime rows 与独立 ground truth。
- `tests/test_scenario_generator.py`：验证 CPA spike、可复现性、schema 和信息隔离。
- `PROGRESS.md`：记录 T004 正式关闭、T005 完成和下一任务。
- `docs/session_reviews/T005_cpa_spike_clean_scenario_review.md`：本教学复盘。

获准但未修改：

- `src/adops_agent/data/synthetic_env.py`：T004 接口已满足需要，无需扩大改动。
- `GLOSSARY.md`：baseline、ground truth、leakage 等概念已有说明，无新术语。

本轮实际修改 4 个文件，没有新增设计决策，因此不修改 `DECISIONS.md`。

## 四、输入与输出

输入参数：

- `baseline_days`：正常对照窗口天数。
- `current_days`：异常当前窗口天数。
- `start_date`：baseline 第一天。
- `seed`：控制 T004 clean 数据的可复现随机序列。
- `conversion_factor`：current conversions 缩放比例，默认 0.5。

输出是一个包含两部分的字典：

```python
{
    "runtime_rows": [...],
    "ground_truth": {...},
}
```

`runtime_rows` 只有 T003 runtime schema 字段。`ground_truth` 单独记录 scenario family/type、baseline/current/injection 窗口和 hidden driver。

## 五、核心代码流程

1. 检查 baseline/current 天数和 conversion factor。
2. 调用 T004 生成 `baseline_days + current_days` 条连续 clean rows。
3. baseline rows 保持不变。
4. current rows 的 `reported_conversions` 按 factor 降低。
5. 同步更新 current rows 的 revenue、CVR、CPA 和 ROAS。
6. 再次使用 T003 strict runtime schema 校验每个修改后的 row。
7. 单独建立 ground truth，不把任何答案字段写入 runtime row。

## 六、关键代码解释

### 1. 复用 clean 数据

```python
runtime_rows = generate_clean_daily_metrics(
    campaign_count=1,
    days=total_days,
    start_date=start_date,
    seed=seed,
)
```

T005 不重新发明数据生成器，而是使用已测试的 T004 输出。一个 campaign 足够完成本轮最小场景。

### 2. 只改变 current window

```python
for row in runtime_rows[baseline_days:]:
```

前 `baseline_days` 行保持正常；从该位置开始的行属于 current window。这个切片只用于场景构造，不是 T006 blind baseline 算法。

### 3. ground truth 分离

```python
return {
    "runtime_rows": runtime_rows,
    "ground_truth": ground_truth,
}
```

两个对象在返回结构的不同键下。runtime row 内没有 `scenario_id`、`injection_window`、`primary_hidden_driver` 或 `true_conversions`。

## 七、CPA 为什么会上升

CPA 公式：

```text
CPA = cost / reported_conversions
```

本轮保持 cost 的正常波动，但把 current conversions 大约减半。分母变小后 CPA 会明显上升。测试中的 seed=42 示例：

```text
baseline CPA ≈ 9.96
current CPA  ≈ 23.40
current / baseline ≈ 2.35
```

这只是可控测试场景，不代表真实业务因果已被确认。

## 八、测试与结果

专项测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_scenario_generator.py
```

结果：`4 passed in 0.04s`。

全量测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`24 passed in 0.08s`。

测试覆盖：

- baseline/current 窗口都有正确天数；
- current aggregate CPA 至少为 baseline 的 1.5 倍；
- 固定参数和 seed 时整个返回结果一致；
- 每个 runtime row 严格符合 T003 runtime schema；
- runtime 不含 true conversions 或场景答案字段；
- ground truth 独立存在；
- ground truth 记录 family/type 和三个窗口边界。

测试中的 `_aggregate_cpa()` 和 `_rows_in_window()` 只是测试 helper，没有导出为 metric calculator 或 baseline 模块。

## 九、边界与明确未做

本轮没有：

- 实现 T006 blind baseline；
- 让 runtime 读取 injection window；
- 生成 tracking failure、noisy case、confuser 或其他 scenario；
- 实现 anomaly detector、runbook、evidence、claim 或 action；
- 引入 pandas；
- 修改 `SPEC.md` 或 `ROADMAP.md`；
- 进入 T006。

当前 ground truth 记录的是场景构造答案。诊断系统未来只能看 runtime rows，不能利用这些答案找窗口或下结论。

## 十、owner 需要理解

baseline 是异常前的正常对照段；current 是要检查的最近一段；ground truth 是出题者保存的标准答案。

owner 应能复述：

1. current CPA 上升是因为测试场景降低了 current reported conversions。
2. baseline/current 边界可以存在于 ground truth，但未来 runtime 不能靠 injection window 计算 baseline。
3. runtime rows 是被诊断的数据，ground truth 是未来评测系统使用的答案。
4. T005 负责出题，T006 才负责在不知道答案的情况下选择历史对照窗口。

小练习：如果 cost 是 100，conversions 从 10 降到 5，CPA 会从 10 上升到 20。

## 十一、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：无新术语，不更新。
- `DECISIONS.md`：无新决策，不更新。
- 教学复盘：已保存到本文件。
- 下一任务：T006 实现 blind baseline 计算。
- 当前状态：停止在 T006 之前，等待 owner 另行批准。
