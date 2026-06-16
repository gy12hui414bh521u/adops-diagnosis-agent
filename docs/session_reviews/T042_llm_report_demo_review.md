# T042 Session Review: Optional Controlled Real LLM Report Demo

## 1. 本轮任务是什么

Add an optional `--llm-report` flag to the existing CLI demo entrypoint (`demo.py`) that exercises T021's Controlled LLM Report Writer with the T023.8 DeepSeek Adapter as the LLM client callable.

## 2. 为什么要做这个任务

The demo currently only shows deterministic output. Adding `--llm-report` gives an optional, controlled way to demonstrate that T021's safety chain works end-to-end with a real provider, while keeping the default demo 100% deterministic and free of network calls or API key requirements.

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T042: Optional Controlled Real LLM Report Demo via DeepSeek Adapter.
SPEC: M1 Controlled LLM Report Writer safety boundaries — LLM cannot change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results.

## 4. 改了哪些文件

- `src/adops_agent/demo.py` — rewritten with `--llm-report` flag, `llm_client_factory` injectable parameter, `_run_llm_report_for_first_case()` helper, and `DeepSeekAdapterError` / `ValueError` handling
- `tests/test_demo_entrypoint.py` — rewritten with 13 tests covering all LLM report paths (success, failure, bad schema, no workflow field modification, no hidden metadata, format with/without LLM report, main() warning, default never calls provider)
- `docs/DEMO_GUIDE.md` — added `--llm-report` section, updated test count
- `README.md` — added `--llm-report` command, updated test count
- `PROGRESS.md` — added T042 entry

## 5. 每个文件的作用

- `demo.py`: CLI entrypoint that runs golden cases and produces structured demo summary. New code adds `--llm-report` flag that optionally runs T021's controlled LLM report for the first golden case.
- `test_demo_entrypoint.py`: Tests for all demo entrypoint functionality including T040 baseline tests and T042 LLM report tests.
- `DEMO_GUIDE.md`: Documentation for demo commands and positioning.
- `README.md`: Project overview and recommended demo path.

## 6. 核心代码流程

1. User runs `python -m adops_agent.demo --llm-report`
2. `main()` checks if `DEEPSEEK_API_KEY` is set; if not, prints warning and disables the flag
3. `build_demo_summary(llm_report=True, llm_client_factory=DeepSeekAdapter)` is called
4. For each golden case, workflow runs as usual (no LLM involvement in diagnosis)
5. If `llm_report=True`, `_run_llm_report_for_first_case()` runs T021's `write_controlled_llm_report()` with the DeepSeek adapter as `llm_client`
6. T021's safety chain: prompt → LLM call → schema validation → Report Verifier → source consistency → bounded retry → deterministic fallback if anything fails
7. Result includes `fallback_used`, `fallback_reason`, `verifier_errors`, and optionally the LLM-rendered report
8. `format_demo_summary()` prints LLM report section with safety boundary footer

## 7. 关键代码逐段解释

### `main()` — `--llm-report` without API key

```python
if args.llm_report and not os.getenv("DEEPSEEK_API_KEY"):
    print("Note: --llm-report specified but DEEPSEEK_API_KEY is not set.\n"
          "Falling back to deterministic report...", file=sys.stderr)
    args.llm_report = False
```

Default demo never reads API key, never calls provider. Without key, flag is disabled.

### `build_demo_summary()` — LLM client factory injection

```python
if llm_client_factory is not None:
    client = llm_client_factory()
else:
    client = DeepSeekAdapter()
```

Tests inject a fake client factory. Real usage creates a DeepSeek adapter from environment variables.

### `_run_llm_report_for_first_case()` — Routing to T021

```python
return write_controlled_llm_report(
    llm_client=llm_client,
    evidence=workflow_output["evidence"],
    claims=workflow_output["claims"],
    ...
)
```

This helper passes the first golden case's deterministic workflow output to T021. The LLM client is only used inside T021; demo.py does NOT manually construct prompts or call the provider.

### Fake success client in tests

```python
def _make_fake_llm_client_success():
    # Build a deterministic report, then construct a T021-schema-valid
    # LLM response dict that reuses the same field values.
    # This passes schema validation, Report Verifier, and source consistency.
    def client(prompt):
        return deepcopy(llm_report)
    return client
```

Returns a dict with `report_id=rpt_controlled_llm_v1`, `report_type=controlled_llm`, and all REPORT_FIELDS matching the deterministic report. This ensures the fake client exercises the full T021 safety chain without making real network calls.

## 8. 输入是什么

- Default: golden cases JSON + M0 workflow (no API key, no network)
- With `--llm-report` + `DEEPSEEK_API_KEY`: same golden cases, plus DeepSeek API call for first case's report rendering

## 9. 输出是什么

- Default: structured demo summary with per-case runbook, status, actions, and evaluation
- With `--llm-report`: same plus `llm_report_result` section showing `attempted`, `fallback_used`, `fallback_reason`, `verifier_errors`, and optionally the LLM-rendered report

## 10. 怎么测试

```powershell
# Focused tests
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_demo_entrypoint.py -v

# Full suite
.\my-ad-optimizer\Scripts\python.exe -m pytest

# Smoke: default (no LLM)
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo

# Smoke: --llm-report without API key (falls back gracefully)
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
```

## 11. 测试结果是什么

- Focused tests: 28 passed (16 T040 baseline + 12 T042 new)
- Full suite: 666 passed
- Default demo: 3/3 golden cases, no API calls, no LLM calls
- `--llm-report` without key: clear warning on stderr, falls back to deterministic, same output as default

## 12. 有哪些边界情况

- `--llm-report` without `DEEPSEEK_API_KEY`: flag silently disabled, warning printed to stderr
- LLM returns schema-invalid response: T021 catches it, retries, falls back to deterministic
- LLM returns schema-valid but source-inconsistent response: T021 catches it, falls back
- DeepSeek provider raises `DeepSeekAdapterError`: T021 catches as `ValueError`, retries, falls back
- LLM success: `fallback_used=False`, report shown in output
- LLM failure with verifier errors: both `fallback_reason` and `verifier_errors` populated
- LLM failure without verifier errors (e.g., immediate transport error): `fallback_reason` says "LLM call failed or returned unusable output"

## 13. owner 需要理解哪些概念

- `--llm-report` is an optional flag that routes through T021's full safety chain
- The LLM only renders a report; it never changes diagnosis, status, evidence, claims, or actions
- Default demo is 100% deterministic; no API key, network calls, or charges
- `llm_client_factory` is an injectable test seam; real usage creates `DeepSeekAdapter()`
- The fake success client in tests constructs a T021-schema-valid response by reusing deterministic report field values

## 14. owner 应该能自己复述/手写哪部分

- "The --llm-report flag lets you optionally call DeepSeek to render a report. If you don't set the API key, it just prints a warning and runs the normal demo. If the LLM output doesn't pass T021's safety checks, it falls back to the deterministic template. The LLM cannot change the diagnosis, status, evidence, claims, or actions."

## 15. 下一步是什么

Stop and wait for owner review. Recommended next: T043 Final Repo Hygiene / Acceptance Packet.