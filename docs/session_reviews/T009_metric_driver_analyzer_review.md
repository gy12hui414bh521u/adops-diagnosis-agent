# T009 教学复盘：实现 metric_driver_analyzer

## 一、本轮任务总览

任务 ID：T009

所属阶段：M0-C Tools 层。

对应规格：`SPEC.md` §16.6 metric_driver_analyzer、§28 M0-Step4；`ROADMAP.md` T009。

一句话总结：读取 T007 的 CPA/CPC/CVR evidence，在 T008 的 CPA_SPIKE 上下文中解释 CPA 的指标层驱动。

## 二、为什么要做

T008 只说明 CPA 是否明显上升，T009 继续用恒等式拆解数字变化：

```text
T007 CPA/CPC/CVR evidence + T008 CPA_SPIKE
  -> T009 metric_driver_analyzer
  -> CVR_DROP / CPC_INCREASE / MIXED_DRIVER / INCONCLUSIVE
  -> T010 data_quality_checker
```

核心关系是 `CPA = CPC / CVR`。这只能解释指标如何共同变化，不能证明业务根因。

## 三、修改文件

- `src/adops_agent/tools/metric_driver_analyzer.py`：查找指标 evidence、计算变化率并分类 metric driver。
- `tests/test_metric_driver_analyzer.py`：覆盖主要 driver、混合、无结论和不可计算情况。
- `GLOSSARY.md`：补充 metric_driver 与真实因果的区别。
- `PROGRESS.md`：记录 T008 关闭、T009 完成和 T010 未开始。
- `docs/session_reviews/T009_metric_driver_analyzer_review.md`：本教学复盘。

本轮修改 5 个获准文件，没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入一：T007 的 CPA、CPC、CVR metric evidence，每条包含：

```text
evidence_id
metric
current_value
baseline_value
```

输入二：可选的 T008 alert context。提供时，只有 `alert_type="CPA_SPIKE"` 才进行 driver 分类。

输出字段：

```text
evidence_id
source_tool
metric_driver
driver_reason
cpa_change_pct
cpc_change_pct
cvr_change_pct
supporting_evidence_ids
```

输出没有 confirmed_cause、severity、reliability、evidence_status、claim 或 action。

## 五、MVP 判断规则

变化率公式：

```text
change_pct = (current_value - baseline_value) / baseline_value
```

固定规则：

```text
CPC 稳定：绝对变化不超过 10%
CPC 明显上升：至少 20%
CVR 明显下降：至少 20%
```

分类：

```text
CPA↑ + CVR明显↓ + CPC稳定 -> CVR_DROP
CPA↑ + CPC明显↑，且CVR未明显↓ -> CPC_INCREASE
CPA↑ + CPC明显↑ + CVR明显↓ -> MIXED_DRIVER
其他或不可计算 -> INCONCLUSIVE
```

这些是可测试的 MVP 阈值，不是统计显著性或业务因果规则。

## 六、核心代码流程

1. 从 evidence 列表查找 CPA、CPC、CVR。
2. 对三个指标分别安全计算 change_pct。
3. 缺失、None、非数值或 baseline=0 时保留 `None`。
4. 如果提供 alert context，检查它是不是 CPA_SPIKE。
5. 根据 CPC/CVR 固定阈值选择 metric_driver。
6. 生成确定性 evidence_id。
7. 原样引用 T007 evidence_id，形成 supporting_evidence_ids。

## 七、关键边界解释

### 1. 不可计算时不猜

```python
if baseline_value == 0:
    return None
```

变化率没有有效分母时，最终返回 `INCONCLUSIVE`，不会抛除零异常。

### 2. 两个方向同时明显变化

```python
if cpc_increased and cvr_dropped:
    metric_driver = "MIXED_DRIVER"
```

这避免在多个指标同时贡献时强行二选一。

### 3. 可追踪不等于 Evidence Store

```python
"supporting_evidence_ids": ["ev_metric_cpa", "ev_metric_cpc", "ev_metric_cvr"]
```

这里只引用已有 ID，不保存、查询或管理 evidence，因此没有提前实现 T013 Evidence Store。

## 八、metric_driver 不是什么

`CVR_DROP` 只表示 CPA 上升可由 CVR 的数学变化解释。它不等于：

```text
landing page issue
audience issue
creative fatigue
tracking issue
confirmed root cause
```

真实业务原因需要后续数据质量、segment 和可靠性证据，本轮不做。

## 九、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_metric_driver_analyzer.py
```

结果：`11 passed in 0.05s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`63 passed in 0.13s`。

测试覆盖：

- CPA 上升、CVR 下降、CPC 稳定返回 CVR_DROP；
- CPA 和 CPC 上升返回 CPC_INCREASE；
- CPC 上升且 CVR 下降返回 MIXED_DRIVER；
- 无明显 driver 返回 INCONCLUSIVE；
- 缺失、None 和 baseline=0 安全返回 INCONCLUSIVE；
- 非 CPA_SPIKE context 不分类；
- 输出字段受限且 evidence_id 确定；
- supporting evidence IDs 可追踪；
- 不读取 hidden metadata。

## 十、明确未做

- 没有输出 confirmed_cause 或业务 root cause。
- 没有实现 data_quality_checker、segment_analyzer 或 reliability_scorer。
- 没有生成 evidence_status、claim 或 action。
- 没有实现或调用 Runbook、Evidence Store。
- 没有创建 LLM、analyst、rules/configs 或 UI。
- 没有读取 ground truth 或 injection metadata。
- 没有进入 T010。

## 十一、owner 需要理解

metric_driver 像拆算式：CPA 变贵时，检查是每次点击更贵，还是点击后更少转化。

owner 应能复述：

1. `CPA = CPC / CVR`。
2. CPC 上升可以推高 CPA。
3. CVR 下降也可以推高 CPA。
4. 两者都明显变化时返回 MIXED_DRIVER。
5. 指标层解释不等于真实业务因果。

## 十二、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 metric_driver。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T010 data_quality_checker。
- 当前状态：完成后停止在 T010 之前，不进入 T010。
