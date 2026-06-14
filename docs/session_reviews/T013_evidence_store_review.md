# T013 教学复盘：实现 Evidence Store

## 一、本轮任务总览

任务 ID：T013

所属阶段：M0-D Evidence / Claim / Action。

对应规格：`SPEC.md` §19.1 Evidence Store、§19.2 Grounding 两层、§28 M0-Step5；`ROADMAP.md` T013。

一句话总结：实现一个普通类实例的内存 Evidence Store，让 runtime-visible tool evidence 可以按稳定 ID 保存、查找和列出。

## 二、为什么要做

T007-T012 已能生成不同形态的 evidence，但后续 claim builder 需要一个统一位置验证引用是否存在：

```text
T007-T012 tool outputs
  -> T013 Evidence Store
  -> 按 evidence_id 可追踪的 runtime evidence
  -> T014 Claim Builder
```

Evidence Store 只管理证据，不判断证据推理是否正确。

## 三、修改文件

- `src/adops_agent/evidence/evidence_store.py`：内存存储、结构校验、重复保护、深拷贝和隐藏字段拦截。
- `tests/test_evidence_store.py`：覆盖添加、批量添加、查找、顺序、重复、拷贝和泄漏边界。
- `GLOSSARY.md`：补充 Evidence Store、citation hygiene、runtime-visible evidence。
- `PROGRESS.md`：记录 T012 关闭、T013 完成和 T014 未开始。
- `docs/session_reviews/T013_evidence_store_review.md`：本教学复盘。

本轮修改 5 个 owner 批准文件，没有修改 SPEC、ROADMAP 或 DECISIONS。

## 四、接口

普通类实例：

```python
store = EvidenceStore()
```

公开操作：

```text
add(evidence)
add_many(evidence_records)
get(evidence_id)
list_all()
len(store)
```

没有全局单例，也没有数据库或文件持久化。

## 五、最小结构校验

每条 evidence 必须：

```text
是 dict
evidence_id 是非空字符串
source_tool 是非空字符串
```

除此以外不强制统一 schema，因此 metric、alert、data quality、segment、reliability evidence 可以保留各自字段。

Evidence Store 不自动生成、修改或重写 evidence_id。

## 六、重复 ID 保护

任何已经存在的 evidence_id 都拒绝再次添加，即使内容完全相同。

`add_many` 会先检查整批记录：

```text
结构是否合法
批次内部是否重复
是否与 store 现有 ID 重复
```

全部通过后才写入，因此失败不会留下“只添加了一半”的状态。

## 七、Defensive Copy

写入时使用深拷贝：

```text
修改调用方原始 dict -> store 不变
```

读取和列出时也使用深拷贝：

```text
修改 get/list_all 返回的 dict -> store 不变
```

这样调用方不能无意中污染已保存证据。

## 八、Runtime-visible 防泄漏

Evidence Store 递归检查 dict、list、tuple、set 中的字段名，拒绝：

```text
true_conversions
ground_truth
scenario_id
scenario_family
injection_window
injected_factors
primary_hidden_driver
secondary_hidden_driver
acceptable_outputs
data_tier
backbone_dataset
```

这些字段即使藏在多层列表和字典里也会被拦截。

## 九、Citation Hygiene 的边界

Evidence Store 能回答：

```text
ev_metric_cpa 是否存在？
它来自哪个 source_tool？
原始字段是什么？
```

它不能回答：

```text
这条 evidence 的计算或推理是否正确？
某个 claim 是否正确理解了 evidence？
最终 evidence_status 应该是什么？
```

所以 evidence_id 只保证引用卫生，不等于推理正确。

## 十、测试与结果

专项命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_evidence_store.py
```

结果：`24 passed in 0.05s`。

全量命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：`118 passed in 0.24s`。

测试覆盖：

- 添加和查找一条 evidence；
- 原子批量添加；
- 不存在 ID 的清晰 KeyError；
- 相同内容的重复 ID 也拒绝；
- 缺失或空 evidence_id/source_tool 拒绝；
- list_all 保持插入顺序；
- 写入前和读取后的外部修改都不污染 store；
- 11 个隐藏字段逐一递归拦截；
- 接受 metric、alert、data quality、segment、reliability 不同形态；
- store 不生成 claim、action 或 evidence_status。

## 十一、明确未做

- 没有判断 evidence 推理是否正确。
- 没有合并 evidence 或重写 ID。
- 没有自动生成 evidence_id。
- 没有实现 Claim Builder、Claim Templates、Action Selector 或 T014。
- 没有生成 final evidence_status、confidence、claim 或 action。
- 没有实现 Runbook、数据库、JSON 文件或 API。
- 没有使用 LLM、analyst、Rule Governance 或 UI。
- 没有进入 T014。

## 十二、owner 需要理解

Evidence Store 像一个只收合法证据的档案柜：

1. 每份证据必须有自己的编号和来源。
2. 同一编号不能放两次。
3. 放进去和拿出来都给副本，外面修改不会污染原件。
4. 隐藏答案不能混进档案柜。
5. 档案柜保证“引用存在”，不保证“结论正确”。

## 十三、更新与下一步

- PROGRESS.md：已更新。
- GLOSSARY.md：已补充 3 个术语。
- DECISIONS.md：无新决策。
- 教学复盘：已保存到本文件。
- 下一任务：T014 Claim Templates 与 Claim Builder。
- 当前状态：停止在 T014 之前，不进入 T014。
