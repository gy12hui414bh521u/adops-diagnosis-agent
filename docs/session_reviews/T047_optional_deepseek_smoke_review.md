# T047 Session Review: Optional DeepSeek Smoke Test, Skipped by Default

## 1. 本轮任务是什么

Add optional DeepSeek real-provider smoke tests that are skipped by default and require dual opt-in (DEEPSEEK_API_KEY + ADOPS_RUN_REAL_LLM_SMOKE=1) to run.

## 2. 为什么要做这个任务

现有 DeepSeek adapter 只有 mock 测试。需要一个明确的、默认跳过的 smoke test 证明真实 provider call 能进入 T021 controlled path，同时保证默认 full suite 不联网、不扣费。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T047: Optional DeepSeek Smoke Test, Skipped by Default。

## 4. 改了哪些文件

- `tests/test_deepseek_adapter_optional.py` (new)
- `README.md` (added smoke test section, updated test count)
- `docs/DEMO_GUIDE.md` (added smoke test section, updated milestone result)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T047_optional_deepseek_smoke_review.md` (this file)

## 5. 每个文件的作用

- `test_deepseek_adapter_optional.py`: 9 tests total — 6 real-call tests (skipped without dual env vars) + 3 default-skip verification tests
- `README.md`: Added Optional Real Provider Smoke Tests section with dual-env-var command
- `DEMO_GUIDE.md`: Added smoke test section, updated milestone result from 666 to 696 passed / 6 skipped

## 6. 双重 opt-in 机制

- `DEEPSEEK_API_KEY`: 真实 provider API key
- `ADOPS_RUN_REAL_LLM_SMOKE=1`: 显式 opt-in flag

缺少任一条件，TestRealDeepSeekSmoke 的所有 test 都 skip，skip reason 包含两个变量名。

默认 full suite 运行时不会发任何真实网络请求。

## 7. real-call smoke test 验证什么

1. adapter 能发出一次真实 provider call 并返回非空字符串
2. 真实 call 结果能进入 T021 controlled path (schema validation, Report Verifier, bounded retry, deterministic fallback)
3. adapter 失败能报告清晰的 DeepSeekAdapterError
4. prompt 不含 hidden metadata (true_conversions, ground_truth, scenario_id, injection_window)
5. 真实 provider output 不改变 diagnosis fields (evidence_status, confirmed_root_cause, scenario_id)
6. 真实 call 进入 T021 path后 report 的 fallback_used / report_type 正确

## 8. smoke test 不验证什么

- 不验证 LLM 回答质量
- 不验证 LLM 提升诊断质量
- 不验证 LLM 有业务效果
- 不是 ablation 证据

## 9. default-skip 验证

- `test_skip_condition_defaults_to_skip_without_env_vars`: 在默认环境下 _REAL_LLM_SMOKE 为 False
- `test_skip_reason_mentions_both_required_vars`: skip reason 明确包含两个必要变量名
- `test_this_module_does_not_import_network_or_dotenv`: AST 分析确认本模块没有直接 import requests/httpx/dotenv/urllib3/socket

## 10. 怎么测试

```powershell
# 默认环境（无 env var）— 6 skipped, 3 passed
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v

# 全量 suite — 696 passed, 6 skipped
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

真实 provider smoke 只有 owner 另行提供 API key 并明确批准时才执行。

## 11. 测试结果

- Focused: 6 skipped, 3 passed in 0.10s
- Full suite: 696 passed, 6 skipped in 3.95s

## 12. 关键边界

- 默认 smoke test 都 skip，不发真实网络请求
- 真实 call 需要 DEEPSEEK_API_KEY + ADOPS_RUN_REAL_LLM_SMOKE=1 双重 opt-in
- 真实 call 只是 transport / controlled-path 检查，不是 ablation 证据
- 没有修改 src/adops_agent/
- 没有修改 tests/test_deepseek_adapter.py
- 没有把 DeepSeek 接入诊断主线

## 13. owner 需要理解哪些概念

- 双重 opt-in：只有同时设置 DEEPSEEK_API_KEY 和 ADOPS_RUN_REAL_LLM_SMOKE=1 才会跑真实 provider call
- 默认 full suite 不会联网扣费
- smoke test 不验证 LLM 质量，只验证 transport 和 controlled path

## 14. 下一步是什么

Stop and wait for owner review. Track B 推荐序列 T044-T047 已完成。