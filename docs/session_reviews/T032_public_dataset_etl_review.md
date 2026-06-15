# T032 教学复盘：Minimal Public Dataset ETL

## 一、本轮任务总览

任务 ID：T032

所属阶段：M2 Semi-synthetic Data Foundation。

一句话总结：实现一个只读本地小 CSV 的最小 ETL，把匿名公开数据样本按
campaign × day 汇总成严格符合 T003 runtime schema 的 `daily_ad_metrics`。

## 二、为什么要做

纯合成数据可控，但量级和分布比较人工。M2 下一阶段需要让项目能使用真实公开数据
的分布作为底座。第一步不是下载大数据或注入异常，而是先建立一个可测试的格式统一
入口：

```text
local public CSV sample
  -> configured field mapping
  -> numeric/date validation
  -> campaign_id × date aggregation
  -> runtime daily_ad_metrics
  -> future T033 injection（本轮不做）
```

## 三、对应规格与路线图

- SPEC §12：Tier B 真实公开数据底座。
- SPEC §13.3：外部字段映射到统一 daily_ad_metrics。
- SPEC M2-Step24：public_dataset_etl。
- ROADMAP T032：本地抽样、campaign×day 聚合、不自动下载。

## 四、修改文件

新增：

- `src/adops_agent/data/public_dataset_etl.py`
- `configs/public_dataset_etl.yaml`
- `tests/test_public_dataset_etl.py`
- `docs/session_reviews/T032_public_dataset_etl_review.md`

修改：

- `PROGRESS.md`
- `GLOSSARY.md`

没有修改：

- workflow、Analyst、tools、runbooks；
- EvidenceGate、Policy Engine、rules configs；
- SPEC、ROADMAP、DECISIONS；
- synthetic env、scenario generator；
- T033 injection。

本轮超过 5 个文件已由 owner 明确批准。

## 五、配置文件

`configs/public_dataset_etl.yaml` 包含三部分：

```yaml
version: 1
dataset_name: local_public_sample
date_format: "%Y-%m-%d"
field_mapping: ...
runtime_defaults: ...
```

`field_mapping` 只负责列名对照：

```text
external event_date -> date
external campaign_proxy -> campaign_id
external spend -> cost
```

`runtime_defaults` 为公开样本没有提供的 runtime schema 维度填入中性代理值，例如
`unknown` 或 `public_sample_proxy`。这些值不是对真实业务实体的解释。

项目已存在 `PyYAML` 依赖和 `yaml.safe_load` 使用方式，本轮直接复用，没有新增
依赖或自造 YAML parser。

## 六、ETL 输入与输出

入口：

```python
load_public_dataset_sample(
    "local_sample.csv",
    config_path="configs/public_dataset_etl.yaml",
)
```

输入 CSV 至少能通过 mapping 提供：

```text
date
campaign_id
impressions
clicks
cost
reported_conversions
revenue
```

输出：

```text
list[dict]
每一行 = 一个匿名 campaign 在一天的 runtime daily_ad_metrics
```

## 七、核心代码流程

### 1. 加载并校验配置

检查：

- config version 必须为 1；
- dataset_name/date_format 非空；
- field_mapping 必须正好覆盖 7 个核心字段；
- source column names 必须非空且唯一；
- runtime_defaults 必须覆盖其余 runtime schema 字段；
- frequency 必须是有限非负数。

### 2. 打开本地 CSV

只使用 Python 标准库 `csv.DictReader`。路径不存在、文件不可读、完全空文件、
header-only 文件都会给出清晰错误。

代码中没有下载函数、URL client 或网络依赖。

### 3. 转换字段

- date 按配置的 `date_format` 解析并输出 ISO date；
- campaign_id 必须非空；
- impressions/clicks/reported_conversions 必须是非负整数；
- cost/revenue 必须是有限非负数；
- NaN、Infinity、负数和非法文本会被拒绝。

### 4. 聚合

分组 key：

```python
(campaign_id, date)
```

求和字段：

```text
impressions
clicks
cost
reported_conversions
revenue
```

结果按 date、campaign_id 确定性排序。

### 5. 计算 schema 派生字段

聚合后计算：

```text
CTR = clicks / impressions
CPC = cost / clicks
CVR = reported_conversions / clicks
CPA = cost / reported_conversions
ROAS = revenue / cost
```

分母为零时返回 `None`。这些计算只用于填满 ETL 输出 schema，没有创建新的可复用
metric calculator，也没有修改 T007。

### 6. runtime schema 校验

每行最终调用：

```python
build_runtime_metrics_row(row)
```

因此字段必须严格等于 T003 `RUNTIME_FIELDS`，不能多也不能少。

## 八、Runtime / Eval 隔离

输出显式禁止：

```text
true_conversions
ground_truth
scenario_id
scenario_family
injection_window
hidden drivers
acceptable_outputs
data_tier
backbone_dataset
```

本轮没有生成 eval metadata。公开样本只成为 runtime-visible clean backbone。

## 九、错误与边界

清晰拒绝：

- CSV 路径不存在；
- 空文件或只有 header；
- mapping 所需列缺失；
- date/campaign_id 为空或非法；
- 数值不是数字、为负数、NaN/Infinity；
- count 字段不是整数；
- clicks 大于 impressions；
- reported conversions 大于 clicks；
- malformed config。

## 十、测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_public_dataset_etl.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

专项测试使用 `tmp_path` 动态创建全部 CSV/YAML fixture，不提交数据集。

覆盖：

- 正常聚合；
- 同 campaign/date 多行求和；
- 多 campaign、多 date 和确定性排序；
- 自定义 field mapping；
- 默认 config 的真实加载路径；
- strict runtime schema；
- hidden/eval metadata 不泄漏；
- 零分母；
- 缺列和各种非法值；
- 空文件、不存在路径；
- 无下载、pandas、pyarrow、duckdb 或新依赖。

结果：

```text
focused: 16 passed
full suite: 523 passed in 2.05s
```

## 十一、owner 应能复述

```text
T032 不下载大数据，也不制造异常。
它只读取本地小 CSV，用配置把列名翻译成标准字段，
再把同一 campaign 同一天的记录加总成 daily_ad_metrics。
输出只包含 runtime 字段，匿名列只是代理，不是真实业务实体。
```

## 十二、已知限制

- 当前只支持 CSV，不支持 Parquet 或大规模流式处理。
- 当前聚合 grain 固定为 campaign × day。
- 未处理真实 attribution delay、timezone 或 currency conversion。
- 公开样本没有异常标签；可评测 ground truth 要等 T033 受控注入。
- runtime defaults 是中性代理值，不代表真实 device/geo/creative。

## 十三、更新与下一步

- `PROGRESS.md`：已更新。
- `GLOSSARY.md`：补充 public dataset ETL 等术语。
- `DECISIONS.md`：未修改，本轮没有新架构决策。
- 下一 ROADMAP task 是 T033，但本轮停止，不自动进入。
