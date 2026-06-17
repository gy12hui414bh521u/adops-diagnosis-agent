# Dataset Source Cards

> 本文件列出下一阶段允许使用的数据来源。要求：数据来源必须是真实现有 dataset 或用户自己的导出报表；不能把自己编的大样本伪装成真实数据。

---

## 0. 使用原则

```text
1. 大数据集只作为下载来源，不提交原始大文件到仓库。
2. 仓库内只提交小型 fixture（建议 < 100KB，最好 < 10KB）。
3. fixture 必须记录来源、抽样方式、字段说明、license/usage note。
4. 公开 query 数据没有广告 spend/click/conversion 时，不得用于广告 ROI 诊断。
5. review / ad copy 数据只能作为内容洞察来源，不能直接证明投放指标异常的根因。
```

---

## 1. Review / Comment datasets

### 1.1 Amazon Reviews 2023

- URL: https://amazon-reviews-2023.github.io/
- Hugging Face: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023
- 用途：用户评论、评分、产品反馈、痛点、购买顾虑分析。
- 适合模块：ReviewAdapter、CommentInsightAnalyzer。
- 字段预期：review text、rating、helpfulness、item metadata、user/item links。
- 优点：真实、大规模、产品类别丰富。
- 风险：数据量极大，不应下载全量到仓库。
- 使用方式：只抽样一个小类别或几十/几百条评论作为 local fixture。
- 不可声称：这些评论来自你的广告 campaign。
- 第一阶段推荐：推荐 — 真实评论数据，适合 CommentInsightAnalyzer demo。
- License / terms: needs owner/license check before use — Hugging Face page 列出 license 信息，但需 owner 确认使用范围。

### 1.2 Amazon Multilingual Reviews Corpus / MARC

- Paper: https://arxiv.org/abs/2010.02573
- Hugging Face: https://huggingface.co/datasets/amazon_reviews_multi
- 用途：多语言评论情绪和意图分析。
- 适合模块：CommentInsightAnalyzer multilingual tests。
- 优点：包含英文、日文、德文、法文、西班牙文、中文等多语言。
- 风险：不是广告数据；用于评论理解，不用于投放指标诊断。
- 第一阶段推荐：不推荐 — 多语言不是第一阶段重点，先用英文评论。
- License / terms: needs owner/license check before use — Hugging Face 页面有 license 信息，需 owner 确认。

### 1.3 Google Play Store Reviews

- Kaggle: https://www.kaggle.com/datasets/prakharrathi25/google-play-store-reviews
- 用途：App 用户评论、评分、体验痛点分析。
- 适合模块：ReviewAdapter、CommentInsightAnalyzer。
- 优点：字段简单，适合第一版 demo。
- 风险：与广告投放场景间接相关，需要定位成"用户反馈洞察"。
- 第一阶段推荐：有条件推荐 — 字段简单适合 demo，但与广告场景间接相关。
- License / terms: needs owner/license check before use — Kaggle dataset 页面有 license 信息，需 owner 确认。

### 1.4 Amazon Fine Food Reviews

- Kaggle: https://www.kaggle.com/datasets/snap/amazon-fine-food-reviews
- 用途：轻量产品评论 demo、sentiment/pain point fixture。
- 优点：成熟公开数据集，容易处理。
- 风险：食品评论不等于广告评论。
- 第一阶段推荐：推荐 — 成熟数据集，轻量，适合第一版 CommentInsightAnalyzer fixture。
- License / terms: needs owner/license check before use — Kaggle 页面有 license 信息，需 owner 确认。

---

## 2. Ad copy / creative text datasets

### 2.1 AdImageNet

- Hugging Face: https://huggingface.co/datasets/PeterBrendan/AdImageNet
- 用途：广告素材文本、ad size、creative text 分析。
- 适合模块：CreativeTextAdapter、AdCopyMessageAnalyzer。
- 说明：包含 online programmatic ad creatives、ad sizes 和 extracted creative text。
- 优点：直接是广告 creative 相关数据。
- 风险：主要英文，creative text 的质量依赖提取质量；不做图片 OCR。
- 第一阶段推荐：有条件推荐 — 直接是广告 creative 数据，但 creative text 提取质量需验证。
- License / terms: needs owner/license check before use — Hugging Face 页面有 license 信息，需 owner 确认。

### 2.2 Ads Creative Ad Copy Programmatic

- Hugging Face: https://huggingface.co/datasets/PeterBrendan/Ads_Creative_Ad_Copy_Programmatic
- 用途：广告文案分析、卖点识别、文案风格分类、CreativeBrief。
- 适合模块：CreativeTextAdapter、AdCopyMessageAnalyzer、CreativeBriefGenerator。
- 优点：直接是 ad copy 数据，适合作为第一阶段文案分析数据源。
- 风险：不能声称代表 Google/Meta 平台真实投放效果。
- 第一阶段推荐：推荐 — 直接是 ad copy 数据，适合第一版 AdCopyMessageAnalyzer 和 CreativeBriefGenerator。
- License / terms: needs owner/license check before use — Hugging Face 页面有 license 信息，需 owner 确认。

### 2.3 Ads Creative Text Programmatic

- Hugging Face: https://huggingface.co/datasets/PeterBrendan/Ads_Creative_Text_Programmatic
- 用途：更小的 creative text demo。
- 适合模块：CreativeTextAdapter smoke tests。
- 优点：轻量。
- 第一阶段推荐：推荐 — 轻量，适合 CreativeTextAdapter smoke test fixture。
- License / terms: needs owner/license check before use — Hugging Face 页面有 license 信息，需 owner 确认。

---

## 3. Search term / query datasets

### 3.1 Amazon Shopping Queries Dataset / ESCI

- GitHub: https://github.com/amazon-science/esci-data
- Amazon Science: https://www.amazon.science/code-and-datasets/shopping-queries-dataset-a-large-scale-esci-benchmark-for-improving-product-search
- 用途：query-product relevance、搜索意图、商品搜索语义理解。
- 适合模块：SearchTermAdapter、KeywordIntentAnalyzer。
- 关键限制：它不是广告 search term performance report；不包含广告 spend/click/conversion。
- 允许结论：query intent、relevance-style analysis。
- 禁止结论：该 query 浪费广告预算、该 query CPA 高。
- 第一阶段推荐：推荐 — 适合第一版 KeywordIntentAnalyzer 的 query intent labeling fixture。
- License / terms: needs owner/license check before use — Amazon Science / GitHub 页面有 license 信息，需 owner 确认。

### 3.2 AmazonQAC

- Hugging Face: https://huggingface.co/datasets/amazon/AmazonQAC
- Paper: https://arxiv.org/abs/2411.04129
- 用途：query autocomplete、搜索意图、query prefix → final query 分析。
- 适合模块：KeywordIntentAnalyzer advanced phase。
- 限制：不含广告表现字段。
- 第一阶段推荐：不推荐 — advanced phase 数据源，第一阶段先用 ESCI。
- License / terms: needs owner/license check before use — Hugging Face 页面有 license 信息，需 owner 确认。

### 3.3 SQID — Shopping Queries Image Dataset

- Paper: https://arxiv.org/abs/2405.15190
- GitHub: https://github.com/Crossing-Minds/shopping-queries-image-dataset
- 用途：多模态 query/product search 研究。
- 第一阶段不建议使用图片，只可参考 query/product metadata。
- 第一阶段推荐：不推荐 — 多模态不是第一阶段范围。
- License / terms: needs owner/license check before use — GitHub 页面有 license 信息，需 owner 确认。

### 3.4 用户自有 Search Term Report

- 来源：用户从 Amazon Ads / Google Ads / 平台后台导出的 search term report。
- 用途：真正的 high spend low conversion / negative keyword candidate 分析。
- 必须字段：query、spend/cost、clicks、conversions 或 orders、campaign/ad group。
- 隐私要求：不提交真实客户数据到仓库；demo 只用匿名小样本。

---

## 4. Platform report datasets / user exports

公开平台报表样本通常不稳定。第一版以用户导入为主。

### 4.1 Facebook / Meta Ads export

- 来源：用户从 Ads Manager 导出 CSV。
- 参考项目：facebook-ads-analyzer（仅参考 CSV 导入和报告形态）。
- 字段可能包括：Campaign name、Amount spent、Impressions、Link clicks、Results、Cost per result、CTR、CPC、ROAS 等。
- 使用方式：PlatformReportAdapter 映射到 PerformancePacket。
- 风险：字段名随导出语言、目标类型、平台版本变化。
- 第一阶段推荐：推荐 — vNext 主入口之一，用户导入已有平台报表。
- License / terms: 不涉及公开 license — 用户自有数据导出，不提交真实数据到仓库，demo 只用匿名小样本。

### 4.2 Amazon Ads keyword report

- 来源：用户导出 Sponsored Products / Sponsored Brands search term report。
- 字段可能包括：Customer Search Term、Spend、Clicks、Orders、Sales、ACOS、ROAS、Campaign、Ad Group。
- 使用方式：SearchTermAdapter 或 PlatformReportAdapter。
- 第一阶段推荐：推荐 — 适合 SearchTermAdapter 的 high spend low conversion 分析。
- License / terms: 不涉及公开 license — 用户自有数据导出，不提交真实数据到仓库，demo 只用匿名小样本。

### 4.3 Generic platform report

- 来源：用户自有 BI / Excel / CSV。
- 字段要求：至少包含 date/campaign/cost/clicks/conversions 或已计算指标。
- 使用方式：generic mapping config。
- 第一阶段推荐：推荐 — 通用 mapping config 适配各种平台报表。
- License / terms: 不涉及公开 license — 用户自有数据导出，不提交真实数据到仓库，demo 只用匿名小样本。

---

## 5. 推荐第一阶段最小数据组合

```text
1. 20-50 条 Amazon Reviews 2023 或 Amazon Fine Food Reviews fixture
2. 20-50 条 Ads Creative Ad Copy Programmatic fixture
3. 20-50 条 Amazon ESCI query fixture
4. 3-5 个平台报表小 CSV fixture，手工匿名化
```

这些 fixture 只用于 workflow / schema / trigger regression，不用于声称模型准确率或业务效果。

---

## 6. Dataset card 模板

每个新增 fixture 必须有 dataset card：

```text
Dataset name:
Original URL:
Access date:
License / terms checked:
Rows sampled:
Fields kept:
Fields removed:
PII risk:
Used for:
Not used for:
File size:
```

---

## 7. License 检查清单汇总

> 本节汇总所有 dataset 的 license 状态。只有当 owner 确认官方 source 页面上的 license/terms 明确允许本项目使用方式时，才能标记为 "confirmed"。否则一律标记为 "needs owner/license check before use"。

| Dataset | Source link | License / terms status | 第一阶段推荐 |
|---|---|---|---|
| Amazon Reviews 2023 | https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023 | needs owner/license check before use | 推荐 |
| MARC | https://huggingface.co/datasets/amazon_reviews_multi | needs owner/license check before use | 不推荐 |
| Google Play Store Reviews | https://www.kaggle.com/datasets/prakharrathi25/google-play-store-reviews | needs owner/license check before use | 有条件推荐 |
| Amazon Fine Food Reviews | https://www.kaggle.com/datasets/snap/amazon-fine-food-reviews | needs owner/license check before use | 推荐 |
| AdImageNet | https://huggingface.co/datasets/PeterBrendan/AdImageNet | needs owner/license check before use | 有条件推荐 |
| Ads Creative Ad Copy Programmatic | https://huggingface.co/datasets/PeterBrendan/Ads_Creative_Ad_Copy_Programmatic | needs owner/license check before use | 推荐 |
| Ads Creative Text Programmatic | https://huggingface.co/datasets/PeterBrendan/Ads_Creative_Text_Programmatic | needs owner/license check before use | 推荐 |
| ESCI | https://github.com/amazon-science/esci-data | needs owner/license check before use | 推荐 |
| AmazonQAC | https://huggingface.co/datasets/amazon/AmazonQAC | needs owner/license check before use | 不推荐 |
| SQID | https://github.com/Crossing-Minds/shopping-queries-image-dataset | needs owner/license check before use | 不推荐 |
| Facebook / Meta Ads export | 用户自有导出 | 不涉及公开 license（用户自有数据） | 推荐 |
| Amazon Ads keyword report | 用户自有导出 | 不涉及公开 license（用户自有数据） | 推荐 |
| Generic platform report | 用户自有导出 | 不涉及公开 license（用户自有数据） | 推荐 |

License 确认规则：

```text
1. 只有当 card 包含官方 source URL 且 license/terms 在该 source 页面明确可见时，才能标记 "confirmed"。
2. 否则一律标记 "needs owner/license check before use"。
3. 本表不构成法律批准。owner 必须在首次使用该 dataset 创建 fixture 前确认 license。
4. 用户自有数据导出不涉及公开 license，但仍不得提交真实客户数据到仓库。
```

---

## 8. Fixture 创建流程

从公开数据集创建 fixture 的标准流程：

```text
1. 确认 dataset source link 和 license/terms status（见 section 7）。
2. 从公开 source 下载或抽样数据到本地（不提交 raw 大文件到仓库）。
3. 抽样 20-200 行，确保覆盖目标场景。
4. 匿名化：移除真实 user ID、真实 campaign ID、真实 PII。
5. 填写 dataset card（见 section 6 模板）。
6. 将 fixture CSV 和 dataset card 放到对应目录：
   - data/fixtures/    — dataset-derived/shared fixture 和小样本
   - examples/fixtures/ — runnable demo/example CSVs（adapter 任务使用）
   - tests/fixtures/    — test-only fixtures
7. 确认 fixture 文件大小 < 100KB（最好 < 10KB）。
8. 确认 fixture 不含 hidden/eval metadata（true_conversions, scenario_id 等）。
9. 确认 fixture 不含真实 API key 或敏感信息。
```

Fixture 放置规则详见 `data/fixtures/README.md`。
