# T023.7 教学复盘：Pre-demo Setup 与安装可靠性

## 一、本轮任务总览

任务 ID：T023.7

任务类型：setup 文档可靠性修补，不是功能开发。

所属阶段：M0/M1/M1.2 完成后的演示准备期。

一句话总结：把“现场重新安装”改成“优先验证已有环境”，降低 demo 因网络或 build dependency 下载而中断的风险。

## 二、为什么要做

T023.6 已证明测试和三个 golden case 都能运行，但 fresh editable
install 停在 `Installing build dependencies`。如果正式演示从安装开始，
网络、package index 或构建工具都可能抢走演示时间。

本轮不改变项目代码，而是把可靠路径写清楚：

```text
先确认已有环境健康
  -> 直接运行测试和 evaluator
  -> 只有环境缺失时才做 fresh development setup
```

## 三、对应规格与路线图

- 对应 SPEC：可测试、可解释、范围受控的工程交付。
- 对应 ROADMAP：不是新功能任务，不改变任务状态。
- T023.6 已完成。
- T024 和 T026 均未进入。

## 四、修改文件

- `README.md`：把已有虚拟环境改为推荐 demo 入口。
- `docs/DEMO_GUIDE.md`：加入 pre-demo 健康检查、可选 fresh setup 和安装卡住时的处理。
- `docs/DEMO_REHEARSAL_REPORT.md`：补充 T023.7 follow-up。
- `PROGRESS.md`：登记本轮文档可靠性任务。
- `docs/session_reviews/T023_7_pre_demo_setup_review.md`：本教学复盘。

没有修改：

- `pyproject.toml`；
- `src/`、`tests/`、`configs/`；
- `SPEC.md`、`ROADMAP.md`、`DECISIONS.md`；
- architecture 和 milestone review 文档；
- `GLOSSARY.md`，因为没有必要新增术语。

## 五、为什么没有修改 pyproject.toml

当前配置：

```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"
```

这是标准 PEP 517 packaging 配置。`pip install -e ".[dev]"` 创建隔离
build environment 并尝试取得 build dependency，是预期行为，不是业务
代码缺陷。

为了避开现场网络问题而修改 build backend 或添加依赖，会把演示环境问题
变成项目配置变化，收益不足。因此本轮只调整操作顺序和故障说明。

## 六、推荐 Demo 路径

从固定项目根目录开始：

```powershell
cd E:\project4-ad-optimizer
Test-Path .\my-ad-optimizer\Scripts\python.exe
.\my-ad-optimizer\Scripts\python.exe --version
.\my-ad-optimizer\Scripts\python.exe -c "import adops_agent; print('adops_agent import: OK')"
.\my-ad-optimizer\Scripts\python.exe -m pytest --version
```

如果这些检查通过，直接运行：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
.\my-ad-optimizer\Scripts\python.exe -c "from pprint import pprint; from adops_agent.evaluation.eval_workflow import evaluate_golden_cases; pprint(evaluate_golden_cases())"
```

不需要在 demo 前重新 editable install。

## 七、Fresh Setup 的定位

Fresh setup 仍保留，但只用于环境缺失或损坏时的开发准备：

```powershell
py -m venv my-ad-optimizer
.\my-ad-optimizer\Scripts\python.exe -m pip install --upgrade pip setuptools
.\my-ad-optimizer\Scripts\python.exe -m pip install -e ".[dev]"
```

如果卡在 build dependencies：

1. 停止命令；
2. 检查网络和 package index；
3. 更新 `pip setuptools`；
4. 在演示前重试；
5. 不要破坏已通过健康检查的环境。

## 八、测试与验证

环境健康检查结果：

```text
virtual environment path: True
Python: 3.12.0
adops_agent import: OK
pytest: 9.0.3
```

Evaluation Harness：

```text
total_cases = 3
passed_cases = 3
failed_cases = []
```

最终全量测试：

```text
360 passed in 1.31s
```

## 九、owner 需要理解的概念

### Editable install 是否是每次 demo 的必需步骤？

不是。它用于把开发中的本地 package 安装到环境。现有环境已经能 import
项目并运行测试时，重复安装只增加演示风险。

### 为什么会安装 build dependencies？

pip 按 `pyproject.toml` 创建隔离构建环境，需要准备声明的 build backend。
如果缓存没有这些工具，就可能访问 package index。

### 这是不是项目功能失败？

不是。测试和 evaluator 都能运行。它是 fresh environment reproduction 的
外部依赖风险，因此通过 pre-demo 准备规避。

## 十、边界与风险

- 新机器仍可能需要网络或已缓存依赖。
- 现有虚拟环境必须在演示前跑健康检查。
- 当前仍无 CLI，demo 使用 pytest 和 Python evaluator 命令。
- 本轮没有证明跨操作系统安装。
- 本轮没有引入新依赖或修改 packaging 配置。
- 没有进入 T024 或 T026。

## 十一、大白话总结

这轮没有给系统加能力。

我们只是把演示顺序改得更稳：先检查已经能工作的环境，能用就直接演示，
不要临上场重新下载安装。新环境安装仍然保留，但应提前完成。这样减少了
网络和构建工具影响 demo 的机会，同时没有掩盖 fresh setup 的剩余风险。

## 十二、更新记录

- `PROGRESS.md`：已更新。
- `DECISIONS.md`：无需更新，没有新架构决策。
- `GLOSSARY.md`：无需更新。
- 教学复盘：已保存到本文件。

## 十三、下一步

本轮不进入任何下一任务。未来选项仍需 owner 单独批准，包括：

- 继续使用当前 test/evaluation demo；
- 增加更多 golden cases；
- 实现 CLI demo entrypoint；
- 未来接入受控 DeepSeek adapter。
