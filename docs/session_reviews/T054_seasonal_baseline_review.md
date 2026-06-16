# T054 Session Review: Seasonality-aware Baseline Prototype

## 1. 本轮任务是什么

实现 weekday-aligned baseline row selection prototype（`select_seasonal_windows`），不替换现有 blind baseline，不聚合指标，不接入 workflow。

## 2. 为什么要做这个任务

T050 规划中 P2 优先级。当前 blind baseline 是简单 trailing N-day 平均，无法区分工作日 vs 周末的 CTR/CVR 差异。Seasonality-aware baseline 按星期几对齐历史数据，是 baseline 方法论的第二阶段增强。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T054: Seasonality-aware Baseline Prototype。
SPEC §7.3, §13.7, §16.5: seasonality-aware baseline（第二阶段）。

## 4. 改了哪些文件

- `src/adops_agent/data/seasonal_baseline.py` (new)
- `tests/test_seasonal_baseline.py` (new)
- `GLOSSARY.md` (added seasonal baseline, seasonal_weeks, weekday_alignments)
- `README.md` (updated test count)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T054_seasonal_baseline_review.md` (this file)

## 5. 核心设计

### select_seasonal_windows()

输入：
- `runtime_rows`: 带 date 字段的 daily metrics rows（不允许包含 hidden/eval metadata）
- `current_days`: 最近多少天作为 current window（默认 1）
- `seasonal_weeks`: 向前找多少个同星期的周数（默认 4）

输出：
- `baseline_rows`: weekday-aligned baseline rows
- `current_rows`: current window rows
- `baseline_dates`: 排序后的 baseline ISO 日期列表
- `current_dates`: 排序后的 current ISO 日期列表
- `weekday_alignments`: {current_date_str: [same-weekday baseline date strings]}
- `method`: "seasonal_weekday"
- `warning`: None（足够历史）或 "insufficient_same_weekday_history"（历史不足，baseline_rows=[]）

### 关键约束

1. **Blind**: 只读取 date 字段，不读取 injection_window / ground_truth / scenario_id 等。
2. **Reject hidden/eval metadata**: 如果 runtime_rows 包含 true_conversions / scenario_id / injection_window / hidden_ground_truth / ground_truth / acceptable_outputs / primary_hidden_driver，立即 ValueError。
3. **No future rows**: baseline dates 一定在 latest current date 之前。
4. **No aggregation**: 只选择 row，不算 CTR/CVR/CPA/ROAS，不替代 metric_calculator。
5. **Insufficient history**: 返回 baseline_rows=[], warning="insufficient_same_weekday_history"，不是可用 baseline。
6. **Invalid input**: ValueError（empty rows, missing date, invalid date, current_days<=0, seasonal_weeks<=0）。
7. **Multi-campaign preserved**: 同日多 campaign rows 全部保留。

### 不修改的内容

- 不修改 baseline.py
- 不修改 workflow.py
- 不接入 M0 workflow
- 不修改 tools / runbooks / analyst / rules / configs
- 不修改 SPEC.md / DECISIONS.md

## 6. 测试覆盖

37 focused tests:
- TestWeekdayAlignment (3 tests): Monday→Monday, Tuesday→Tuesday, Sunday→Sunday
- TestCurrentDaysMultiple (3 tests): 3 days align different weekdays, 7 days cover full week, 1 day single date
- TestMultipleCampaigns (2 tests): 3 campaigns preserved, 1 campaign baseline
- TestInsufficientHistory (4 tests): warning returned, current_rows still returned, exact weeks no warning, warning result not usable baseline
- TestInvalidInput (6 tests): empty, missing date, invalid date, current_days<=0, seasonal_weeks<=0, insufficient unique dates
- TestHiddenMetadataRejection (8 tests): 7 forbidden fields each raise ValueError, clean rows no error
- TestNoFutureRows (2 tests): baseline dates before current, no rows after current used
- TestOutputContract (5 tests): output keys, method, warning None, warning set, weekday_alignments keys match current_dates
- TestDeterminism (2 tests): same input same output, date objects and strings produce same result
- TestNoExternalDependencies (2 tests): no database imports, no network imports

## 7. 没有修改的内容

- baseline.py 未修改
- workflow.py 未修改
- EvidenceGate / runbooks / rules / configs 未修改
- SPEC.md / DECISIONS.md 未修改

## 8. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_seasonal_baseline.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

## 9. 测试结果

- focused tests: 37 passed in 0.22s
- full suite: 794 passed, 6 skipped in 4.57s

## 10. owner 需要理解哪些概念

- **Seasonal baseline** 是按星期几对齐历史数据的 baseline 选择方法，不是聚合或统计计算
- **weekday_alignments** 是当前日期到同星期 baseline 日期的映射，用于验证对齐正确性
- **seasonal_weeks** 是向前回溯几周的同星期数据，默认 4 周
- **insufficient_same_weekday_history** 表示历史同星期数据不够，此时 baseline_rows 为空，不可用作 baseline
- **hidden/eval metadata reject** 是 fail-fast：_runtime rows 中包含 forbidden fields 直接 ValueError，而不是忽略
- **Blind** 意味着只看 date，不看 injection_window / ground_truth / scenario_id
- 当前是 **standalone prototype**，没有接入 workflow，不替换现有 baseline

## 11. owner 应该能自己复述哪部分

- "Seasonal baseline 是一个 standalone prototype，按星期几对齐历史数据做 baseline 选择。它只选行、不聚合指标、不替换现有 workflow。如果 runtime rows 包含 hidden metadata 就直接报错。历史数据不足时返回 warning 和空 baseline_rows。它没有声称 production-level 季节性建模。"

## 12. 下一步是什么

Stop and wait for owner review. Recommended next: T052 (Review UI) per Track C sequence.