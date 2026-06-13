# T002 教学复盘：配置 Python 测试环境

> 日期：2026-06-13
> 任务：T002 — 配置 Python 测试环境
> 阶段：M0-A 项目骨架与基础设施

---

## 一、本轮任务总览

### 1. 本轮任务 ID
T002

### 2. 本轮任务标题
配置 Python 测试环境

### 3. 本轮任务属于哪个阶段
M0 — Rules-only Core MVP（M0-A：项目骨架与基础设施）

### 4. 本轮任务对应 SPEC.md 哪一节
- SPEC.md §8.1 M0 验收（"pytest + golden cases" 是 M0 的验收基础设施）

### 5. 本轮任务对应 ROADMAP.md 哪个任务
ROADMAP.md T002 配置 Python 测试环境

### 6. 本轮任务一句话总结
这轮没有写新代码，而是检查了 T001 搭好的 pytest 配置是否已经够用——结论是够用，不需要改。重点放在了让 owner 理解 pytest 是什么、为什么它是 AI 开发的质量防线。

---

## 二、为什么要做这个任务

### 1. 它解决什么问题？
T001 的 pytest 配置是"顺手写上的"。T002 的目的是专门检查一次：配置有没有缺东西？自动发现测试是否真的生效？owner 是否理解这套机制？如果没有 T002，后续模块写好了也不知道怎么测、测了也不知道怎么看结果。

### 2. 如果不做这个任务，后面的模块会缺什么？
- owner 不理解 pytest 的作用 → 无法判断 AI 写的测试是不是在糊弄
- 不确定自动发现是否生效 → 每个测试都要手动指定文件名，容易漏测
- 没有术语记录 → 后续复盘时 owner 看到 pytest 相关词会不懂

### 3. 它在整个数据流里的位置是什么？
T002 不在诊断数据流里。它是开发工具链的底座——所有后续模块（T003-T020）写完都要靠 pytest 验证。

### 4. 它属于 本版新增能力吗？
否。属于原 M0 主线。没有涉及 Rule Governance、LLM Analyst 等 本版新增内容。

---

## 三、本轮到底改了哪些文件

### 1. 新增文件
- `docs/session_reviews/T002_configure_pytest_review.md`（本文件）

### 2. 修改文件
- `GLOSSARY.md`：新增 4 个术语（pytest、smoke test、test discovery、import test）
- `PROGRESS.md`：更新当前状态、已完成任务、当前任务、最近记录、复盘状态

### 3. 没有改、也不该改的文件
- `pyproject.toml`：现有配置已满足 T002，无需修改
- `pytest.ini`：不需要，pyproject.toml 已有等效配置
- `tests/test_imports.py`：现有 8 个测试全部通过，无需修改
- 没有修改 SPEC.md / CLAUDE.md / DECISIONS.md

### 4. 是否超过 5 个文件？
否。只修改了 2 个已有文件 + 新增 1 个复盘文件。

---

## 四、代码层面的解释

本轮没有写新代码。重点是验证和理解已有配置。

### pyproject.toml 中 pytest 配置详解

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = ["-v", "--tb=short"]
```

逐行解释：

| 配置 | 值 | 含义 |
|---|---|---|
| `testpaths` | `["tests"]` | pytest 只去 `tests/` 目录找测试，不会乱扫全项目 |
| `python_files` | `["test_*.py"]` | 只有文件名以 `test_` 开头的 .py 文件才算测试文件 |
| `python_classes` | `["Test*"]` | 只有类名以 `Test` 开头的才算测试类（当前没用类，但预留了） |
| `python_functions` | `["test_*"]` | 只有函数名以 `test_` 开头的才算测试函数 |
| `addopts` | `["-v", "--tb=short"]` | 默认加 `-v`（详细输出，显示每个测试名）和 `--tb=short`（报错时回溯短一点） |

### 为什么这些规则重要？

1. **`testpaths`**：防止 pytest 扫到 venv（my-ad-optimizer/）或其他不该碰的目录
2. **`python_files` / `python_functions`**：命名约定让所有人一眼就能认出什么是测试
3. **`-v`**：不写 `-v` 的话只显示一个点，不知道哪个测试过了哪个没过
4. **`--tb=short`**：报错时回溯太长会淹没关键信息

### 什么是"自动发现"？

当你运行 `python -m pytest`（不带文件名）时：
1. pytest 读取 pyproject.toml 中的 `testpaths = ["tests"]`
2. 进入 tests/ 目录
3. 找出所有 `test_*.py` 文件
4. 在每个文件里找出所有 `test_*` 函数
5. 逐个运行，报告结果

效果：`collected 8 items` → 自动找到了 8 个测试。

### 5. 我需要掌握哪些 Python / 工程知识？

- **pytest**：Python 的测试运行器。它的职责是找到测试、运行测试、报告结果。它不写测试，只跑测试。
- **smoke test**：最基础测试的比喻说法。电子工程里"冒烟测试"就是通电看冒不冒烟——是最低门槛的检查。
- **test discovery**：pytest 自动扫描目录找测试的能力。不需要手动列出所有测试文件。
- **import test**：只检查模块能不能被 import，不检查输出对不对。

### 6. 哪些代码我应该尝试自己手写？

1. 试着在 `tests/` 下创建一个 `test_demo.py`，写一个简单的 `test_math()` 函数（比如 assert 1+1==2），然后跑 `python -m pytest`，看自动发现是否增加到 9 个测试
2. 试着在 `tests/` 下创建一个 `demo_check.py`（故意不用 `test_` 前缀），跑 pytest 确认它被跳过
3. 修改 pyproject.toml 的 addopts，去掉 `-v`，跑 pytest 看输出变成什么样子

---

## 五、专项检查

本轮不属于 Rule Governance、LLM Analyst、NL Intent Parser、M2 ablation 中任何一项。

---

## 六、测试与验证

### 1. 本轮运行了哪些测试命令？
```bash
python -m pytest
```

### 2. 测试输出是什么？
```
============================= test session starts =============================
platform win32 -- Python 3.12.0, pytest-9.0.3, pluggy-1.6.0
rootdir: E:\project4-ad-optimizer
configfile: pyproject.toml
testpaths: tests
plugins: cov-7.1.0
collected 8 items

tests/test_imports.py::test_import_adops_agent PASSED    [ 12%]
tests/test_imports.py::test_import_data PASSED           [ 25%]
tests/test_imports.py::test_import_tools PASSED          [ 37%]
tests/test_imports.py::test_import_evidence PASSED       [ 50%]
tests/test_imports.py::test_import_control PASSED        [ 62%]
tests/test_imports.py::test_import_runbooks PASSED       [ 75%]
tests/test_imports.py::test_import_agent PASSED          [ 87%]
tests/test_imports.py::test_import_evaluation PASSED     [100%]

============================== 8 passed in 0.08s ==============================
```

### 3. 每个测试在验证什么？
和 T001 一样——8 个子包能否正常 import。本轮重点是验证 pytest 的**自动发现**能力（不加文件名就跑对所有测试），而不是新增测试。

### 4. 有没有手动运行 demo？
pytest 本身的输出就是 demo。关键验证点：不加任何文件名，pytest 自动找到并跑了全部 8 个测试。

### 5. 我作为 owner 应该如何自己验证？
```bash
cd E:\project4-ad-optimizer
my-ad-optimizer\Scripts\activate
python -m pytest
```

---

## 七、边界情况和风险

### 1. 本轮处理了哪些边界情况？
- 确认 pytest 不会误扫 venv（testpaths 限制在 tests/）
- 确认不指定文件名也能自动发现所有测试
- 确认 pyproject.toml 配置已足够，不需要 pyproject.toml + pytest.ini 双重配置

### 2. 本轮没有处理哪些情况？为什么？
- 没有创建 conftest.py（共享 fixtures）——等后续模块需要共享测试数据时再说
- 没有启用 coverage 报告——pytest-cov 已安装但未强制要求在 CI 中使用

### 3. 有没有潜在 bug 或技术债？
无。配置本身是极简且正确的。

---

## 八、与项目核心原则的关系

### 1. 本轮是否遵守 SPEC.md？
- ✅ 没有修改 SPEC.md
- ✅ 没有引入未批准依赖
- ✅ 没有跳到后续阶段

### 2. 本轮是否符合 rules-first 原则？
测试环境本身不是业务规则，但它保证了后续所有规则代码都能被验证。

### 3. 范围控制检查
- ✅ 本轮没有误做 M1.2+ / M1.5+ / M2 内容
- ✅ 没有创建 analyst/、rules/、configs/ 目录
- ✅ 没有写业务逻辑

---

## 九、给非技术 owner 的大白话总结

```
这轮我们做了什么：检查了 T001 搭好的测试环境，确认它已经够用。
为什么要做：确保后续每个模块写完后，跑一条命令就能自动检查对错。
它接在谁后面：T001（项目骨架搭好之后）。
它会被谁使用：T003 及之后所有任务——每个模块写好都要靠 pytest 验证。
怎么证明它做对了：python -m pytest → 8 passed in 0.08s，且不需要手动指定文件名。
你需要理解的重点：
  1. pytest 就是自动对答案的工具——你不需要一行行看代码
  2. python -m pytest 一条命令就能跑所有测试
  3. 绿色 PASSED 说明正确，红色 FAILED 说明有问题
  4. 后续每个任务结束后你都会看到这个输出
本版边界有没有遵守：遵守了。
下一步是什么：T003 定义 daily_ad_metrics schema——给广告数据表定义字段结构。
```

---

## 十、更新记录

### 1. PROGRESS.md 已更新 ✅
### 2. DECISIONS.md 无需更新（本轮无新决策）
### 3. GLOSSARY.md 已更新 ✅（新增 pytest / smoke test / test discovery / import test）
### 4. 复盘已保存到此文件 ✅
### 5. git 状态：待 commit

---

## 十一、下一步建议

### 1. 下一个 ROADMAP 任务：T003 定义 daily_ad_metrics schema
### 2. 为什么下一步做它：测试环境就绪后，下一步是定义项目最核心的数据结构——daily_ad_metrics 是一行代表什么的表，所有后续模块都围绕它工作
### 3. 下一步预计修改：src/adops_agent/data/metrics_schema.py、tests/test_metrics_schema.py
### 4. 下一步不该做：不生成数据（那是 T004）、不写工具逻辑
