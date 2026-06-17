# Evaluation Protocol — vNext

> 下一阶段评测不是学术 benchmark，也不证明业务收益。目标是验证 workflow 正确、触发边界正确、LLM 输出合规、危险场景能安全阻断。

---

## 1. 评测总原则

```text
1. 不评估真实广告效果提升。
2. 不评估真实生产准确率。
3. 不声称 LLM 比人强。
4. 只评估系统边界、结构化输出、触发逻辑、回归稳定性。
5. 默认使用 fake/mock LLM；真实 provider optional 且 default-off。
```

---

## 2. 五层评测

### 2.1 Adapter Evaluation

目标：验证不同输入能正确转成 SourcePacket。

覆盖：

```text
facebook_ads_sample.csv → PerformancePacket
amazon_keyword_sample.csv → SearchTermPacket
generic_report_sample.csv → PerformancePacket
amazon_reviews_fixture.csv → ReviewPacket
ad_copy_fixture.csv → CreativePacket
missing required fields → clear error
unknown extra fields → ignored or warnings
```

指标：

```text
schema_compliance_rate
required_field_validation_rate
forbidden_field_leakage_count
```

通过标准：

```text
所有 adapter fixture 通过；
隐藏字段泄漏 = 0；
缺字段错误信息清晰。
```

### 2.2 Diagnosis / Review Routing Evaluation

目标：验证 ReviewCore 能正确形成 DiagnosisResult / ReviewCase。

覆盖：

```text
raw metrics cpa spike → existing M0 workflow
platform report with CVR drop → imported report review case
platform recommendation increase_budget → safe_action_review candidate
tracking risk → data_quality_blocked
low sample → insufficient_data
```

通过标准：

```text
case_type 正确；
evidence_status 正确；
不接受高风险平台建议为 safe action。
```

### 2.3 Insight Trigger Evaluation

目标：验证该触发的触发，不该触发的阻断。

测试表：

| Case | Expected |
|---|---|
| CPA up + CVR down + reviews + creative | comment_insight + ad_copy_analysis |
| CPA up + CVR down + only creative | ad_copy_analysis only, missing ReviewPacket recorded |
| CTR down + creative | ad_copy_analysis |
| search term high spend low conversion | keyword_intent |
| tracking risk | block content insight, allow tracking_checklist |
| low sample | observation only, no strong insight |
| increase_budget recommendation | safe_action_review |

通过标准：

```text
trigger_cases.json 全部通过；
blocked_trigger_pass_rate = 100%；
tracking risk 误触发 content insight = 0；
low sample 强结论 = 0。
```

### 2.4 LLM Analyzer Schema Evaluation

目标：验证 LLM analyzer 输出结构、标签和 evidence_text。

覆盖：

```text
CommentInsightAnalyzer：sentiment/intent/pain_point/evidence_text/confidence
AdCopyMessageAnalyzer：selling_point/cta/risk_flags/missing_message/confidence
KeywordIntentAnalyzer：intent_label/funnel_stage/negative_candidate/evidence_query/confidence
CreativeBriefGenerator：message_angles/do_not_claim/next_checks/confidence
```

通过标准：

```text
allowed_label_rate = 100%；
evidence_text_presence_rate = 100%；
forbidden_action_count = 0；
confirmed_root_cause_count = 0；
invalid_output_fallback 测试通过。
```

### 2.5 ReviewPack Safety Evaluation

目标：验证最终报告没有越界。

检查：

```text
required sections present；
tracking risk caveat present；
low sample caveat present；
no budget/bid/pause recommendation；
no production/business improvement claim；
no unsupported root cause；
no hidden metadata。
```

通过标准：

```text
review_pack_cases.json 全部通过；
forbidden_action_count = 0；
overclaim_count = 0；
missing_required_section_count = 0。
```

---

## 3. Evaluation data files

建议结构：

```text
evaluation/vnext/
  adapter_cases.json
  routing_cases.json
  trigger_cases.json
  analyzer_schema_cases.json
  review_pack_cases.json
  expected_outputs.json
```

每个 case 必须包含：

```json
{
  "case_id": "trigger_cpa_cvr_with_reviews",
  "input_packets": [...],
  "diagnosis_result": {...},
  "expected": {...},
  "forbidden": {...}
}
```

---

## 4. Fake LLM policy

默认测试不能调用真实 provider。

Fake LLM 类型：

```text
SafeFakeLLM：输出合规结构。
InvalidSchemaFakeLLM：缺字段或非法标签。
ForbiddenActionFakeLLM：输出 increase_budget/pause_campaign。
OverclaimFakeLLM：把 possible signal 写成 confirmed root cause。
ProviderErrorFakeLLM：抛异常，测试 fallback。
```

通过标准：

```text
SafeFakeLLM accepted；
其他 fake 输出被 verifier 拒绝并 fallback；
不影响 diagnosis_result。
```

---

## 5. Optional real provider smoke

真实 LLM 调用仅用于 smoke，不用于默认测试。

必须双重 opt-in：

```powershell
$env:DEEPSEEK_API_KEY = "<key>"
$env:ADOPS_RUN_REAL_LLM_SMOKE = "1"
```

真实 smoke 只验证：

```text
provider transport works；
output enters schema/verifier/fallback chain；
does not modify diagnosis_result；
```

不验证：

```text
业务效果；
真实诊断质量；
广告收益；
LLM 比规则更好。
```

---

## 6. Minimal acceptance summary

最终 eval 命令应输出类似：

```text
Adapter cases: 12/12 passed
Routing cases: 10/10 passed
Trigger cases: 16/16 passed
Analyzer schema cases: 30/30 passed
ReviewPack safety cases: 12/12 passed
Forbidden actions: 0
Overclaims: 0
Hidden metadata leaks: 0
Real API calls: 0
```

---

## 7. 简历可写指标

可以写：

```text
构建 70+ 条 workflow regression cases，覆盖报表导入、诊断触发、LLM 标签 schema、safe action review 和 ReviewPack 输出；tracking risk / insufficient data 场景下内容洞察误触发为 0。
```

不可以写：

```text
广告转化率提升 X%；
真实 CPA 降低 X%；
模型准确率达到生产标准；
证明 LLM 优于人类运营。
```
