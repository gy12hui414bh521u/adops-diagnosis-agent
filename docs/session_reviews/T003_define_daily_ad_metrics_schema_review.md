# T003 教学复盘：定义 daily_ad_metrics schema

## 一、本轮任务总览

任务 ID：T003

任务标题：define daily_ad_metrics schema

所属阶段：M0-A 项目骨架与基础设施。

对应规格：`SPEC.md` §13.1 统一 daily_ad_metrics 字段、§13.5 Evaluation Leakage Firewall；`ROADMAP.md` T003。

一句话总结：为后续所有数据生成和分析工具定义同一份字段说明书，同时把 runtime 数据与评测答案隔离开。

## 二、为什么要做

如果没有 schema，后续 synthetic_env、metric_calculator 和其他工具会各自猜字段名，数据无法稳定衔接。T003 先定义契约，不生成数据：

```text
daily_ad_metrics 字段契约
  -> T004 synthetic_env 按契约生成数据
  -> 后续 tools 按契约读取字段
```

## 三、修改文件

- `src/adops_agent/data/metrics_schema.py`：定义 canonical、runtime、eval 字段和最小校验函数。
- `src/adops_agent/data/__init__.py`：公开 schema 常量和校验入口。
- `tests/test_metrics_schema.py`：验证字段完整性、错误信息和 ground-truth 隔离。
- `GLOSSARY.md`：新增 schema / 数据结构契约术语。
- `PROGRESS.md`：记录 T003 完成状态和下一任务。
- `docs/session_reviews/T003_define_daily_ad_metrics_schema_review.md`：本教学复盘。

本轮修改 6 个文件，owner 已明确批准；其中 PROGRESS 和 session review 属于任务完成流程，不是业务范围膨胀。

## 四、实现说明

### 1. 三组核心字段

```python
CANONICAL_FIELDS
RUNTIME_FIELDS
EVAL_FIELDS
```

`CANONICAL_FIELDS` 按 SPEC §13.1 的顺序记录完整字段。`RUNTIME_FIELDS` 从 canonical 中排除 eval-only 字段。`EVAL_FIELDS` 保留完整 schema。

### 2. Ground-truth 隔离

```python
EVAL_ONLY_FIELDS = ("true_conversions",)
```

`true_conversions` 是 synthetic/eval 侧的考试答案。runtime 默认只能看到 `reported_conversions`，不能通过 schema 偷看真实转化数。

### 3. 最小校验

`validate_fields()` 只检查：

1. required fields 是否完整；
2. runtime 是否包含 eval-only 字段；
3. `strict=True` 时是否存在 unknown fields。

默认 `strict=False` 允许额外平台扩展字段，因此 extra fields 不会被永久一刀切拒绝。T003 不做 DataFrame dtype 推断，也不检查数值范围。

## 五、输入与输出

输入：字段名组成的 list、tuple 或 set，以及 `mode="runtime"` / `mode="eval"`。

输出：合法时返回 `None`；不合法时抛出带明确字段名的 `ValueError`。

示例：

```python
validate_fields(RUNTIME_FIELDS, mode="runtime", strict=True)
```

## 六、测试与验证

命令：

```bash
python -m pytest tests/test_metrics_schema.py
python -m pytest
```

结果：

```text
6 passed, 1 warning in 0.06s
14 passed, 1 warning in 0.07s
```

六个 schema 测试覆盖：

- runtime required fields 完整；
- 缺少 `campaign_id` 时错误信息清楚；
- `true_conversions` 被标记为 eval-only；
- runtime 字段不包含 `true_conversions`；
- runtime 主动拒绝 eval-only 字段；
- eval schema 能包含 `true_conversions`；
- extra fields 默认允许，strict 模式才拒绝。

warning 来自当前沙箱无法写入 `.pytest_cache`，不影响测试结果或业务代码。

## 七、边界与风险

本轮没有：

- 生成 synthetic 数据；
- 实现 baseline、metric_calculator 或 anomaly_detector；
- 引入 pandas 强依赖；
- 推断 DataFrame dtype 或校验数值范围；
- 创建 analyst/、rules/、configs/、LLM、UI、真实数据/API 内容；
- 修改 SPEC.md 或 ROADMAP.md；
- 进入 T004。

风险：当前将 SPEC §13.1 列出的全部 runtime-visible 字段视为 required。未来若平台适配需要可选维度，应在独立任务中显式定义 optional fields，不能在 T003 顺便扩展。

## 八、owner 需要能复述

```text
daily_ad_metrics schema 是所有后续模块共同使用的字段说明书。
runtime 看 reported_conversions，但不能看 true_conversions。
true_conversions 只用于 synthetic/eval，是评测答案。
extra fields 默认可以扩展，只有 strict=True 才要求完全符合 canonical schema。
```

## 九、更新记录

- PROGRESS.md：已更新。
- GLOSSARY.md：已新增 schema / 数据结构契约。
- DECISIONS.md：未更新，本轮没有新的架构取舍。
- Session review：已保存到本文件。

## 十、下一步

下一任务是 T004：实现最小 Synthetic Env 数据生成。本轮停止，不进入 T004。
