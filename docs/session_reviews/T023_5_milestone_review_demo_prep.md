# T023.5 教学复盘：里程碑复盘与 Demo 准备

## 一、本轮任务总览

任务 ID：T023.5

任务类型：文档、里程碑复盘和演示准备，不是功能开发。

覆盖阶段：

- M0 Rules-only Core MVP
- M1 Controlled LLM Report Writer
- M1.2 RG1-lite Rule Governance Foundation

一句话总结：把 T001-T023 已完成能力整理成 owner 能运行、能展示、能解释、也知道不能夸大什么的一套文档。

## 二、为什么要做

项目已经有 23 个正式任务和一个完整 M0 闭环。如果继续直接开发，owner 容易只记得模块名，却难以清楚回答：

- 系统现在到底能做什么？
- 演示时运行哪条命令？
- 三个 golden case 分别证明什么？
- LLM 在哪里，不能做什么？
- EvidenceGate 和 Policy Engine Lite 为什么并存？
- 下一阶段有哪些选择？

本轮把这些问题集中回答，先巩固已有成果，再决定下一阶段。

## 三、修改文件

- `README.md`：更新项目摘要、当前里程碑、Quickstart、测试和安全原则。
- `docs/MILESTONE_REVIEW_M0_M1.md`：完整里程碑总结和 T001-T023 任务清单。
- `docs/DEMO_GUIDE.md`：环境、测试、evaluator、三案例讲法和禁用表述。
- `docs/ARCHITECTURE_OVERVIEW.md`：分层架构、数据流、LLM 与状态所有权边界。
- `PROGRESS.md`：记录 T023.5 是文档任务，T024 仍未进入。
- `docs/session_reviews/T023_5_milestone_review_demo_prep.md`：本复盘。

owner 已明确批准这 6 个文件。没有修改 `GLOSSARY.md`，因为本轮没有引入必须新增的术语。

没有修改 `SPEC.md`、`ROADMAP.md`、`DECISIONS.md`、`src/`、`tests/` 或 `configs/`。

## 四、文档使用方式

### README

适合第一次打开仓库的人。它只回答：

- 项目是什么；
- 当前做到哪；
- 怎么安装和测试；
- 去哪里看 demo 与架构；
- 哪些安全原则不能破坏。

### Milestone Review

适合 owner 做阶段复盘或面试准备。它按 M0、M1、M1.2 解释能力、边界、限制和后续路线。

### Demo Guide

适合实际演示时照着运行。当前没有 CLI/UI，因此 demo 使用：

```text
pytest full suite
  -> evaluation harness
  -> three golden cases
  -> output fields and safety explanation
```

### Architecture Overview

适合解释模块为什么分层，以及为什么不能让 LLM、Report Writer 或 Runbook直接修改最终诊断状态。

## 五、关键事实核对

本轮没有凭记忆写命令，而是读取并运行了真实入口：

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

实际结果：

```text
total_cases = 3
passed_cases = 3
failed_cases = []
```

三个真实输出摘要：

```text
cpa_spike_clean:
  selected_runbook = cpa_spike
  evidence_status = sufficient

tracking_risk:
  selected_runbook = tracking_health
  evidence_status = data_quality_blocked
  safe actions = tracking checks + budget protection

fallback_low_sample:
  selected_runbook = fallback
  evidence_status = insufficient_data
  safe action = extend_observation_window
```

## 六、安装说明为什么这样写

`pyproject.toml` 定义了 editable package 和 dev dependencies，所以 fresh setup 使用：

```powershell
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

当前仓库的虚拟环境已经安装 `adops-agent`，但缺少可导入的 `setuptools` build backend。重新 editable install 因此失败。文档没有隐藏这一点，而是明确 fresh setup 要先安装构建工具，且依赖安装可能需要网络。

这不是业务测试失败，也没有修改项目配置来掩盖环境问题。

## 七、owner 应该能复述的架构

```text
Data 生成和切窗口；
Tools 计算和取证；
Runbooks 固定编排；
Evidence/Claim/Action 层约束结论和建议；
Report 层只渲染和检查；
EvidenceGate 产生 M0 final evidence_status；
Evaluation Harness 用三道标准题做回归；
LLM 只在受控报告边界工作；
Policy Engine Lite 独立验证 RG1-lite，没有接入 M0。
```

## 八、演示中不能说什么

不能说：

- 系统已生产可用；
- 接入了真实广告平台；
- 能自动优化预算或出价；
- 能确认真实根因；
- 三个案例证明真实准确率；
- 已接 DeepSeek 或其他真实 LLM；
- Policy Engine Lite 已替代 EvidenceGate。

应该说：

> 当前是一个可测试、可追踪、带安全降级的诊断原型。它证明了工程闭环和安全边界，没有证明真实业务效果。

## 九、测试与验证

要求的最终命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

测试结果在本轮完成前写入 Review Packet 和 PROGRESS。

实际结果：

```text
360 passed in 1.68s
```

文档范围还会通过以下命令核对：

```powershell
git diff --name-only
```

应只出现本轮批准的文档和 `PROGRESS.md`。

## 十、边界与风险

- README Quickstart 的 fresh dependency installation可能需要网络。
- 当前 demo 是开发者演示，不是非技术用户 UI。
- golden cases 只有 3 个，是 regression checks。
- 里程碑文档总结当前实现，不改变 SPEC 或未来 ROADMAP。
- 没有新增 ADR，因为 owner 已明确把本轮定义为文档任务，没有新架构决策。

## 十一、下一步

T024 不进入。后续由 owner选择：

- 继续里程碑演示与讲解；
- 进入 M1.5 template-first Analyst；
- 规划 M2 数据真实性；
- 先扩展评测深度；
- 未来 trigger 条件变化时重新考虑 RG2-full。

本轮不会替 owner 选择下一阶段。
