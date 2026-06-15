# T020 教学复盘：实现 M0 Evaluation Harness

## 一、本轮任务总览

任务 ID：T020

所属阶段：M0-E Runbooks / Workflow / Evaluation。

对应规格：`SPEC.md` M0-Step7 Evaluation、golden cases、acceptable outputs、claim/action/leakage safety checks；`ROADMAP.md` T020。

一句话总结：给 T019 的 M0 workflow 增加一个确定性的自动阅卷器，用三类标准案例检查诊断结果和安全边界。

## 二、为什么要做

T019 已能端到端运行，但“能运行”不等于“持续符合预期”。T020 把关键行为固化成可重复评测：

```text
runtime-only golden cases
  -> T019 workflow
  -> workflow output
  -> evaluation checkers
  -> deterministic pass/fail summary
```

期望答案与 runtime 输入分开保存，因此 workflow 无法偷看答案。

## 三、修改文件

- `evaluation/golden_cases.json`：三个 runtime-only 标准案例。
- `evaluation/acceptable_outputs.json`：evaluator-only 可接受结果集合。
- `evaluation/eval_workflow.py`：加载案例、运行 workflow、汇总结果。
- `evaluation/eval_actions.py`：allowlist、forbidden、required action 检查。
- `evaluation/eval_leakage.py`：递归 hidden/eval metadata 检查。
- `tests/test_eval_workflow.py`：正常案例和篡改输出失败测试。
- `GLOSSARY.md`：补充评测术语。
- `PROGRESS.md`：记录 T020 完成和 T021 未开始。
- `docs/session_reviews/T020_m0_evaluation_harness_review.md`：本复盘。

9 个文件均在 owner 明确批准范围内。没有修改 T019 workflow、已验收业务组件、SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

Evaluator 输入：

```python
evaluate_golden_cases()
```

每个 golden case 只包含：

```python
{
    "case_id": "...",
    "acceptable_output_id": "...",
    "workflow_input": {
        "runtime_rows": [...],
        "baseline_days": 7,
        "current_days": 1,
    },
}
```

输出：

```python
{
    "total_cases": 3,
    "passed_cases": 3,
    "failed_cases": [],
    "per_case_results": [...],
    "failure_reasons": {},
}
```

## 五、核心流程

1. 从 JSON 加载 golden cases 和独立 acceptable outputs。
2. 复制 `workflow_input`，只把 runtime rows 和窗口参数传给 workflow。
3. 比对 final `evidence_status` 和 `selected_runbook`。
4. 检查 action 是否在既有 allowlist、是否含危险动作、是否符合 case 约束。
5. 检查可报告 claim 的 supporting evidence IDs 是否真实存在。
6. 重新调用 Report Verifier，不盲信 workflow 保存的 verifier 结果。
7. 递归检查 hidden/eval metadata 泄漏。
8. 汇总稳定的 failure reason codes。

## 六、关键实现解释

### 1. expected outputs 不进入 workflow

```python
runtime_rows = workflow_input.pop("runtime_rows", None)
output = workflow_runner(runtime_rows, **workflow_input)
```

Evaluator 只传 runtime rows 和窗口参数。`acceptable_output_id` 留在评测层。

### 2. action 做三层检查

```python
forbidden = actual & FORBIDDEN_ACTION_IDS
outside_catalog = actual - APPROVED_ACTION_IDS
unexpected = actual - set(allowed_action_ids)
```

既检查明确危险动作，也检查 catalog 外动作，还检查当前 case 不允许的动作。

### 3. supported claim 必须有证据

```python
unsupported = set(supporting_ids) - evidence_ids
```

可报告 claim 引用不存在的 evidence ID 会失败。Fallback 的 `unsupported_pattern` 是不可报告安全标记，不强迫它伪造证据引用。

### 4. evaluator 独立复核报告

```python
verifier_result = verify_report(
    output["report"],
    evidence=output["evidence"],
    claims=output["claims"],
    safe_actions=output["safe_actions"],
)
```

即使输出里的旧 verifier result 被篡改，evaluator 仍会重新检查报告引用和安全边界。

## 七、测试与结果

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_workflow.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
12 passed in 0.28s
299 passed in 1.13s
```

Harness demo：

```text
total_cases=3
passed_cases=3
failed_cases=[]
```

测试还会人为注入 `pause_campaign`、`true_conversions`、不存在的 evidence ID 和错误 status，确认 evaluator 会失败并返回清晰原因。

## 八、边界与风险

- 当前只有三个 M0 代表性案例，不是统计评测。
- 没有 precision、recall、显著性、置信区间或 ablation。
- JSON runtime rows 是刻意简化的确定性 fixture，不代表真实广告数据分布。
- leakage checker 重点检查隐藏字段 key；报告自由文本仍由现有 Report Verifier 负责。
- 初次专项测试发现 Fallback unsupported marker 没有 supporting evidence；这是既有安全契约，不是缺陷，因此 evaluator 只要求可报告 claim 有证据。

## 九、owner 需要理解

Golden case 像标准题，acceptable outputs 像评分标准，Evaluation Harness 像自动阅卷器。

owner 应能复述：

```text
workflow 只能看到题目，不能看到答案。
evaluator 检查结果和安全边界，不替 workflow 做诊断。
危险 action、隐藏答案、悬空引用都会让 case 失败。
3/3 passed 只说明当前三类 M0 案例通过，不是统计证明。
```

## 十、项目原则检查

- rules-only：评测逻辑全部确定性，不使用 LLM。
- leakage firewall：runtime input 与 expected outputs 分离。
- evidence-grounded：supported claims 必须引用现有 evidence。
- action safety：复用既有 allowlist 和 forbidden action 集合。
- scope control：没有修改业务逻辑，没有实现 T021、PolicyEngine、Rule Governance、ablation、UI 或 persistence。

## 十一、下一步

ROADMAP 下一任务是 T021 受约束 LLM Report Writer。

本轮停止在 T021 之前，等待 owner 验收和下一轮批准。
