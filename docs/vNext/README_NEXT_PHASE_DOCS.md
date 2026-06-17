# AdOps vNext 文档包说明

本文件包用于指导 `AdOps Diagnosis Agent` 的下一阶段二次开发。当前项目已经完成 rules-first 诊断闭环、Track A/B/C 收口、T047.5 controlled real DeepSeek smoke、GitHub release pre-check。下一阶段不再继续扩张“重新计算平台已有报表”的方向，而是转向：

```text
平台报表 / 原始数据 / 搜索词 / 评论 / 广告文案
  → Source Adapters
  → Source Packets
  → DiagnosisResult / ReviewCase
  → TriggerPlan
  → LLM Analyzers
  → ReviewPack / CreativeBrief
```

## 这版修正了什么

1. `SPEC.md` 内部补全完整架构，不再只写原则。
2. `ROADMAP.md` 改成可执行粒度，每个任务都有目标、允许文件、完成标准、测试和非目标。
3. 明确 `DiagnosisPacket` 不再作为所有输入的入口。正确边界是：
   - `SourcePacket`：输入数据规范化后的结构。
   - `DiagnosisResult / ReviewCase`：诊断或审查之后的结果。
   - `TriggerPlan`：决定是否调用后续 analyzer。
   - `InsightResult`：LLM analyzer 输出。
   - `ReviewPack`：最终给人看的包。
4. 数据来源全部改为真实现有 dataset / 用户导入，不再要求自己编大规模数据。
5. 外部项目只做分级复用：reference / product-shape reuse / optional connector / direct code import。默认不复制代码。

## 推荐使用方式

把本文件包复制到项目根目录或 `docs/vnext/`，然后让 Codex 先执行文档整合任务，而不是立刻写功能代码。

推荐第一批任务：

```text
T058 — Example Gallery + Human-readable Walkthrough
T059 — Adopt vNext SPEC / ROADMAP docs
T060 — Dataset Source Cards + License Notes
T061 — External Reuse Review
T062 — Source Packet Contracts
```

完成 T059-T062 后再进入 Adapter / Analyzer 代码实现。

## 文件列表

| 文件 | 用途 |
|---|---|
| `SPEC.md` | 下一阶段权威规格，包含完整架构和边界 |
| `ROADMAP.md` | 可执行任务路线图，重点详细 |
| `ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md` | Packet、Trigger、Analyzer、Agent 边界详解 |
| `DATASET_SOURCE_CARDS.md` | 真实数据来源链接、用途、限制、许可证检查 |
| `EXTERNAL_REUSE_AND_INTEGRATION.md` | 外部项目如何参考/复用/接入 |
| `EVALUATION_PROTOCOL.md` | 轻量评测方法与验收指标 |
| `DEVELOPMENT_GUARDRAILS.md` | 给 Codex / Claude 的开发规范 |
| `MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md` | 每个模块可能效果差的原因和优化方案 |
| `EXAMPLE_TARGET_OUTPUTS.md` | 最终 demo / ReviewPack / CreativeBrief 示例 |
| `CODEX_NEXT_PHASE_PROMPT.md` | 给下一个 AI coding 窗口的启动提示词 |
| `GLOSSARY_NEXT_PHASE.md` | 下一阶段术语表 |
