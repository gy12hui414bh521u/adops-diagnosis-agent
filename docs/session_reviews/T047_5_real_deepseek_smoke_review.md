# T047.5 Session Review: Real DeepSeek Controlled Smoke Test

## 1. 本轮任务是什么

一次性真实 DeepSeek provider call 验证，确认 T047 的 dual opt-in smoke test 确实在真实 provider 下工作。

## 2. 为什么要做这个任务

T047 创建了 dual opt-in smoke test infrastructure，但默认跳过所有 real-call tests。T047.5 的目的是一次性验证：DeepSeek adapter 能否成功调用真实 API，controlled path 是否正常，fallback 是否正常。

## 3. 对应 SPEC / ROADMAP 哪一部分

不是新 ROADMAP 任务。是 T047 的补充验证。

## 4. 执行了什么命令

```powershell
# Step 1: Set environment variables (from .env file, not pasting key)
$env:DEEPSEEK_API_KEY = (Get-Content .env | ...)
$env:ADOPS_RUN_REAL_LLM_SMOKE = "1"

# Step 2: Run real smoke tests
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v
# Result: 9 passed in 70.34s

# Step 3: Run demo with --llm-report
.\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report
# Result: 3/3 golden cases passed, LLM report rendered, Fallback used: False

# Step 4: Clear environment variables
Remove-Item Env:DEEPSEEK_API_KEY
Remove-Item Env:ADOPS_RUN_REAL_LLM_SMOKE

# Step 5: Verify default skip behavior
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v
# Result: 3 passed, 6 skipped (default behavior confirmed)

# Step 6: Verify full suite without credentials
.\my-ad-optimizer\Scripts\python.exe -m pytest
# Result: 839 passed, 6 skipped

# Step 7: Delete .env.smoke and .env files containing API key
Remove-Item .env.smoke
Remove-Item .env
```

## 5. Real smoke test 结果

### test_deepseek_adapter_optional.py (with DEEPSEEK_API_KEY + ADOPS_RUN_REAL_LLM_SMOKE=1)

| Test | Result |
|------|--------|
| test_adapter_can_make_one_real_call | PASSED |
| test_real_call_enters_t021_controlled_path | PASSED |
| test_real_call_does_not_change_diagnosis_fields | PASSED |
| test_adapter_failure_reports_clearly | PASSED |
| test_prompt_contains_no_hidden_metadata | PASSED |
| test_real_provider_output_cannot_modify_workflow_fields | PASSED |
| test_skip_condition_defaults_to_skip | PASSED |
| test_skip_reason_mentions_both_required_vars | PASSED |
| test_this_module_does_not_import_network_or_dotenv | PASSED |

Total: 9 passed in 70.34s

### demo --llm-report

- Evaluation: 3/3 golden cases passed
- LLM Report Rendering: Attempted: True, Fallback used: False
- LLM report rendered successfully through T021 safety chain
- **LLM did NOT change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results**

### Default environment (no credentials)

- 3 passed, 6 skipped (6 real-call tests skipped as expected)
- Full suite: 839 passed, 6 skipped

## 6. 关键确认

- DeepSeek adapter 能成功调用真实 API
- T021 controlled safety chain 正常工作
- Fallback worked when provider returns invalid content (test_adapter_failure_reports_clearly)
- LLM did NOT modify diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results
- Prompt contained no hidden metadata (true_conversions, ground_truth, scenario_id, injection_window)
- Provider output cannot modify workflow fields (evidence_status, confirmed_root_cause, scenario_id)
- Default environment correctly skips real-call tests
- API key was NOT printed, logged, committed, or recorded in any file
- .env and .env.smoke files were deleted after testing
- No source code was modified

## 7. 这不证明什么

- Does NOT prove LLM improves diagnosis quality
- Does NOT prove real business effect
- Does NOT prove production readiness
- Only confirms transport/controlled-path works with a real provider

## 8. 清理

- DEEPSEEK_API_KEY environment variable removed
- ADOPS_RUN_REAL_LLM_SMOKE environment variable removed
- .env.smoke file deleted
- .env file deleted (contained API key, must not be committed)
- No source code changes
- No test code changes