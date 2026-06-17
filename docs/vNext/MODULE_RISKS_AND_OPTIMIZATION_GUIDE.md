# Module Risks and Optimization Guide

> 本文件不写代码细节，专门记录每个模块可能效果不好的原因，以及后续优化方向。

---

## 1. Report / Platform Adapter

### 可能问题

```text
字段名随平台、语言、导出设置变化；
同一指标存在多个列名；
缺字段导致无法判断；
平台已计算指标与原始字段不一致；
用户上传 Excel/CSV 格式混乱。
```

### 优化方案

```text
先支持显式 input type；
使用 mapping config；
输出 available_fields / missing_fields；
平台已有指标优先读取，不盲目重算；
提供 field mapping preview；
后期再做 LLM-assisted field mapping，但必须 human confirm。
```

---

## 2. SearchTermAdapter / KeywordIntentAnalyzer

### 可能问题

```text
公开 query dataset 没有 spend/click/conversion；
LLM 标签不稳定；
query 太短，语义不充分；
否词建议风险较高；
不同品类的 query intent 不同。
```

### 优化方案

```text
区分 public query mode 和 user search term report mode；
没有 performance metrics 时不输出 waste_spend；
建立固定 taxonomy；
用 evidence_query 保留原始 query；
否词只输出 candidate，必须 human review；
按 product category 调整 label set。
```

---

## 3. ReviewAdapter / CommentInsightAnalyzer

### 可能问题

```text
评论不是广告点击用户；
评论时间和广告时间不匹配；
评论噪声大、讽刺、短文本多；
LLM 可能过度总结；
review 数据多语言混杂。
```

### 优化方案

```text
只说 content-side signal，不说 metric root cause；
输出 representative_review_ids；
每个 insight 必须有 evidence_text；
按语言分组处理；
低样本标 low confidence；
聚合前先去重/过滤无信息评论。
```

---

## 4. CreativeTextAdapter / AdCopyMessageAnalyzer

### 可能问题

```text
广告文案缺上下文；
creative text 可能由 OCR 或抽取产生噪声；
LLM 可能生成主观审美判断；
不同渠道文案风格不同；
文案分析不能直接解释 CTR/CVR 变化。
```

### 优化方案

```text
第一版只用已有 creative text，不做 OCR；
输出 structured labels，不写泛泛建议；
区分 headline/body/cta；
与 diagnosis signal 结合时标注 possible message gap；
不声称优化后能提升指标。
```

---

## 5. InsightTriggerRouter

### 可能问题

```text
触发太宽导致无关 analyzer 被调用；
触发太窄导致有用洞察漏掉；
tracking risk 时误触发内容分析；
low sample 时生成强结论；
缺少对应数据时仍尝试分析。
```

### 优化方案

```text
触发条件显式表格化；
TriggerPlan 同时记录 allowed 和 blocked；
missing required packet 时不调用 analyzer；
tracking risk 和 low sample 设置强阻断；
用 trigger_cases.json 回归。
```

---

## 6. SafeActionReviewTool

### 可能问题

```text
平台建议通常偏 action-oriented；
LLM brief 可能夹带预算/暂停建议；
用户可能希望系统给明确动作。
```

### 优化方案

```text
高风险动作全部 block 或 needs_human_review；
输出为什么不能直接执行；
允许 low-risk investigation actions；
ReviewPack 中明确 human approval required。
```

---

## 7. CreativeBriefGenerator

### 可能问题

```text
brief 太泛；
把评论洞察当成确定根因；
生成不可执行或过度承诺的文案；
产生违规/夸大表述；
没有和 diagnosis signal 对齐。
```

### 优化方案

```text
输入必须包含 DiagnosisResult 和 InsightResults；
输出包含 do_not_claim；
所有建议是 message angles，不是 execution actions；
区分 confidence；
verifier 检查 confirmed/root cause/business lift language。
```

---

## 8. ReviewPack

### 可能问题

```text
内容太长，面试官看不懂；
结构不稳定；
缺少阻断原因；
混淆 diagnosis 和 insight；
看起来像生成式报告而不是 workflow 输出。
```

### 优化方案

```text
固定 section：summary / diagnosis / trigger / insight / brief / safe actions / caveats；
每个 insight card 限制长度；
明确 blocked triggers；
显示 input sources；
提供 markdown + HTML 两种输出。
```

---

## 9. External connector

### 可能问题

```text
外部 repo license 不清；
接口不稳定；
依赖账号/API；
输出无法被 verifier 控制；
把项目边界带偏。
```

### 优化方案

```text
默认 reference only；
可选 connector default-off；
输出必须转换为 SourcePacket / InsightResult；
加入 connector smoke tests，但 default skip；
任何直接引入必须 owner 批准。
```
