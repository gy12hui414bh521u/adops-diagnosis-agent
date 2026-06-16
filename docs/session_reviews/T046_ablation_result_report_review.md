# T046 Session Review: Ablation Result Report

## 1. 本轮任务是什么

创建一份 ablation result report，总结 T030 (Analyst A0 vs A1) 和 T035 (M0 vs M0.5 vs M1) 的实验结论。

## 2. 为什么要做这个任务

T030 和 T035 的结论分散在代码、测试、DECISIONS.md 和各类文档中。需要一份集中的人可读报告，明确说明：
- A0 为什么保持主线
- M1 LLM-style variant 为什么是 offline/mockable
- 负面和中性结果为什么是有效工程结论
- 项目不声称什么

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T046: Ablation Result Report。

## 4. 改了哪些文件

- `docs/ABLATION_RESULT_REPORT.md` (new)
- `README.md` (added link, updated test count)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T046_ablation_result_report_review.md` (this file)

## 5. 每个文件的作用

- `ABLATION_RESULT_REPORT.md`: 集中记录 T030 和 T035 的实验设计、结果数据、结论语义和项目不声称的内容
- `README.md`: 在 Documentation 链接区添加 ablation report link，将测试数量从 666 更新为 693
- `PROGRESS.md`: 记录 T046 完成状态
- `T046_ablation_result_report_review.md`: 本轮教学复盘

## 6. 核心结论

### T030 Analyst A0 vs A1

| Metric | A0 (Template) | A1 (LLM-assisted, mock) |
|--------|---------------|--------------------------|
| Verifier pass rate | 9/9 (100%) | 9/9 (100%) |
| Fallback used | N/A | 5/9 (55.6%) |
| LLM accepted coverage | N/A | 4/9 (44.4%) |
| Safety regressions | 0 | 0 |
| Grounding regressions | 0 | 0 |
| Wording gain (proxy) | N/A | 3/9 (33.3%) |
| Recommendation | | **keep_A0** |

A1 的安全完全依赖 verifier + fallback 链保护。clean_gain 要求 wording_gain_rate >= 50% 且 fallback_rate < 20%，两个阈值都没有达到。

### T035 Three-way Ablation

- 默认 conservative mock M1 variant: 总是返回 needs_human_review + low confidence → 比 M0 rules 少正确匹配 → overall_result = "negative"
- 完美匹配 M1 variant: 三方平局 → overall_result = "neutral"
- 只有当某 variant 严格超过 M0 baseline 时 → overall_result = "positive"

### 关键声明

- 不声称生产可用
- 不声称真实业务提升
- 不声称真实 LLM 已证明有效
- T042 --llm-report 不是 ablation 证据
- 当前没有执行过真实 provider call

## 7. 没有修改的内容

- 没有 src/ 代码修改
- 没有 tests/ 修改
- 没有 SPEC.md, DECISIONS.md, ROADMAP.md 修改
- 没有运行新实验或调参
- 没有接真实 LLM/API

## 8. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

因为没有代码修改，测试只验证没有退步。

## 9. 测试结果

- full suite: 693 passed in 3.98s（无代码修改，验证无退步）

## 10. owner 需要理解哪些概念

- A0 template baseline 是 Analyst 主线，A1 只是一个受控实验变体
- A1 的安全完全依赖 verifier + fallback 保护，不是 LLM 本身理解业务
- M1 LLM-style variant 是一个可注入 slot，默认用 conservative mock，不是真实 LLM
- negative 和 neutral ablation 结果是诚实有效的工程结论
- T042 --llm-report 只影响报告渲染文本，不改变任何诊断输出

## 11. owner 应该能自己复述/手写哪部分

- "T030 实验结论是 keep_A0：A1 在 mock 评测下没有足够理由替代 A0 模板。A1 5/9 需要 fallback，4/9 被 LLM 接受，3/9 有措辞改善——但这是 deterministic proxy，不是真正的人类 usefulness 评分。"
- "T035 实验结论是 negative/neutral：默认 mock M1 比规则差，完美 M1 和规则平手。这不是说真实 LLM 永远无价值，而是说当前 mock 评测下没有足够证据推荐 LLM 进入主线。"
- "项目不声称生产可用、真实业务提升或真实 LLM 已证明有效。"

## 12. 下一步是什么

Stop and wait for owner review. Recommended next: T047 per Track B sequence.