# T023.6 教学复盘：Demo 演练与展示检查

## 一、本轮任务总览

任务 ID：T023.6

任务类型：演示演练、文档验证和 presentation check，不是功能开发。

所属阶段：M0/M1/M1.2 完成后的里程碑暂停期。

一句话总结：像 reviewer 一样照着现有文档运行项目，确认哪些演示步骤真的可用、哪些地方需要诚实说明风险。

## 二、为什么要做

写出文档不等于文档可演示。本轮专门验证：

- reviewer 能否找到正确入口；
- README 和 Demo Guide 的命令是否真实；
- 三个 golden case 是否产生文档所写结果；
- 架构边界能否在 3 分钟或 7 分钟内解释清楚；
- 安装、CLI、真实 API、真实 LLM 等限制是否被如实表达。

这一步减少正式演示时才发现命令不可用或说法过度的风险。

## 三、对应规格与路线图

- 对应 SPEC：rules-first、runtime/eval separation、evidence-grounded、安全动作和受控 LLM 边界。
- 对应 ROADMAP：不是新功能任务，不改变任务状态。
- T023 已关闭，RG2-full 未触发。
- T024、T026 均未进入。

## 四、修改文件

新增：

- `docs/DEMO_REHEARSAL_REPORT.md`：记录完整演练结果、演示脚本、问题和后续选项。
- `docs/session_reviews/T023_6_demo_rehearsal_review.md`：本教学复盘。

修改：

- `PROGRESS.md`：登记 T023.6 是 demo rehearsal 文档任务。

没有修改：

- `README.md`；
- `docs/DEMO_GUIDE.md`；
- `docs/ARCHITECTURE_OVERVIEW.md`；
- `docs/MILESTONE_REVIEW_M0_M1.md`；
- `SPEC.md`、`ROADMAP.md`、`DECISIONS.md`；
- `src/`、`tests/`、`configs/`；
- `GLOSSARY.md`，因为没有新增 owner 必须理解的术语。

## 五、演练输入与输出

本轮输入不是广告数据，而是：

```text
现有 README 和三份里程碑文档
  + 现有虚拟环境
  + 文档中的命令
```

本轮输出是：

```text
命令实跑结果
  + 三案例展示摘要
  + 3 分钟/7 分钟话术
  + 文档问题和下一步选项
```

没有生成或修改任何诊断 evidence、claim、action 或 status。

## 六、实际运行流程

1. 阅读全部治理文件。
2. 确认 git 起始状态 clean，分支为 `main`。
3. 阅读 README、Demo Guide、Architecture Overview 和 Milestone Review。
4. 检查 `my-ad-optimizer` Python 路径。
5. 检查 Python、editable package 和 build tooling。
6. 运行完整测试。
7. 原样运行 Demo Guide 的 evaluation 命令。
8. 原样运行可选三案例摘要。
9. 尝试文档中的 editable install 命令并记录真实结果。
10. 编写 rehearsal report，不修改被检查的文档。

## 七、验证结果

### 虚拟环境

```text
path exists: yes
Python: 3.12.0
adops-agent: 0.1.0 editable install
setuptools metadata: not found
```

### 全量测试

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
首次演练：360 passed in 1.24s
最终验证：360 passed in 1.08s
```

### Evaluation Harness

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

结果：

```text
3 total
3 passed
0 failed
```

### 三个案例

```text
cpa_spike_clean
  -> cpa_spike
  -> sufficient
  -> report valid

tracking_risk
  -> tracking_health
  -> data_quality_blocked
  -> tracking checks + budget protection
  -> report valid

fallback_low_sample
  -> fallback
  -> insufficient_data
  -> extend_observation_window
  -> report valid
```

### Editable install

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

结果：pip 找到本地项目，但停在安装 build dependencies，本次命令在 45 秒后超时。

这说明业务演示入口正常，但 fresh setup 依赖网络和构建工具，正式演示前应预装环境，不应现场下载依赖。

## 八、owner 需要理解的重点

### 演示证明了什么

- 当前仓库测试健康；
- 三个 M0 golden case 可稳定回归；
- workflow 路由、final status、安全动作和 verifier 输出符合预期；
- 当前文档足以解释架构与安全边界。

### 演示没有证明什么

- 没有证明生产可用；
- 没有证明真实广告数据上的准确率；
- 没有证明统计显著性；
- 没有证明真实业务收益；
- 没有接入真实 LLM 或广告 API；
- 三个案例不是统计评测。

## 九、面试时应能复述的五个问题

1. rules-first：确定性计算和安全判断必须可测试、可追踪。
2. controlled LLM：LLM 只能润色已有报告，不能改诊断、状态或动作。
3. runtime/eval separation：运行时不能偷看出题答案。
4. safe action allowlist：证据不确定时不能把不确定性变成真实操作风险。
5. RG2-full 未触发：当前只有 4 条活跃规则、周内 1 次变更、无安全失败，也没有 owner showcase 选择。

## 十、边界与风险

- 当前 demo 没有 CLI，命令偏开发者风格。
- fresh editable install 在本机需要额外准备 build tooling 或网络。
- pytest 默认 verbose，屏幕共享时应只强调最终结果。
- 当前只有三个 deterministic golden cases。
- 本轮只记录问题，不修 README 或现有 docs。
- 没有进入 T024 或 T026。

## 十一、owner 可以自己做的小练习

1. 用 30 秒解释为什么 tracking risk 要先保护预算。
2. 用 30 秒解释 EvidenceGate 和 Policy Engine Lite 的区别。
3. 不看文档，复述三个 golden case 的 runbook 和 final status。
4. 用一句话说明为什么三个 golden case 不等于统计评测。

## 十二、更新记录

- `PROGRESS.md`：已更新 T023.6。
- `DECISIONS.md`：不需要更新，没有新架构决策。
- `GLOSSARY.md`：不需要更新，没有必要新术语。
- 教学复盘：已保存到本文件。

## 十三、下一步

本轮只提出选项，不进入任何下一任务：

- 经 owner 批准后补一个 pre-demo environment checklist；
- 单独批准后实现 CLI demo entrypoint；
- 单独批准后增加 golden cases；
- 未来用 injectable adapter 接 DeepSeek，但继续受 schema/verifier/fallback 约束。

T024 和 T026 均保持未进入。
