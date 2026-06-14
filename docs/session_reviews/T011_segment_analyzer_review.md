# T011 教学复盘：实现 basic segment_analyzer

## 一、本轮任务总览

任务 ID：T011

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §16.7 segment_analyzer、§28 M0-Step4；`ROADMAP.md` T011。

一句话总结：比较 baseline/current 的 device CVR，把 conversion shortfall 定位到贡献最明显且样本足够的 device。

## 二、为什么要做

T009 解释哪个指标驱动 CPA，T010 检查 reported conversions 是否可疑。数据质量没有阻断时，T011 进一步回答“异常数字主要集中在哪个 device”：

```text
baseline/current runtime rows
  -> T011 device grouping
  -> conversion shortfall contribution
  -> LOCALIZED 或 INCONCLUSIVE
  -> T012 reliability_scorer
```

它只做指标定位，不证明设备、落地页或受众是业务根因。

## 三、修改文件

- `src/adops_agent/tools/segment_analyzer.py`：device 聚合、CVR shortfall、贡献比例和弱定位保护。
- `tests/test_segment_analyzer.py`：覆盖 dominant、低样本、接近贡献、缺字段、零分母和泄漏边界。
- `GLOSSARY.md`：补充 segment contribution、localization、top_contributor。
- `PROGRESS.md`：记录 T010 关闭、T011 完成和 T012 未开始。
- `docs/session_reviews/T011_segment_analyzer_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入是 blind baseline 已切分出的两组 runtime rows：

```text
baseline_rows
current_rows
```

每行只读取：

```text
device
clicks
reported_conversions
```

输出字段：

```text
evidence_id
source_tool
dimension
localization_status
top_contributor
contribution
contribution_by_device
sample_size
reliability
reason
```

`dimension` 固定为 `device`，没有扩展 creative、audience、campaign 或 geo。

## 五、Contribution 算法

每个 device 先计算 baseline CVR：

```text
baseline_cvr = baseline_conversions / baseline_clicks
```

再估算如果 baseline 效率保持不变，当前应有多少转化：

```text
expected_current_conversions = current_clicks × baseline_cvr
```

只计算下降部分：

```text
shortfall = max(expected_current_conversions - current_conversions, 0)
contribution = device_shortfall / total_shortfall
```

因此 contribution 表示测得的转化缺口集中度，不是因果概率。

## 六、强定位门槛

top device 必须满足：

```text
baseline clicks >= 100
current clicks >= 100
baseline reported conversions >= 20
top contribution >= 60%
领先第二名至少 15 个百分点
```

满足时：

```text
localization_status = LOCALIZED
reliability = medium
```

否则：

```text
localization_status = INCONCLUSIVE
top_contributor = None
reliability = low
```

这里的 reliability 只是 T011 本地样本标签，不是 T012 完整 reliability_scorer。

## 七、核心代码流程

1. 检查 baseline/current 是否都有 rows。
2. 只按 device 聚合 clicks 和 reported conversions。
3. 需要 device 同时出现在两个窗口。
4. baseline/current clicks 为零时安全返回 INCONCLUSIVE。
5. 按 baseline CVR 计算每个 device 的 current conversion shortfall。
6. total shortfall 为零时返回 INCONCLUSIVE。
7. 计算 contribution 并按比例排序。
8. 检查 top device 样本、占比和领先幅度。
9. 满足门槛才输出 top_contributor。

## 八、关键边界解释

### 1. 低样本不强定位

即使 mobile 的 contribution 很高，只要 clicks 或 baseline conversions 不足，也返回 INCONCLUSIVE。

### 2. 多个 device 接近

top 与第二名差距少于 15 个百分点时，不强行挑一个 winner。

### 3. 增长不会抵消下降

每个 device 的 shortfall 使用 `max(..., 0)`。某 device 转化高于 baseline 预期时记为零缺口，不用它抵消另一个 device 的下降。

### 4. top_contributor 不是 root cause

`mobile` 贡献最大只能说明异常数字集中在 mobile。T011 没有检查 landing page、tracking、创意或受众原因。

## 九、数据隔离

测试会在代码尝试读取以下字段时直接失败：

```text
true_conversions
ground_truth
scenario_id
injection_window
primary_hidden_driver
creative_id
audience_segment
campaign_id
geo
```

这同时证明本轮只支持 device grouping。

## 十、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_segment_analyzer.py
```

结果：`9 passed in 0.03s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`84 passed in 0.16s`。

测试覆盖：

- dominant mobile shortfall 被定位；
- contribution 公式正确；
- 低样本不输出 top_contributor；
- 两个 device 贡献接近时返回 INCONCLUSIVE；
- 缺字段、零 clicks、空窗口安全处理；
- 输出包含 top_contributor、contribution、sample_size；
- 输出没有 root cause、confirmed cause、evidence_status、claim 或 action；
- evidence_id 确定；
- 不读取隐藏字段或其他 segment 维度。

## 十一、明确未做

- 没有支持 creative、audience、campaign 或 geo。
- 没有声明 causal/root cause。
- 没有实现 T012 reliability_scorer。
- 没有输出 final evidence_status、claim 或 action。
- 没有实现 Evidence Store 或 Runbook。
- 没有处理统计显著性或 Simpson's paradox。
- 没有使用 pandas、LLM、analyst、rules/configs 或 UI。
- 没有进入 T012。

## 十二、owner 需要理解

segment_analyzer 像把总缺口拆成几份，看哪一份最大。

owner 应能复述：

1. baseline CVR 用来估算当前应有转化。
2. expected 减 actual 得到 conversion shortfall。
3. device shortfall 除以 total shortfall 得到 contribution。
4. 低样本或多个 device 接近时不输出强定位。
5. top_contributor 不是 root cause。

## 十三、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 3 个术语。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T012 reliability_scorer。
- 当前状态：停止在 T012 之前，不进入 T012。
