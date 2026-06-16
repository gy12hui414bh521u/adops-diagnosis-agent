# T040 Session Review: CLI Demo Entrypoint

---

## 一、本轮任务总览

### 1. 本轮任务 ID

T040

### 2. 本轮任务标题

CLI Demo Entrypoint

### 3. 本轮任务属于哪个阶段

Track A — Project Closeout / Demo Polish

### 4. 本轮任务对应 SPEC.md 哪一节

不直接对应 SPEC 功能章节。对应 ROADMAP.md T040 任务定义。

### 5. 本轮任务对应 ROADMAP.md 哪个任务

ROADMAP.md T040 CLI Demo Entrypoint

### 6. 本轮任务一句话总结

这轮新增了 `python -m adops_agent.demo` 命令，替代很长的 PowerShell one-liner，方便展示 golden case 诊断结果。

---

## 二、为什么要做这个任务

### 1. 它解决什么问题？

之前展示项目需要手写一长段 Python one-liner 来调用 evaluate_golden_cases 并 pprint。面试或 demo 时这容易打字错误且不方便控制输出粒度。

### 2. 如果不做这个任务，后面的模块会缺什么？

缺少一个简单命令让面试官或 demo 观众快速看到每个 golden case 的 runbook、status、action 和 report_valid 结果。

### 3. 它在整个数据流里的位置是什么？

```text
golden_cases.json → load_golden_cases() → run_m0_workflow() → per-case detail
                                       → evaluate_golden_cases() → pass/fail summary
                                       → format_demo_summary() → printed output
```

CLI 只是展示入口，不新增诊断逻辑。

### 4. 它属于本版新增能力吗？

否。这是项目收尾的 demo 便利入口，不新增诊断、规则或 LLM 能力。

---

## 三、本轮到底改了哪些文件

### 1. 新增文件

- `src/adops_agent/demo.py`：CLI demo entrypoint，包含 build_demo_summary、format_demo_summary、main 三个函数
- `tests/test_demo_entrypoint.py`：16 个 focused tests

### 2. 修改文件

- `README.md`：将 evaluation harness one-liner 替换为 demo command，新增 --verbose 说明，更新 test count 为 654，更新 CLI 说明
- `docs/DEMO_GUIDE.md`：新增 demo commands section，更新 test count，更新 demo 定位描述
- `PROGRESS.md`：新增 T040 条目

### 3. 没有改、也不应该改的文件

- 没有修改 src/adops_agent/workflow.py（demo.py 只调用现有函数，不改变诊断逻辑）
- 没有修改 tools / runbooks / analyst / rules / configs
- 没有修改 SPEC.md 或 DECISIONS.md
- 没有新增依赖（只用 argparse 标准库）

### 4. 是否超过 5 个文件？

是，6 个文件。理由：CLI 入口 + 对应测试 + README + DEMO_GUIDE + PROGRESS + session review。owner 已批准该范围。

---

## 四、代码层面的解释

### 1. 这个模块的输入是什么？

build_demo_summary() 没有用户输入参数（verbose 是布尔选项）。
它内部调用 load_golden_cases() 读取 golden_cases.json 的 runtime-visible input，然后调用 run_m0_workflow() 得到 per-case 输出。
同时调用 evaluate_golden_cases() 得到 pass/fail summary。

### 2. 这个模块的输出是什么？

- 非详细模式：per-case dict 包含 case_id, selected_runbook, evidence_status, safe_action_ids, report_valid
- 详细模式：额外包含 evidence, claims, safe_actions detail, workflow_trace
- evaluation summary 包含 total_cases, passed_cases, failed_cases
- 详细模式 evaluation 包含完整 per_case_results 和 failure_reasons
- main() 返回 exit code 0（成功）或 1（异常）

### 3. 核心代码流程是什么？

1. main() 解析 --verbose 参数
2. build_demo_summary(verbose) 被 main() 调用
3. build_demo_summary() 调用 load_golden_cases() 读取测试用例
4. 对每个 case：deepcopy workflow_input → pop runtime_rows → 调用 run_m0_workflow() → 提取 per-case detail
5. 调用 evaluate_golden_cases() 得到 pass/fail summary
6. 返回结构化 dict（per_case + evaluation）
7. main() 调用 format_demo_summary() 格式化为可读文本
8. main() 打印文本并返回 0

### 4. 本轮最关键的 3 段代码是什么？

```python
# build_demo_summary 结构
for case in cases:
    workflow_input = deepcopy(case["workflow_input"])
    runtime_rows = workflow_input.pop("runtime_rows")
    output = run_m0_workflow(runtime_rows, **workflow_input)
    # extract selected fields, no hidden metadata
```

解释：每个 case 只用 runtime-visible input 调用 workflow，acceptable_outputs 和 ground truth 不传入 workflow。

```python
# verbose vs non-verbose
if verbose:
    detail = {"case_id": ..., "selected_runbook": ..., "evidence_status": ...,
              "evidence": ..., "claims": ..., "safe_actions": ..., ...}
else:
    detail = {"case_id": ..., "selected_runbook": ..., "evidence_status": ...,
              "safe_action_ids": [...], "report_valid": ...}
```

解释：非详细模式只展示面试最容易解释的 5 个字段；详细模式展示完整诊断路径。

```python
# main() 使用 argparse 只接受 --verbose
parser = ArgumentParser(prog="adops_agent.demo", ...)
parser.add_argument("--verbose", action="store_true", default=False, ...)
args = parser.parse_args(argv)
```

解释：只使用 Python 标准库，不新增依赖。

### 5. 我需要掌握哪些 Python / 工程知识？

- `python -m module` 如何执行 `__main__` 或 `if __name__ == "__main__"` 块
- argparse 的基本用法
- deepcopy 的意义：不影响 golden_cases 原始数据
- 如何从 workflow 输出提取关键字段而不泄露 hidden metadata

### 6. 哪些代码我应该尝试自己手写？

- 写一个只有 build_demo_summary(verbose=False) 的版本，只包含 case_id 和 evidence_status
- 给它加一个 format_demo_summary() 把 dict 变成可读文本

---

## 五、专项检查

不适用（不是 Rule Governance、LLM Analyst、NL Intent Parser、或 M2 ablation 任务）。

---

## 六、测试与验证

### 1. 本轮运行了哪些测试命令？

```bash
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_demo_entrypoint.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose
```

### 2. 测试输出是什么？

- focused：16 passed in 1.13s
- full suite：654 passed in 4.05s
- demo smoke：3/3 golden cases passed, summary printed
- demo verbose：full evidence/claims/trace per case printed

### 3. 每个测试在验证什么？

- test_build_demo_summary_returns_expected_keys：summary dict 包含必要顶层键
- test_build_demo_summary_all_golden_cases_passed：3 个 golden case 全部通过
- test_build_demo_summary_per_case_summary_fields：每个 case 包含 5 个关键字段
- test_build_demo_summary_per_case_no_hidden_metadata：输出不含 hidden/eval metadata
- test_build_demo_summary_verbose_includes_extra_fields：verbose 模式包含 evidence/claims/trace
- test_build_demo_summary_verbose_evaluation_has_per_case_results：verbose evaluation 包含 full detail
- test_build_demo_summary_evaluation_summary_only_when_not_verbose：非 verbose 只含摘要
- test_build_demo_summary_deterministic：两次运行输出一致
- test_build_demo_summary_no_real_api_or_llm_calls：成功运行即证明无 API 依赖
- test_format_demo_summary_returns_string：format 输出是字符串
- test_format_demo_summary_contains_all_case_ids：文本包含所有 case_id
- test_format_demo_summary_verbose_contains_evidence：verbose 文本包含 evidence
- test_main_returns_zero_on_success：main([]) 返回 0
- test_main_verbose_returns_zero_on_success：main(["--verbose"]) 返回 0
- test_main_no_real_api_or_llm_dependency：main 调用成功即证明无依赖
- test_format_demo_summary_mentions_no_real_api：文本包含"No real API calls"

### 4. 有没有手动运行 demo？

有。`python -m adops_agent.demo` 输出 3/3 passed，`--verbose` 输出完整 evidence/claims/trace。

### 5. 我作为 owner 应该如何自己验证？

```powershell
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_demo_entrypoint.py -v
```

---

## 七、边界情况和风险

### 1. 本轮处理了哪些边界情况？

- per-case 输出不含 hidden/eval metadata（test 验证）
- 非详细模式只含摘要级 evaluation（test 验证）
- main() 异常时返回 exit code 1 并打印错误信息到 stderr

### 2. 本轮没有处理哪些情况？为什么？

- 没有处理 CLI 参数解析错误之外的异常（argparse 自带 --help）
- 没有处理远程 API 或数据库连接（项目没有这些）
- 没有实现交互式 REPL 或 Streamlit UI（不在 ROADMAP 范围）

### 3. 有没有潜在 bug 或技术债？

无已知 bug。demo.py 只调用已有函数，不引入新逻辑。

### 4. 这些风险是否已经记录？

不需要。本轮没有新决策或风险。

---

## 八、与项目核心原则的关系

### 1. 本轮是否遵守 SPEC.md？

- 没有修改 SPEC.md
- 没有引入未批准依赖
- 没有跳到后续阶段
- 没有把 LLM 放到不该放的位置
- 没有让 runtime 读取 ground truth

### 2. 本轮是否符合 rules-first 原则？

demo.py 只是展示入口，不改变诊断逻辑。所有诊断结论来自现有 rules-only workflow。

### 3. 本轮是否符合 evidence-grounded 原则？

demo.py 展示的 evidence_status、safe_action_ids 等均来自 workflow 输出，不伪造。

### 4. 范围控制检查

- 没有做 M1.2+ / M1.5+ / M2 代码内容
- 没有让 demo.py 成为 workflow 的依赖
- 没有接真实 LLM / API

---

## 九、给非技术 owner 的大白话总结

```text
这轮我们做了什么：加了一个简单的命令 python -m adops_agent.demo，一键展示三个 golden case 的诊断结果
为什么要做：之前展示项目需要手写一长段 Python 命令，容易打错；现在一行命令就能看到 runbook、status、action 和 report 是否通过
它接在谁后面：接在 T039 resume positioning 之后，用已有的 workflow 和 evaluation 函数
它会被谁使用：owner 在面试或 demo 时直接运行
怎么证明它做对了：运行 python -m adops_agent.demo 看到 3/3 passed，运行 --verbose 看到完整诊断路径，654 个测试全部通过
你需要理解的重点：demo 命令只是展示，不改变任何诊断逻辑；--verbose 可以看完整 evidence 和 claims；输出保证不含 hidden metadata
本版 边界有没有遵守：遵守了，没改 workflow，没加 LLM，没接 API
下一步是什么：T041 Final Repo Hygiene / Acceptance Packet（需要 owner 批准）
```

---

## 十、更新记录

### 1. PROGRESS.md 是否已更新？

是。新增 T040 条目，更新当前任务状态。

### 2. DECISIONS.md 是否需要更新？

否。本轮没有新决策。

### 3. GLOSSARY.md 是否需要更新？

否。本轮没有新增术语。

### 4. 是否保存复盘到 docs/session_reviews/？

是。文件路径：docs/session_reviews/T040_cli_demo_entrypoint_review.md

### 5. git 状态

待确认。

### 6. git commit

待提交：`T040: CLI demo entrypoint`

---

## 十一、下一步建议

### 1. 下一个 ROADMAP 任务是什么？

T041 — Final Repo Hygiene / Acceptance Packet

### 2. 为什么下一步做它？

项目代码和文档基本完成，需要做最终交付包检查：测试、git status、文档入口、demo 命令验证、边界声明。

### 3. 下一步预计会修改哪些文件？

- docs/FINAL_ACCEPTANCE_PACKET.md（新增）
- README.md（可能更新）
- PROGRESS.md（更新）
- docs/session_reviews/T041_xxx_review.md（新增）

### 4. 下一步本轮不应该做什么？

- 不修改 SPEC.md
- 不新增功能代码
- 不接真实 LLM / API
- 不实现评审 UI、数据库或持久化