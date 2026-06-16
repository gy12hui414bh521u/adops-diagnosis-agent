# T051 Session Review: Lightweight Diagnosis Log

## 1. 本轮任务是什么

实现轻量级 JSONL 诊断日志，记录 workflow/eval/demo 的诊断摘要，支持后续 review UI。

## 2. 为什么要做这个任务

T050 规划中 P1 最高优先级。当前每次 workflow 输出在进程结束后消失，没有持久化。Diagnosis Log 是最小、最低风险、最高可见度的 Track C 改进，且 unblock T052 Review UI。

## 3. 对应 SPEC / ROADMAP 哪一部分

ROADMAP T051: Lightweight Diagnosis Log。
SPEC §25 Memory: Diagnosis Log (MVP)。

## 4. 改了哪些文件

- `src/adops_agent/storage/__init__.py` (new)
- `src/adops_agent/storage/diagnosis_log.py` (new)
- `tests/test_diagnosis_log.py` (new)
- `README.md` (added Diagnosis Log section, updated test count)
- `PROGRESS.md` (updated)
- `docs/session_reviews/T051_diagnosis_log_review.md` (this file)

## 5. 核心设计

### Allowlisted fields only

sanitized record 只包含：
- workflow_id
- timestamp
- selected_runbook
- evidence_status
- safe_action_ids (提取自 safe_actions list)
- report_valid (提取自 report_verifier_result.valid)
- fallback_used（如输入中存在）
- llm_report_used（如输入中存在）
- case_id（如输入中存在）
- data_tier（如输入中存在）

### Forbidden fields never saved

true_conversions, scenario_id, injection_window, acceptable_outputs, primary_hidden_driver, ground_truth 永远不会出现在保存结果中。

### 构造式而非递归 strip

sanitize_record 从输入 result 中读取允许字段，构造新 dict。不采用"递归 strip 后保存原对象"的做法。

### 可注入 timestamp

save(result, path=..., timestamp="2026-06-16T12:00:00+00:00") 支持固定 timestamp。不注入时使用 UTC now。测试可以验证 deterministic output。

### 确定性 workflow_id

如果 result 已有 workflow_id 则直接使用。没有时从 timestamp + selected_runbook + evidence_status 派生 SHA-256 hash 前 16 字符。不使用 random UUID。

### JSONL 格式

每行一个 JSON 对象，json.dumps(sort_keys=True, ensure_ascii=False)。append-only，不覆盖。

### load 语义

- 返回文件顺序（oldest first）
- limit=N 返回最近 N 条记录，保持 oldest-first 顺序
- limit=0 返回 []
- missing/empty 文件返回 []
- malformed JSONL 行抛出 ValueError
- blank lines 被跳过

### 不自动接入 workflow

T051 只提供显式 save/load API。workflow 不自动写日志。

## 6. 测试覆盖

31 focused tests:
- TestSanitizeRecord (13 tests): allowlisted fields, forbidden metadata stripping, optional fields, workflow_id derivation, report_valid extraction, safe_action_ids extraction, deterministic output
- TestSaveAndLoad (14 tests): save/load round-trip, append, missing file, empty file, limit, limit=0, limit>count, malformed JSONL, non-object JSONL, blank lines, parent directory creation, sorted keys, negative limit error
- TestNoHiddenMetadataInSavedOutput (2 tests): forbidden fields not in loaded records, forbidden fields not in file text
- TestNoExternalDependencies (2 tests): no database imports, no network imports

## 7. 没有修改的内容

- 没有 workflow.py 修改
- 没有 tools / runbooks / analyst / rules / configs 修改
- 没有 Postgres / SQLite / RAG / case memory inference
- 没有 SPEC.md / DECISIONS.md 修改
- 没有自动接入 workflow

## 8. 怎么测试

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_diagnosis_log.py -v
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

## 9. 测试结果

- focused tests: 31 passed in 0.18s
- full suite: 727 passed, 6 skipped in 3.88s

## 10. owner 需要理解哪些概念

- JSONL diagnosis log 是 append-only 文本日志，不是数据库
- 只保存 allowlisted summary，不保存 full evidence/claims/report
- hidden/eval metadata (true_conversions, scenario_id, etc.) 永远不会出现在日志中
- timestamp 可注入，测试不需要依赖系统时间
- save/load 是显式调用，workflow 不会自动写日志

## 11. owner 应该能自己复述哪部分

- "Diagnosis Log 把 workflow 诊断结果摘要写成 JSONL，只保存 runbook、status、action IDs 等允许字段，永远不会写入 hidden ground truth。它是 append-only，不覆盖。T051 没有自动接入 workflow，需要显式调用 save。"

## 12. 下一步是什么

Stop and wait for owner review. Recommended next: T053 Attribution Delay Checker per Track C sequence.