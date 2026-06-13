# T001 教学复盘：初始化项目目录结构

> 日期：2026-06-13
> 任务：T001 — 初始化项目目录结构
> 阶段：M0-A 项目骨架与基础设施

---

## 一、本轮任务总览

### 1. 本轮任务 ID
T001

### 2. 本轮任务标题
初始化项目目录结构

### 3. 本轮任务属于哪个阶段
M0 — Rules-only Core MVP（具体是 M0-A：项目骨架与基础设施）

### 4. 本轮任务对应 SPEC.md 哪一节
- SPEC.md §17A.3（Rule Governance 模块边界与目录结构）
- SPEC.md §21（目录结构设计）

### 5. 本轮任务对应 ROADMAP.md 哪个任务
ROADMAP.md T001 初始化项目目录结构

### 6. 本轮任务一句话总结
这轮给项目搭了一个"空房子"——创建了 8 个房间（子包），每个房间挂了门牌（__init__.py），配置了水管电线（pyproject.toml），并用测试验证每个房间都能进门。但房间里还没放家具（业务逻辑）。

---

## 二、为什么要做这个任务

### 1. 它解决什么问题？
没有目录结构，后续任何模块（synthetic_env、metric_calculator、anomaly_detector ...）都没地方放。就像盖楼前先要打地基和隔房间。

### 2. 如果不做这个任务，后面的模块会缺什么？
- 没有 `pyproject.toml` → pip 不知道这个项目叫什么、依赖什么、怎么测试
- 没有 `src/adops_agent/` → Python 找不到包，import 会报错
- 没有 `tests/` → 测试没地方放
- 没有子包目录 → 后续 T003-T020 的代码不知道放哪里

### 3. 它在整个数据流里的位置是什么？
T001 不在数据流里——它是项目的地基。所有后续模块都在它创建的目录结构里工作。

### 4. 它属于 本版新增能力吗？
否。属于原 M0 主线。没有涉及 Rule Governance、LLM Analyst、NL Intent Parser 等 本版新增内容。

---

## 三、本轮到底改了哪些文件

### 1. 新增文件（共 10 个）

| 文件 | 用途 |
|---|---|
| `pyproject.toml` | Python 项目的"身份证"：包名、版本、依赖、测试配置 |
| `src/adops_agent/__init__.py` | 顶层包入口，定义版本号 `__version__ = "0.1.0"` |
| `src/adops_agent/data/__init__.py` | 数据层：将来放 synthetic_env、metrics_schema、baseline |
| `src/adops_agent/tools/__init__.py` | 工具层：将来放 metric_calculator、anomaly_detector 等 |
| `src/adops_agent/evidence/__init__.py` | 证据层：将来放 evidence_store、claim_builder |
| `src/adops_agent/control/__init__.py` | 控制层：将来放 rules_control、evidence_gate |
| `src/adops_agent/runbooks/__init__.py` | Runbook 层：将来放 cpa_spike、tracking_health |
| `src/adops_agent/agent/__init__.py` | Agent 层：将来放 report_writer、report_verifier |
| `src/adops_agent/evaluation/__init__.py` | 评测层：将来放 golden_cases、eval_workflow |
| `tests/test_imports.py` | 验证以上 8 个包都能正常 import |

### 2. 修改文件
无。所有文件都是新增。README.md 保持原样。

### 3. 没有改、也不该改的文件
- 没有修改 SPEC.md（SPEC 是冻结的唯一权威规格）
- 没有修改 README.md（已有内容与 T001 后状态一致）
- 没有创建 analyst/ 目录（属于 M1.5）
- 没有创建 rules/ 目录（属于 M1.2）
- 没有创建 configs/ 目录（属于 M1.2）

### 4. 是否超过 5 个文件？
是。本轮创建了 10 个文件。原因：这是"目录骨架型"任务，所有子包需要一次性建好，让后续每个任务都有明确的归属地。owner 已批准。

---

## 四、代码层面的解释

### 1. 这个模块的输入是什么？
T001 没有输入数据。它的"输入"是 SPEC.md 和 ROADMAP.md 中规划好的目录结构。

### 2. 这个模块的输出是什么？
一个可被 Python import 的项目骨架。具体就是上面列出的 10 个文件。

### 3. 核心代码流程
T001 没有代码流程。唯一"逻辑"在测试文件里：
1. 尝试 `import adops_agent` → 验证顶层包存在
2. 尝试 `from adops_agent import data` → 验证子包存在
3. ... 以此类推，检查 8 个入口
4. 任何一个 import 失败 → 测试失败

### 4. 本轮最关键的代码段

**pyproject.toml 核心部分：**
```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"
```
- `[build-system]`：告诉 pip 用什么工具来"编译"这个项目
- `requires`：需要 setuptools 版本 ≥ 68.0
- `build-backend`：指定用 setuptools 的 build_meta 后端来构建

```toml
[project]
name = "adops-agent"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = ["pandas>=2.0", "numpy>=1.24", "pyyaml>=6.0"]
```
- `name`：包名，import 时用 `adops_agent`（注意是下划线）
- `version`：0.1.0 表示早期开发版本
- `requires-python`：至少需要 Python 3.10
- `dependencies`：这个项目需要 pandas（数据处理）、numpy（数值计算）、pyyaml（读 YAML 配置文件）

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
```
- `testpaths`：告诉 pytest 去 tests/ 目录找测试
- `python_files`：只把 `test_` 开头的文件当成测试

**tests/test_imports.py 一个测试函数：**
```python
def test_import_adops_agent():
    """Top-level package must be importable."""
    import adops_agent
    assert adops_agent.__version__ == "0.1.0"
```
- `import adops_agent`：Python 从 `src/` 目录找到 `adops_agent` 包
- `assert adops_agent.__version__ == "0.1.0"`：断言版本号是 0.1.0，不对就报错

### 5. 我需要掌握哪些 Python / 工程知识？
- **pyproject.toml 是什么**：Python 项目的标准配置文件，替代了以前杂乱的 setup.py/setup.cfg/requirements.txt
- **__init__.py 是什么**：放在目录里，让 Python 把这个目录当成"包"（package）。可以为空，也可以写初始化代码
- **包（package）vs 模块（module）**：包 = 一个目录（含 __init__.py）；模块 = 一个 .py 文件
- **pytest**：Python 最流行的测试框架，自动找 `test_` 开头的函数并运行
- **pip install -e**：-e 是 "editable" 模式，改了源代码不需要重新安装

### 6. 哪些代码我应该尝试自己手写？
1. 修改 `src/adops_agent/__init__.py` 里的版本号从 `0.1.0` 改成 `0.2.0`，然后跑测试看哪个测试失败
2. 在 `src/adops_agent/` 下新建一个子包 `utils/`（含 `__init__.py`），在 test_imports.py 里加一个新测试验证它可 import
3. 试着跑 `python -m pytest -v` 不加文件名，看 pytest 自动找到所有测试

---

## 五、专项检查

本轮不属于 Rule Governance、LLM Analyst、NL Intent Parser、M2 ablation 中任何一项。属于 M0 基础骨架。

---

## 六、测试与验证

### 1. 本轮运行了哪些测试命令？
```bash
python -m pytest tests/test_imports.py -v
```

### 2. 测试输出是什么？
```
tests/test_imports.py::test_import_adops_agent PASSED    [ 12%]
tests/test_imports.py::test_import_data PASSED           [ 25%]
tests/test_imports.py::test_import_tools PASSED          [ 37%]
tests/test_imports.py::test_import_evidence PASSED       [ 50%]
tests/test_imports.py::test_import_control PASSED        [ 62%]
tests/test_imports.py::test_import_runbooks PASSED       [ 75%]
tests/test_imports.py::test_import_agent PASSED          [ 87%]
tests/test_imports.py::test_import_evaluation PASSED     [100%]

8 passed in 0.10s
```

### 3. 每个测试在验证什么？
- `test_import_adops_agent`：顶层包存在且版本号正确
- `test_import_data`：data 子包可导入
- `test_import_tools`：tools 子包可导入
- `test_import_evidence`：evidence 子包可导入
- `test_import_control`：control 子包可导入
- `test_import_runbooks`：runbooks 子包可导入
- `test_import_agent`：agent 子包可导入
- `test_import_evaluation`：evaluation 子包可导入

### 4. 有没有手动运行 demo？
没有。本轮是骨架任务，没有可运行的业务代码。pip install 成功 + 8 个测试通过就是 demo。

### 5. 我作为 owner 应该如何自己验证？
```bash
cd E:\project4-ad-optimizer
my-ad-optimizer\Scripts\activate
python -m pytest tests/test_imports.py -v
```

---

## 七、边界情况和风险

### 1. 本轮处理了哪些边界情况？
- pyproject.toml build-backend 错误：第一次写错了后端路径，安装失败后立即修正为 `setuptools.build_meta`
- 确保只创建 M0 需要的子包，analyst/ 和 rules/ 未创建

### 2. 本轮没有处理哪些情况？为什么？
- 没有处理任何数据生成或业务逻辑（T004 之后才做）
- 没有创建 analyst/ 和 rules/ 目录（属于 M1.2/M1.5，M0 严禁泄漏）
- 没有写复杂测试（只做了 import 验证）

### 3. 有没有潜在 bug 或技术债？
无。所有文件都是极简模板。

---

## 八、与项目核心原则的关系

### 1. 本轮是否遵守 SPEC.md？
- ✅ 没有修改 SPEC.md
- ✅ 没有引入未批准依赖（pandas/numpy/pyyaml/pytest 都是 SPEC 明确允许的）
- ✅ 没有跳到后续阶段
- ✅ 没有涉及 LLM

### 2. 本轮是否符合 rules-first 原则？
本轮是纯骨架，不涉及规则逻辑。但目录结构已为 rules_control.py 和 evidence_gate.py 预留了 control/ 子包。

### 3. 本轮是否符合 evidence-grounded 原则？
本轮是纯骨架。但已为 evidence_store、claim_builder 等预留了 evidence/ 子包。

---

## 九、给非技术 owner 的大白话总结

```
这轮我们做了什么：给项目建了 8 个"文件夹房间"，配置了项目身份证（pyproject.toml），写了 8 个小测试验证每个房间都能正常进门。
为什么要做：后续每个模块（算指标、检测异常、生成报告...）都需要有自己的房间放代码。
它接在谁后面：T000（项目文档初始化）之后。
它会被谁使用：T002（配置测试环境）和之后所有任务。
怎么证明它做对了：8 个测试全部通过，pip install 成功。
你需要理解的重点：项目现在是一个"空房子"——结构有了，但里面还没家具（业务代码）。下一步是确认测试环境完全就绪。
本版边界有没有遵守：遵守了，没有创建 analyst/、rules/、configs/ 等 M1.2+ 目录。
下一步是什么：T002 配置 Python 测试环境（确认 pytest 配置完善，确保后续每个模块都能独立测试）。
```

---

## 十、更新记录

### 1. PROGRESS.md 已更新 ✅
### 2. DECISIONS.md 无需更新（本轮无新决策）
### 3. GLOSSARY.md 无需更新（本轮无新术语）
### 4. 复盘已保存到此文件 ✅
### 5. git 状态：待 commit

---

## 十一、下一步建议

### 1. 下一个 ROADMAP 任务：T002 配置 Python 测试环境
### 2. 为什么下一步做它：T001 的 pyproject.toml 已含 pytest 基础配置，T002 需要确认测试环境完善（pytest.ini、coverage、fixtures 约定）
### 3. 下一步预计修改：pyproject.toml（可能微调）、pytest.ini（可选）
### 4. 下一步不该做：不写业务逻辑、不写新模块、不创建新子包
