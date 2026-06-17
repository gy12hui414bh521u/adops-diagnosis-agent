# T059 Session Review: Adopt vNext SPEC / ROADMAP / Architecture Docs

## 1. Task
T059 — Adopt vNext SPEC / ROADMAP / Architecture Docs

## 2. Why
vNext 文档已经在 docs/vNext/ 下就位，但根目录的 SPEC.md 和 ROADMAP.md 仍然是旧 Track A/B/C 版本。T059 把 vNext 文档正式提升为根目录权威位置，确保后续开发按 vNext Report-to-Insight Workbench 方向执行。

## 3. SPEC / ROADMAP Reference
- 新 SPEC.md: AdOps Report-to-Insight Workbench vNext（根目录）
- 新 ROADMAP.md: P0-P7 可执行路线（根目录）
- ADR-017 记录采纳决策

## 4. Changed Files
- `SPEC.md` (replaced with vNext version)
- `ROADMAP.md` (replaced with vNext version)
- `docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md` (new, copied from docs/vNext/)
- `docs/DATASET_SOURCE_CARDS.md` (new)
- `docs/EXTERNAL_REUSE_AND_INTEGRATION.md` (new)
- `docs/EVALUATION_PROTOCOL_VNEXT.md` (new, renamed to avoid conflict)
- `docs/DEVELOPMENT_GUARDRAILS_VNEXT.md` (new, renamed to avoid conflict)
- `docs/MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md` (new)
- `docs/EXAMPLE_TARGET_OUTPUTS.md` (new)
- `DECISIONS.md` (added ADR-017)
- `GLOSSARY.md` (appended vNext terms section G)
- `PROGRESS.md` (updated current state, authority statement, T059 entry)
- `docs/session_reviews/T059_vnext_docs_adoption_review.md` (this file)

## 5. Role of Each File
- `SPEC.md`: 项目唯一权威规格，现在是 vNext Report-to-Insight Workbench 版
- `ROADMAP.md`: P0-P7 可执行路线图，T060-T084 任务定义
- `docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md`: SourcePacket/DiagnosisResult/TriggerPlan/InsightResult/ReviewPack 边界详解
- `docs/DATASET_SOURCE_CARDS.md`: 真实数据来源链接、用途、限制
- `docs/EXTERNAL_REUSE_AND_INTEGRATION.md`: 外部项目复用分级（Level 0-3）
- `docs/EVALUATION_PROTOCOL_VNEXT.md`: 五层评测方法
- `docs/DEVELOPMENT_GUARDRAILS_VNEXT.md`: vNext 开发规范（补充 AGENTS.md）
- `docs/MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md`: 模块风险和优化指南
- `docs/EXAMPLE_TARGET_OUTPUTS.md`: 最终 demo / ReviewPack / CreativeBrief 示例
- `DECISIONS.md ADR-017`: 记录为什么采纳 vNext 方向
- `GLOSSARY.md section G`: vNext 新术语（SourcePacket, TriggerPlan, ReviewPack 等）

## 6. Core Flow
1. 验证 T058 已完成（commit 1e524fb，PROGRESS.md 已记录）
2. 复制 docs/vNext/SPEC.md → 根目录 SPEC.md（旧版由 git history 保留）
3. 复制 docs/vNext/ROADMAP.md → 根目录 ROADMAP.md
4. 复制 7 个 vNext 架构文档到 docs/（EVAL/GUARDRAILS 改名避免冲突）
5. 保留 docs/vNext/* 原位作为 staging/reference
6. 不修改 docs/archive/*
7. 添加 ADR-017 到 DECISIONS.md
8. 追加 vNext 术语到 GLOSSARY.md（section G）
9. 更新 PROGRESS.md 当前状态和权威性声明
10. 运行 pytest 确认无破坏

## 7. Authority Statement
- 根目录 SPEC.md 和根目录 ROADMAP.md 是 T059 之后唯一执行入口。
- docs/vNext/* 保留为原始 staging 参考，不作执行入口。
- docs/archive/* 是历史备份，不具权威性。
- 旧 SPEC.md / ROADMAP.md 由 git history 保留，不在 T059 中额外归档。

## 8. Input
- docs/vNext/ 下 12 个文档（含 SPEC.md 和 ROADMAP.md）
- owner 修订要求：不创建 archive 备份，不修改 docs/archive/*，保留 docs/vNext/* 原位

## 9. Output
- 根目录 SPEC.md 和 ROADMAP.md 成为 vNext 权威文档
- docs/ 下 7 个新架构文档
- DECISIONS.md 新增 ADR-017
- GLOSSARY.md 新增 section G（vNext 术语）
- PROGRESS.md 更新到 vNext P0 阶段

## 10. How to Test
```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```
确认所有 839 tests 仍通过（无 src/ 或 tests/ 改动）。

文档验证：
- 确认根目录 SPEC.md 标题为 "AdOps Report-to-Insight Workbench vNext"
- 确认根目录 ROADMAP.md 包含 "P0 — Documentation and Architecture Adoption"
- 确认 docs/ 下 7 个新文档存在
- 确认 DECISIONS.md 包含 ADR-017
- 确认 GLOSSARY.md 包含 section G

## 11. Test Results
- pytest: 839 passed, 6 skipped（无代码改动）
- 所有 7 个 adopted docs 存在且可读
- 根目录 SPEC.md 内容正确
- 根目录 ROADMAP.md 内容正确

## 12. Edge Cases
- EVALUATION_PROTOCOL.md 和 DEVELOPMENT_GUARDRAILS.md 在 docs/vNext/ 中没有 _VNEXT 后缀，但 docs/ 下可能有同名旧文件。T059 使用 _VNEXT 后缀避免冲突。
- docs/vNext/ 保留原位，不删除，避免丢失 staging 参考。
- 旧 SPEC.md / ROADMAP.md 不归档到 docs/archive/，由 git history 保留。

## 13. Concepts Owner Should Understand
- **vNext 方向转变**: 从"重新计算广告平台已有指标"转向"导入报表 → 诊断分诊 → 触发评论/文案/关键词洞察 → 生成 Review Pack / Creative Brief"
- **权威性**: 根目录 SPEC.md 和 ROADMAP.md 是唯一执行入口；docs/vNext/* 只是 staging
- **不修改项**: AGENTS.md 红线仍适用，src/tests/configs/examples/ 未修改
- **ADR-017**: 记录了为什么采纳 vNext 方向，保留旧 ADR 不重写

## 14. Owner Should Be Able to Recount
- T059 把 vNext 文档从 docs/vNext/ 提升到根目录权威位置
- 根目录 SPEC.md 和 ROADMAP.md 现在是 vNext 版本
- docs/vNext/* 保留但不再作为执行入口
- docs/archive/* 不被修改
- 没有任何代码改动（src/、tests/ 未修改）
- 旧 ADR-001 到 ADR-016 保留不重写
- 新增 ADR-017 记录采纳决策

## 15. Next Steps
- 停止；下一个 ROADMAP 任务是 T060 — Dataset Source Cards with License / Usage Notes
- 不自动进入 T060