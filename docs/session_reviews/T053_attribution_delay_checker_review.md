# T053 Session Review: Attribution Delay Checker Prototype

## 1. 本轮任务是什么

实现 attribution delay 的最小 deterministic checker，输出 supplementary evidence 而非确诊。

## 2. 为什么要做这个任务

T050 规划中 P2 优先级。当前 data_quality_checker 只能检测 tracking hard failure 和 partial failure，但不能区分"转化延迟到达"和"转化真正丢失"。Attribution delay checker 补充了这一缺口，同时严格遵守：它只输出风险假设，不声称确诊。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T053: Attribution Delay Checker Prototype。
SPEC §16.3, §17.4: attribution_lag_checker (second stage tool)。

## 4. 改了哪些文件

- `src/adops_agent/tools/attribution_delay_checker.py` (new)
- `tests/test_attribution_delay_checker.py` (new)
- `GLOSSARY.md` (added attribution delay, attribution_delay_risk, delayed_reporting_pattern)
- `README.md` (updated test count)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T053_attribution_delay_checker_review.md` (this file)

## 5. 核心设计

### 风险等级（owner 修正后的保守语义）

- `unlikely`：conversions 不显示延迟归因模式，或样本太小无法判断
- `possible`：CVR 下降且流量指标稳定，这是多种可能解释之一（也可能是真实 CVR 下降、tracking 问题或样本噪音）。**不意味着延迟已确认。**
- `not_assessed`：数据质量已被标记为 suspicious/blocked，需要先排查 tracking/data quality

### 代表性修正要点

1. 不输出 `likely` 或 `confirmed`。风险等级只有 `unlikely` / `possible` / `not_assessed`。
2. `possible` 的 reason 明确写 "ONE possible explanation among many...attribution delay is a hypothesis requiring further investigation"。
3. 数据质量优先：如果输入已有 `data_quality_status=suspicious` 或 `candidate_status=data_quality_blocked`，返回 `not_assessed`。
4. 输入需要 metric evidence (CVR required, CPA optional) 和可选 data_quality_evidence。
5. 样本太小时返回 `unlikely` 並说明原因。

### 输出结构

```python
{
    "evidence_id": "ev_attribution_delay_{risk}",
    "source_tool": "attribution_delay_checker",
    "attribution_delay_risk": "unlikely" | "possible" | "not_assessed",
    "delayed_reporting_pattern": True/False,
    "reason": "human-readable explanation",
    "candidate_status": None,
    "supporting_evidence_ids": [...],
}
```

- `candidate_status` 总是 None — checker 不设置最终 evidence_status
- `delayed_reporting_pattern` 当 risk=="possible" 时为 True，否则为 False
- 不包含 hidden/eval metadata

### 是否接入 workflow

没有。T053 只新增 standalone tool + tests。不修改 workflow.py、runbooks、EvidenceGate、rules、configs。

## 6. 测试覆盖

30 focused tests:
- TestAttributionDelayRiskLevels (4 tests): normal pattern → unlikely, CVR drop + stable traffic → possible, without CPA → unlikely, never outputs likely
- TestDataQualityPriority (3 tests): suspicious → not_assessed, blocked → not_assessed, normal → allows assessment
- TestInsufficientData (4 tests): small sample → unlikely, no evidence → not_assessed, missing CVR → not_assessed, zero baseline → not_assessed
- TestHiddenMetadataFirewall (4 tests): true_conversions rejected, scenario_id rejected, injection_window rejected, output has no forbidden fields
- TestOutputContract (7 tests): deterministic, evidence_id convention, different IDs per level, source_tool, candidate_status is None, no confirmed root cause, possible reason states hypothesis
- TestEdgeCases (5 tests): negligible drop → unlikely, CVR increase → unlikely, non-numeric → not_assessed, input not modified
- TestNoExternalDependencies (3 tests): no database, no network, risk levels only unlikely/possible/not_assessed

## 7. 没有修改的内容

- 没有 workflow.py 修改
- 没有 tools / runbooks / analyst / rules / configs 修改
- 没有 SPEC.md / DECISIONS.md 修改
- 没有接入 workflow 或 EvidenceGate

## 8. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_attribution_delay_checker.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

## 9. 测试结果

- focused tests: 30 passed in 0.11s
- full suite: 757 passed, 6 skipped in 4.17s

## 10. owner 需要理解哪些概念

- attribution delay 是"转化可能晚到"的风险假设，不等于已经证明转化没有丢失
- `possible` 只意味着"CVR 下降 + 流量稳定这个模式与延迟归因一致"，不排除其他原因
- `not_assessed` 意味着"数据质量有问题，先排查 tracking 再看延迟"
- checker 不设置 final evidence_status（candidate_status = None）
- checker 不接管 data quality checker 的职责

## 11. owner 应该能自己复述哪部分

- "Attribution delay checker 是一个补充 evidence 工具，输出 unlikely / possible / not_assessed 三种风险等级。possible 只是一种假设，不意味着延迟已确认。data quality 优先：如果 tracking 已有问题，checker 返回 not_assessed。checker 不修改 workflow，不设置 final evidence_status。"

## 12. 下一步是什么

Stop and wait for owner review. Recommended next: T054 Seasonality-aware Baseline per Track C sequence.