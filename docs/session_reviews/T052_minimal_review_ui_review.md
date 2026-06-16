# T052 Session Review: Minimal Read-only Review UI Preview

## 1. 本轮任务是什么

做一个最小只读 static HTML preview，展示 diagnosis log 和 demo summary 结果，不执行 action，不接 API。

## 2. 为什么要做这个任务

ROADMAP T052。当前 demo 输出只有 terminal text。Static HTML preview 让面试官和非技术人员不用 Python 就能看结果。不引入 Streamlit / Flask / Jinja2，只用 stdlib。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T052: Minimal Review UI。
SECOND_STAGE_PLAN §2.2: Review UI — high resume/demo value, must be strictly read-only。

## 4. 改了哪些文件

- `src/adops_agent/ui/__init__.py` (new, empty package init)
- `src/adops_agent/ui/review_html.py` (new, generate_review_html)
- `src/adops_agent/ui/__main__.py` (new, CLI entrypoint)
- `tests/test_review_html.py` (new, 24 tests)
- `GLOSSARY.md` (added review preview, allowlisted display fields)
- `README.md` (updated test count, added preview line)
- `PROGRESS.md` (updated)

## 5. 核心设计

### generate_review_html()

输入：
- `diagnosis_log_path`: 可选，T051 JSONL 文件路径
- `demo_summary`: 可选，demo summary dict（来自 build_demo_summary）
- `title`: 可选，页面标题
- `generated_at`: 可选，注入 ISO timestamp（测试用固定值确保 deterministic）

输出：完整 HTML 字符串（内嵌 CSS，无外部依赖，无 JS）

### Allowlisted display fields

只展示：case_id, workflow_id, selected_runbook, evidence_status, safe_action_ids, report_valid, llm_report_used, fallback_used, timestamp

不得展示：true_conversions, scenario_id, injection_window, hidden_ground_truth, ground_truth, acceptable_outputs, primary_hidden_driver, full evidence payload, full claims payload, full report text, API key/provider metadata

### CLI

```powershell
python -m adops_agent.ui
python -m adops_agent.ui --log path/to/diagnosis.jsonl
python -m adops_agent.ui --output custom.html --title "My Title"
```

默认使用 deterministic demo summary，不调用 API/LLM。

### 关键约束

1. 只读：不执行 action，不修改任何状态
2. 只展示白名单字段，hidden/eval metadata 一概不渲染
3. HTML 转义用 stdlib html.escape，XSS-like value 不会原样出现在 HTML 中
4. Deterministic：same input + same generated_at → same HTML
5. 无新依赖：只用 stdlib（html, json, datetime, pathlib）
6. 不提交生成的 HTML artifact
7. 默认不启用 LLM/API 调用

### 不修改的内容

- 不修改 workflow.py, EvidenceGate, tools, runbooks, rules, configs, SPEC.md, DECISIONS.md
- 不修改 baseline.py, seasonal_baseline.py, attribution_delay_checker.py
- 不接真实 API / LLM
- 不做 action_log / action_review
- 不做 filters / search / pagination / 交互

## 6. 测试覆盖

24 focused tests:
- TestGenerateReviewHTML (14 tests): returns HTML, contains disclaimer, demo summary, diagnosis log, both inputs, empty/missing log, no input state, hidden metadata not in HTML, XSS escaping, deterministic, custom title, allowlisted fields, forbidden display fields
- TestEscapeValue (5 tests): string escaping, bool yes/no, int/float, list escaping, None not in sanitized
- TestCLI (3 tests): writes HTML file, log path, title
- TestNoExternalDependencies (2 tests): no streamlit/flask/django/jinja, no network imports

## 7. 没有修改的内容

- 不修改 baseline.py, workflow.py, EvidenceGate
- 不修改 tools / runbooks / analyst / rules / configs
- 不修改 SPEC.md / DECISIONS.md

## 8. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_review_html.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --output review_preview.html
```

## 9. 测试结果

- focused tests: 24 passed in 0.45s
- full suite: 818 passed, 6 skipped in 5.29s
- CLI smoke: generates HTML file successfully

## 10. owner 需要理解哪些概念

- **Review preview** 是 static HTML 文件，不启动服务器，不执行 action，不接 API
- **Allowlisted display fields** 是白名单：只展示 9 个字段，hidden/eval metadata 一概不渲染
- **html.escape** 确保用户数据不会 XSS
- **generated_at** 注入参数确保测试 deterministic，CLI 默认用当前时间
- **python -m adops_agent.ui** 是 CLI 入口，不要写成 python -m adops_agent.review_ui

## 11. owner 应该能自己复述哪部分

- "Review preview 是只读 static HTML 页面，用浏览器直接打开就能看 diagnosis 结果和 demo summary。不启动服务器，不执行 action，不接 API。只展示白名单字段。不提交生成的 HTML artifact。"

## 12. 下一步是什么

Stop and wait for owner review. Recommended next: T055 (Public Dataset Samples) per Track C sequence.