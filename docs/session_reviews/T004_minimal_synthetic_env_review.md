# T004 教学复盘：实现最小 Synthetic Env 数据生成

## 一、本轮任务总览

任务 ID：T004

所属阶段：M0-B 数据生成与 baseline。

对应规格：`SPEC.md` §12.1 Tier A 纯合成数据、§13.1 `daily_ad_metrics`、§13.5 Evaluation Leakage Firewall、§28 M0-Step1；`ROADMAP.md` T004。

一句话总结：生成一份稳定、干净、符合 runtime schema 的模拟广告日报，供后续工具测试使用。

## 二、为什么要做

T003 只定义了“表格应该有哪些列”，没有实际数据。T004 补上最小测试数据：

```text
T003 runtime schema
  -> T004 clean synthetic rows
  -> T005 scenario 与后续分析工具
```

没有这一步，后续模块只能手工拼测试数据，字段和数值容易不一致。

## 三、修改文件

- `src/adops_agent/data/metrics_table.py`：把一行数据复制成普通字典，并调用 T003 schema 做严格 runtime 校验。
- `src/adops_agent/data/synthetic_env.py`：按 campaign 数量和天数生成 clean daily metrics。
- `tests/test_synthetic_env.py`：验证字段、行数、数值关系、ground-truth 隔离和可复现性。
- `PROGRESS.md`：记录 T004 完成状态、测试结果与下一任务。
- `docs/session_reviews/T004_minimal_synthetic_env_review.md`：保存本教学复盘。

本轮共修改 5 个文件，没有超过范围上限。`GLOSSARY.md` 没有修改，因为 synthetic env、schema 和 runtime 等术语已有上下文说明；`DECISIONS.md` 没有修改，因为本轮没有新增架构决策。

## 四、输入、输出与核心流程

输入参数：

- `campaign_count`：生成多少个 campaign，至少为 1。
- `days`：每个 campaign 生成多少天，至少为 1。
- `start_date`：第一天日期。
- `seed`：随机种子；相同参数和 seed 会生成相同结果。

输出：`list[dict]`。每个字典是一条 campaign 在某一天的完整 runtime `daily_ad_metrics`，不含 `true_conversions`。

核心流程：

1. 检查 campaign 数量和天数不能小于 1。
2. 创建只属于本次调用的 `random.Random(seed)`。
3. 对每个 campaign 和每一天生成一行基础数据。
4. 保证 `reported_conversions <= clicks <= impressions`。
5. 在 synthetic env 内计算 `ctr/cpc/cvr/cpa/roas`，不抽象为 T007 metric calculator。
6. 每行调用 T003 `validate_fields(..., mode="runtime", strict=True)`。
7. 返回 campaign × days 条字典。

## 五、关键代码解释

### 1. 可复现随机数

```python
random_generator = random.Random(seed)
```

这里创建局部随机数生成器。固定 seed 后，随机数顺序固定，因此测试和演示可以重复得到同一份数据，也不会改动 Python 的全局随机状态。

### 2. campaign × days

```python
for campaign_index in range(campaign_count):
    for day_offset in range(days):
```

外层遍历 campaign，内层遍历日期，所以总行数必然是 `campaign_count * days`。`day_offset` 同时用于计算连续日期。

### 3. runtime schema 防线

```python
validate_fields(tuple(row), mode="runtime", strict=True)
```

`mode="runtime"` 会拒绝 `true_conversions`；`strict=True` 会拒绝 schema 之外的字段。这样生成器无法悄悄漏出评测答案或拼错列名。

## 六、数值设计

本轮只生成 clean 数据：

- impressions 在稳定的小范围内波动；
- clicks 约为 impressions 的 4%-6%；
- reported conversions 约为 clicks 的 8%-12%；
- cost、revenue 和 frequency 为非负合理值；
- 派生指标只为填满 schema，不承担可复用指标计算职责。

这些数值不是现实效果预测，也没有注入 CPA spike 或其他异常。

## 七、测试与结果

虚拟环境：`my-ad-optimizer\Scripts\python.exe`，Python 3.12.0。

专项测试：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_synthetic_env.py
```

结果：`6 passed in 0.04s`。

全量回归：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`20 passed in 0.06s`。

测试验证：

- 输出字段严格等于 runtime schema；
- 不包含 `true_conversions`；
- 至少支持 1 个 campaign 和多个日期；
- 行数等于 campaign × days；
- 核心数值非负；
- `reported_conversions <= clicks <= impressions`；
- 相同参数和 seed 结果一致；
- campaign_count 或 days 小于 1 时给出明确错误。

## 八、边界与明确未做

本轮没有：

- 生成 CPA spike 或注入任何异常；
- 生成 ground truth 或 `true_conversions`；
- 创建 T005 `scenario_generator.py`；
- 实现 baseline、metric_calculator、anomaly_detector 或 runbook；
- 引入 pandas；
- 修改 `SPEC.md`、`ROADMAP.md`；
- 进入 T005。

当前生成器只服务最小 clean case，不模拟季节性、归因延迟、复杂 latent variables 或真实平台分布。

## 九、owner 需要理解

可以把 synthetic env 理解为“测试用广告日报制造器”：输入 campaign 数量、天数和 seed，输出符合统一字段说明书的干净日报。

owner 应能复述：

1. T003 定义数据长什么样，T004 按这个格式制造数据。
2. 一行代表一个 campaign 在一天的表现。
3. 总行数等于 campaign 数量乘以天数。
4. `true_conversions` 是评测答案，本轮 runtime 输出绝不能包含它。
5. seed 让同一组测试数据可以再次生成。

小练习：手写 `campaign_count=2`、`days=3` 时应有多少行；答案是 6 行。

## 十、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：无新术语，不更新。
- `DECISIONS.md`：无新决策，不更新。
- 教学复盘：已保存到本文件。
- 下一任务：T005 实现 CPA Spike clean scenario。
- 当前状态：停止在 T005 之前，等待 owner 另行批准。
