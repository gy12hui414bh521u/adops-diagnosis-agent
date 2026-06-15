# T033 教学复盘：Semi-synthetic Injection

## 一、本轮任务总览

任务 ID：T033

所属阶段：M2 Semi-synthetic Data Foundation。

一句话总结：在 T032 的 runtime public-data rows 上注入可重复的受控异常，同时把 runtime 数据和评测答案严格分开。

## 二、为什么要做

公开数据有较真实的量级和分布，但通常没有“为什么异常”的标签。纯合成数据有答案，但分布比较人工。
T033 把两者组合：

```text
T032 runtime public-data rows
  -> T033 controlled injection
  -> runtime rows（给诊断系统）
  + hidden ground truth（只给 evaluator）
```

这样后续评测既能使用较真实的数据底座，也知道被注入的异常类型、窗口和目标对象。

## 三、对应规格与路线图

- SPEC §12：Tier B 半合成数据。
- SPEC §13.4：Ground Truth。
- SPEC §13.5：Evaluation Leakage Firewall。
- SPEC M2-Step25：受控异常注入。
- ROADMAP T033：CVR drop、tracking failure、traffic mix shift。

## 四、修改文件

新增：

- `src/adops_agent/data/injection.py`
- `configs/injection_configs.yaml`
- `tests/test_injection.py`
- `docs/session_reviews/T033_semi_synthetic_injection_review.md`

修改：

- `PROGRESS.md`
- `GLOSSARY.md`

未修改：

- `SPEC.md`、`ROADMAP.md`、`DECISIONS.md`
- workflow、tools、runbooks、Analyst
- EvidenceGate、Policy Engine、reports
- T034 classifier 或 ablation runner

本轮超过 5 个文件已由 owner 明确批准。

## 五、输入与输出

入口：

```python
inject_semi_synthetic(
    runtime_rows,
    scenario_id="cvr_drop_demo",
    config_path="configs/injection_configs.yaml",
    seed=0,
)
```

输入是 T003 strict runtime schema rows、scenario ID、YAML config path 和非负整数 seed。

输出：

```python
{
    "runtime_rows": [...],
    "hidden_ground_truth": {...},
}
```

`runtime_rows` 仍只有 T003 runtime fields。`hidden_ground_truth` 单独保存 scenario、注入窗口、
factor、受影响实体、注入前后汇总和 acceptable outputs。

## 六、配置校验

每个场景定义 injection type、日期窗口、selector、factor、hidden driver 和 acceptable outputs。

严格校验包括：

- config version 必须为 1；
- scenario_id 非空；
- injection type 必须受支持；
- start/end 必须是合法 ISO date，且 start 不晚于 end；
- campaign_ids 必须是唯一非空字符串；
- segment_filter 只能引用 runtime-visible dimension fields；
- CVR factor 必须在 `[0, 1)`；
- tracking partial factor 必须在 `[0.4, 0.7]`；
- traffic mix factor 必须大于 0 且不能等于 1；
- hard failure 不允许多余 factor；
- acceptable outputs 必须是字符串列表。

## 七、四类注入

### 1. CVR drop

缩放匹配 rows 的 `reported_conversions` 和 `revenue`，流量与 cost 保持不变，随后重算派生指标。

### 2. Tracking hard failure

匹配 rows 的 `reported_conversions` 和 `revenue` 置零，但 impressions、clicks、cost 仍保留。

### 3. Tracking partial failure

使用 0.4-0.7 factor 缩放匹配 rows 的 reported conversion 信号，不声明 tracking 已确认损坏。

### 4. Traffic mix shift

对指定 segment 的 impressions、clicks、cost、reported_conversions、revenue 同比缩放，从而改变
该 segment 在整体数据中的权重。它不添加异常标签，也不声明该 segment 是 root cause。

## 八、确定性与舍入

count fields 必须保持整数。缩放出现小数时，代码使用 `random.Random(seed)` 做 seeded rounding。
相同输入、config 和 seed 会得到完全相同结果。seed 只控制可重复舍入，不参与诊断判断。

## 九、runtime/eval 防火墙

输入和输出 runtime rows 都执行 strict T003 validation。

runtime 明确禁止：

```text
true_conversions
ground_truth / hidden_ground_truth
scenario_id / scenario_family
injection_window / injected_factors
primary_hidden_driver / secondary_hidden_driver
acceptable_outputs / affected_entities
data_tier / backbone_dataset
```

hidden ground truth 只存在于返回对象的另一个 key。现有 workflow、tools 和 runbooks 本轮没有修改，
因此不会开始读取 ground truth。

## 十、错误处理

清晰拒绝空 rows、非法 runtime schema、非法数值、非法 config/window/factor/seed、未知 scenario，
以及 window/selector 没有匹配任何 row 的情况。

没有匹配行时必须失败，否则 evaluator 可能以为异常已经注入，实际却仍在评测 clean data。

## 十一、测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_injection.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
focused: 20 passed in 0.39s
full suite: 543 passed in 2.20s
```

覆盖四类注入、deterministic output、strict runtime schema、leakage firewall、ground truth、
defensive copy、配置和输入错误，以及无下载、LLM、pandas 或新依赖。

## 十二、owner 应能复述

```text
T033 接收 T032 的普通 runtime rows，按照配置只修改指定窗口和对象。
它支持 CVR 下降、tracking hard/partial failure 和流量结构迁移。
返回结果分成 runtime rows 和 hidden ground truth。
诊断系统只能看 runtime rows，评测器才看 ground truth。
相同 config 和 seed 会生成相同结果。
```

## 十三、已知限制

- 当前只支持四种最小注入类型。
- selector 只支持精确匹配，不支持复杂表达式。
- traffic mix shift 是行权重缩放，不模拟完整竞价或用户级重采样。
- acceptable outputs 是最小字符串列表，尚未接入新的 evaluation harness。
- 本轮没有把 semi-synthetic data 接入 workflow，也没有开始 classifier/ablation。

## 十四、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：新增 semi-synthetic injection、injection config、traffic mix shift。
- `DECISIONS.md`：未修改，本轮没有新架构决策。
- 下一任务是 T034，但本轮必须停止，不自动进入。
