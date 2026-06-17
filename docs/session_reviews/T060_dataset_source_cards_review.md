# T060 Session Review: Dataset Source Cards with License / Usage Notes

## 1. Task
T060 — Dataset Source Cards with License / Usage Notes

## 2. Why
vNext 方向需要真实数据来源，不能靠手写大样本。T059 采纳的 DATASET_SOURCE_CARDS.md 有基础内容但缺少：每个 dataset 的"第一阶段是否推荐"字段、license/terms 检查清单、fixture 创建流程和 fixture 目录规范。T060 补全这些内容，确保后续 adapter 任务有明确的数据来源约束。

## 3. SPEC / ROADMAP Reference
- ROADMAP T060: Dataset Source Cards with License / Usage Notes
- SPEC §5: 数据源要求
- DATASET_SOURCE_CARDS.md section 0: 使用原则

## 4. Changed Files
- `docs/DATASET_SOURCE_CARDS.md` (updated — 13 cards enhanced, 2 new sections)
- `data/fixtures/README.md` (new)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T060_dataset_source_cards_review.md` (this file)

## 5. Role of Each File
- `docs/DATASET_SOURCE_CARDS.md`: 列出所有允许使用的数据来源，每个 dataset 有链接、用途、限制、第一阶段推荐、license 状态。新增 license 汇总表和 fixture 创建流程。
- `data/fixtures/README.md`: 解释 data/fixtures/ 目录用途，区分 data/fixtures/ vs examples/fixtures/ vs tests/fixtures/，规定 fixture 大小和匿名化要求。

## 6. Core Flow
1. 为 13 个 dataset card 逐个添加"第一阶段推荐"字段
2. 为 13 个 dataset card 逐个添加"License / terms"字段
3. 新增 section 7: license 检查清单汇总表
4. 新增 section 8: fixture 创建流程（9 步）
5. 创建 data/fixtures/ 目录和 README.md
6. 解释三种 fixture 目录的区别

## 7. Key Design Decisions
- 所有公开 dataset 的 license 状态默认标记 "needs owner/license check before use"，不构成法律批准
- 用户自有数据导出（Facebook/Meta、Amazon Ads、generic）不涉及公开 license，但仍不得提交真实客户数据
- 第一阶段推荐分为三档：推荐、有条件推荐、不推荐
- 不创建实际 CSV fixture — fixture 在 T063-T067 各 adapter 任务中创建
- 三种 fixture 目录有明确分工：data/fixtures/（共享）、examples/fixtures/（demo）、tests/fixtures/（测试）

## 8. Input
- T059 采纳的 docs/DATASET_SOURCE_CARDS.md（13 个 dataset card 基础版）
- owner 修订要求：保守 license 状态、区分三种 fixture 目录、不创建实际 CSV

## 9. Output
- 13 个 dataset card 全部包含：source link、用途、限制、第一阶段推荐、license/terms
- license 汇总表（13 行）
- fixture 创建流程（9 步）
- data/fixtures/README.md（含三种目录对比表）

## 10. How to Test
```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```
确认 839 tests 仍通过（无 src/ 或 tests/ 改动）。

文档验证：
- 确认每个 dataset card 有"第一阶段推荐"字段
- 确认每个 dataset card 有"License / terms"字段
- 确认 section 7 license 汇总表存在
- 确认 section 8 fixture 创建流程存在
- 确认 data/fixtures/README.md 存在并解释三种目录

## 11. Test Results
- pytest: 839 passed, 6 skipped（无代码改动）
- 14 个"第一阶段推荐"字段确认
- 15 个"License / terms"字段确认
- 所有 13 个 dataset 有 source link
- data/fixtures/README.md 存在且内容完整

## 12. Edge Cases
- 公开 dataset 的 license 状态全部保守标记为 "needs owner/license check before use"
- 用户自有数据不涉及公开 license，但仍需匿名化
- SQID（多模态）不推荐第一阶段使用
- AmazonQAC 标记为 advanced phase，不推荐第一阶段

## 13. Concepts Owner Should Understand
- **Dataset source card**: 每个 dataset 的身份证，记录来源、用途、限制、推荐等级、license 状态
- **License 保守原则**: 只有 owner 确认官方 source 页面的 license 明确允许时才能标记 "confirmed"，否则一律 "needs check"
- **三种 fixture 目录**: data/fixtures/（共享数据样本）、examples/fixtures/（demo 输入）、tests/fixtures/（测试专用）
- **不创建实际 fixture**: T060 只建目录和规范，实际 CSV 在 T063-T067 创建

## 14. Owner Should Be Able to Recount
- 为什么需要 dataset source cards：后续 adapter 需要真实数据来源约束
- license 状态为什么全是 "needs check"：保守原则，不构成法律批准
- 三种 fixture 目录的区别：共享 vs demo vs 测试
- T060 没有创建任何实际 CSV fixture

## 15. Next Steps
- 停止；下一个 ROADMAP 任务是 T061 — External Project Reference and Reuse Review
- 不自动进入 T061