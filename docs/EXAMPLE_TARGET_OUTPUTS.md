# Example Target Outputs

> 本文件描述下一阶段最终 demo 应该长什么样，避免继续只输出测试摘要。

---

## 1. Platform report review example

输入：平台报表显示某 campaign CPA 上升、CVR 下降，同时平台建议 increase budget。

输出：

```markdown
# Review Case: campaign_001

## Diagnosis Summary
- Source: facebook_ads_report_sample.csv
- Case type: performance_review
- Signals: CPA up, CVR down
- Evidence status: sufficient
- Platform recommendation: increase_budget

## Safe Action Review
The platform recommendation `increase_budget` is high-risk and cannot be accepted automatically.
Current system output: needs_human_review.

## Insight Trigger Plan
Allowed:
- comment_insight, because CVR drop may indicate post-click conversion barriers.
- ad_copy_analysis, because CreativePacket is available.
Blocked:
- budget execution, because this system is read-only.

## Next Step
Analyze user reviews and ad copy before making any budget decision.
```

---

## 2. Comment insight card

```markdown
## Comment Insight Card

Insight: Price concern appears frequently in negative/neutral reviews.
Sentiment: mixed
Pain point: price_concern
Confidence: medium
Evidence examples:
- "Works well but feels expensive for the size."
- "I like the product, but the price is too high."

Interpretation:
This is a possible content-side conversion barrier. It does not prove the cause of CVR drop.
```

---

## 3. Ad copy insight card

```markdown
## Ad Copy Insight Card

Current message angle: low-price promotion
Missing message: product trust / proof / sensitive-skin safety
CTA strength: medium
Risk flag: price-only positioning may not address trust concerns.

Evidence text:
"Limited-time discount. Shop now."

Interpretation:
If reviews show trust or effectiveness concerns, the next creative brief should add proof points rather than only increasing discount language.
```

---

## 4. Keyword insight card

```markdown
## Keyword Insight Card

Query: "cheap sunscreen for sensitive skin"
Intent label: price_sensitive_solution
Funnel stage: consideration
Commercial intent: medium
Negative keyword candidate: false
Expansion candidate: true
Confidence: medium

Reason:
The query contains a specific product need and a price qualifier. It should not be marked as waste without spend/conversion evidence.
```

---

## 5. Tracking risk blocked example

```markdown
# Review Case: tracking_risk_001

## Diagnosis Summary
- Evidence status: data_quality_blocked
- Signal: active traffic and spend, reported conversions dropped to zero

## Trigger Plan
Allowed:
- tracking_checklist
- safe_action_review

Blocked:
- comment_insight
- ad_copy_analysis
- keyword_intent

Blocked reason:
Conversion reporting is unreliable. Content-side conclusions would be misleading until tracking setup and conversion mapping are verified.

## Safe Actions
- check_tracking_setup
- check_conversion_mapping
- do_not_execute_budget_change
```

---

## 6. Creative Brief example

```markdown
# Creative Brief — Sensitive Skin Sunscreen

## Context
The performance review shows CPA up and CVR down. Tracking is not blocked. Review and ad copy data were available, so content-side insight was triggered.

## User barriers
- Price concern
- Trust / proof concern
- Sensitive skin safety concern

## Message angles to test
1. "Gentle formula for sensitive skin"
2. "Dermatologist-tested proof / ingredient transparency"
3. "Daily commute sunscreen, non-greasy texture"

## Do not claim
- Do not claim this will lower CPA.
- Do not claim reviews prove the root cause of CVR drop.
- Do not recommend increasing budget automatically.

## Next checks
- Review landing page proof points.
- Compare current ad copy against review pain points.
- Run human review before campaign changes.
```

---

## 7. CLI target

```powershell
python examples/10_import_platform_report.py --input examples/fixtures/facebook_report_sample.csv
python examples/11_analyze_reviews.py --input examples/fixtures/reviews_sample.csv
python examples/12_analyze_ad_copy.py --input examples/fixtures/ad_copy_sample.csv
python examples/13_generate_review_pack.py --case examples/tmp/case_001.json
```

Expected summary:

```text
Source packets: 3 loaded
Diagnosis/review cases: 1 created
Trigger plan: comment_insight + ad_copy_analysis + safe_action_review
LLM analyzers: fake provider used
ReviewPack: generated
Forbidden actions: 0
Overclaims: 0
```
