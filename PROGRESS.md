# PROGRESS.md

> 跨窗口交接文件。任何新会话必须先读本文件，了解项目做到哪一步。
>
> 每个任务结束必须更新本文件。没有更新 PROGRESS.md，不算任务完成。

---

## 0. 当前状态摘要

```text
项目名称：AdOps Report-to-Insight Workbench (vNext)
当前权威规格：根目录 SPEC.md（vNext 版，AdOps Report-to-Insight Workbench）
当前阶段：vNext P0 — Documentation and Architecture Adoption
当前任务：T060 Dataset Source Cards with License / Usage Notes completed
当前主线：Track A/B/C 完成；T058 example gallery 完成；T059 vNext 文档采纳完成；T060 dataset source cards 完成
当前原则：不声称生产可用或真实业务提升；LLM 不进入诊断 mainline；LLM 只在 Analyzer/Generator 层使用；docs/vNext/* 仅作 staging/reference，不作执行入口；docs/archive/* 仅作历史备份，不具权威性

权威性声明（T059）：
- 根目录 SPEC.md 和根目录 ROADMAP.md 是唯一执行入口。
- docs/vNext/* 保留为原始 staging 参考，T059 之后不再作为执行依据。
- docs/archive/* 是历史备份，不具权威性。
- 旧 SPEC.md / ROADMAP.md 由 git history 保留，不在 T059 中额外归档。
```

本版 关键新增：

```text
T060：Dataset Source Cards with License / Usage Notes — 13 dataset cards 补全第一阶段推荐/license 状态；新增 license 汇总表和 fixture 创建流程；新建 data/fixtures/README.md
```

---

## 1. 必读文件状态

```text
[x] SPEC.md 已放入项目根目录，内容为 vNext Report-to-Insight Workbench 版
[x] AGENTS.md 已放入项目根目录，并作为唯一 AI / Codex 工作规则文件
[x] ROADMAP.md 已放入项目根目录，内容为 vNext P0-P7 可执行路线
[x] PROGRESS.md 已放入项目根目录
[x] DECISIONS.md 已放入项目根目录
[x] GLOSSARY.md 已放入项目根目录
[x] SESSION_REVIEW_TEMPLATE.md 已放入项目根目录
```

> 新窗口必须先读以上 7 个文件，再提出计划。

---

## 2. 已完成任务
### Session 2026-06-17 / T060

Task: Dataset Source Cards with License / Usage Notes
Status: completed; documentation-only, no code changes
Stage: vNext P0 — Documentation and Architecture Adoption

Completed:
- Updated docs/DATASET_SOURCE_CARDS.md:
  - Added "第一阶段推荐" field to all 13 dataset cards (推荐/不推荐/有条件推荐)
  - Added "License / terms" field to all 13 dataset cards (all marked "needs owner/license check before use" or user-owned data)
  - Added section 7: License 检查清单汇总表 (13 datasets with source link, license status, first-stage recommendation)
  - Added section 8: Fixture 创建流程 (9-step standard flow from public dataset to fixture placement)
- Created data/fixtures/README.md:
  - Explains purpose of data/fixtures/ directory
  - Explains difference between data/fixtures/, examples/fixtures/, and tests/fixtures/
  - Summary table of three fixture directories
  - Size limits, anonymization requirements, forbidden metadata rules
- Did NOT create any actual CSV fixtures (fixtures will be created in T063-T067)
- Did NOT download any datasets
- Did NOT modify src/, tests/, configs/, examples/, SPEC.md, ROADMAP.md, AGENTS.md, DECISIONS.md
- Did NOT modify docs/archive/* or docs/vNext/*

Changed files:
- docs/DATASET_SOURCE_CARDS.md (updated — 13 cards enhanced, 2 new sections)
- data/fixtures/README.md (new)
- PROGRESS.md (updated)
- docs/session_reviews/T060_dataset_source_cards_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped in 4.14s
- 14 "第一阶段推荐" fields confirmed across all dataset cards
- 15 "License / terms" fields confirmed across all dataset cards
- All 13 datasets have source links (verified URLs or user-owned data)
- data/fixtures/README.md exists and explains three fixture directories

Session review: docs/session_reviews/T060_dataset_source_cards_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stopped; next ROADMAP task is T061 — External Project Reference and Reuse Review

---
### Session 2026-06-17 / T059

Task: Adopt vNext SPEC / ROADMAP / Architecture Docs
Status: completed; documentation-only adoption, no code changes
Stage: vNext P0 — Documentation and Architecture Adoption

Precondition verified:
- T058 completed (commit 1e524fb)
- T058 recorded in PROGRESS.md

Completed:
- Replaced root SPEC.md with docs/vNext/SPEC.md (AdOps Report-to-Insight Workbench vNext)
- Replaced root ROADMAP.md with docs/vNext/ROADMAP.md (P0-P7 executable roadmap)
- Copied 7 vNext architecture docs to docs/:
  - docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md
  - docs/DATASET_SOURCE_CARDS.md
  - docs/EXTERNAL_REUSE_AND_INTEGRATION.md
  - docs/EVALUATION_PROTOCOL_VNEXT.md (renamed from EVALUATION_PROTOCOL.md to avoid conflict)
  - docs/DEVELOPMENT_GUARDRAILS_VNEXT.md (renamed from DEVELOPMENT_GUARDRAILS.md to avoid conflict)
  - docs/MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md
  - docs/EXAMPLE_TARGET_OUTPUTS.md
- Kept docs/vNext/* in place as staging/reference material (not execution entry)
- Did NOT modify docs/archive/* (historical backup only)
- Did NOT create new archive files (old SPEC/ROADMAP preserved by git history)
- Did NOT modify src/, tests/, configs/, examples/, AGENTS.md, README.md
- Added ADR-017 to DECISIONS.md
- Appended vNext terms to GLOSSARY.md
- Updated PROGRESS.md current state and authority statement

Authority statement:
- Root SPEC.md and root ROADMAP.md are the only execution entry after T059.
- docs/vNext/* is retained as source/staging reference only, not the execution entry.
- docs/archive/* is historical backup only and not authoritative.

Changed files:
- SPEC.md (replaced with vNext version)
- ROADMAP.md (replaced with vNext version)
- docs/ARCHITECTURE_PACKET_AND_TRIGGER_SPEC.md (new)
- docs/DATASET_SOURCE_CARDS.md (new)
- docs/EXTERNAL_REUSE_AND_INTEGRATION.md (new)
- docs/EVALUATION_PROTOCOL_VNEXT.md (new)
- docs/DEVELOPMENT_GUARDRAILS_VNEXT.md (new)
- docs/MODULE_RISKS_AND_OPTIMIZATION_GUIDE.md (new)
- docs/EXAMPLE_TARGET_OUTPUTS.md (new)
- DECISIONS.md (added ADR-017)
- GLOSSARY.md (appended vNext terms)
- PROGRESS.md (updated)
- docs/session_reviews/T059_vnext_docs_adoption_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped (no source/test changes)
- All 7 adopted docs exist and readable
- Root SPEC.md contains "AdOps Report-to-Insight Workbench vNext"
- Root ROADMAP.md contains "P0 — Documentation and Architecture Adoption"

Session review: docs/session_reviews/T059_vnext_docs_adoption_review.md
Decisions: ADR-017 added (Adopt vNext SPEC as project direction)
Glossary: vNext terms appended (SourcePacket, PerformancePacket, ReviewCase, TriggerPlan, InsightResult, ReviewPack, Adapter, Analyzer, Generator, Router, InsightOrchestratorAgent, SafeActionReviewTool, content-side signal)
Next step: stopped; next ROADMAP task is T060 — Dataset Source Cards with License / Usage Notes

---
### Session 2026-06-17 / T058

Task: Example Gallery + Human-readable Demo Walkthrough
Status: completed; 4 runnable examples, 3 walkthrough docs, README and DEMO_GUIDE updated
Stage: Post-Track-C — Usability / Example Packaging

Completed:
- Created examples/README.md with overview, quick start commands, and caveats
- Created examples/01_run_builtin_demo.py: runs all 3 golden cases, prints human-readable summary
- Created examples/02_run_single_case_with_evidence.py: walks through one case with input summary, key evidence, claims, safe actions, and plain-language explanation; --case flag selects case index
- Created examples/03_generate_html_preview.py: generates static HTML review preview; --output flag for custom path; warns not to commit generated HTML
- Created examples/04_optional_llm_report.py: explains LLM report boundary (what it can/cannot do); default deterministic mode only; no real provider call; --real-provider flag exists but disabled
- Created examples/sample_outputs/cpa_spike_walkthrough.md: CPA spike case walkthrough with input, evidence, claim, safety explanation
- Created examples/sample_outputs/tracking_risk_walkthrough.md: tracking risk case walkthrough explaining data_quality_blocked and budget protection
- Created examples/sample_outputs/fallback_low_sample_walkthrough.md: low sample case walkthrough explaining insufficient_data and safe degradation
- Updated README.md: added Quick Examples section near top with commands and links to walkthroughs
- Updated docs/DEMO_GUIDE.md: added Examples-Driven Demo Path section at top with recommended order
- Did NOT modify src/, tests/, SPEC.md, DECISIONS.md, ROADMAP.md, pyproject.toml
- Did NOT make any real provider calls
- Did NOT commit any generated HTML artifacts

Changed files:
- examples/README.md (new)
- examples/01_run_builtin_demo.py (new)
- examples/02_run_single_case_with_evidence.py (new)
- examples/03_generate_html_preview.py (new)
- examples/04_optional_llm_report.py (new)
- examples/sample_outputs/cpa_spike_walkthrough.md (new)
- examples/sample_outputs/tracking_risk_walkthrough.md (new)
- examples/sample_outputs/fallback_low_sample_walkthrough.md (new)
- README.md (updated — added Quick Examples section)
- docs/DEMO_GUIDE.md (updated — added Examples-Driven Demo Path section)
- PROGRESS.md (updated)
- docs/session_reviews/T058_example_gallery_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped in 4.21s
- .\my-ad-optimizer\Scripts\python.exe examples\01_run_builtin_demo.py: 3/3 cases passed, human-readable output
- .\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py: CPA spike case walkthrough with evidence, claims, explanation
- .\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py --case 1: tracking_risk case walkthrough
- .\my-ad-optimizer\Scripts\python.exe examples\03_generate_html_preview.py --output review_preview.html: HTML preview created and cleaned up
- .\my-ad-optimizer\Scripts\python.exe examples\04_optional_llm_report.py: boundary explanation printed, no real provider call
- git status --short: only intended files modified (README.md, DEMO_GUIDE.md) and new (examples/)

Session review: docs/session_reviews/T058_example_gallery_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stopped; awaiting owner direction for next phase

---
### Session 2026-06-16 / T057

Task: GitHub Release Pre-Check
Status: completed; release safety verification, LICENSE created, .gitignore updated
Stage: Post-Track-C — Release Pre-Check

Completed:
- Created MIT LICENSE with "Copyright (c) 2026 Yanan Wang"
- Updated .gitignore: added review_preview.html, *.key, *.pem
- Verified .gitignore now covers: my-ad-optimizer/, __pycache__/, *.egg-info/, .pytest_cache/, .env, .env.smoke, .codex/, review_preview.html, *.key, *.pem
- Ran secret scan: git grep "sk-" — 1 match in MILESTONE_REVIEW text string, not a real key
- Ran secret scan: git grep "DEEPSEEK_API_KEY" — all references are env var names/documentation, no real keys
- Ran secret scan: git grep "OPENAI_API_KEY" — no matches
- Ran secret scan: git log .env .env.smoke *.key *.pem — no matches, never committed
- Verified .env, .env.smoke, review_preview.html not on disk
- Verified full suite: 839 passed, 6 skipped
- Verified deterministic demo: 3/3 golden cases passed
- Verified HTML preview: generated successfully (2710 bytes), cleaned up
- Verified pyproject.toml: license = {text = "MIT"}, version = "0.1.0", no metadata issues found
- Did NOT modify src/, tests/, SPEC.md, DECISIONS.md, ROADMAP.md
- Did NOT run real DeepSeek provider call
- Did NOT push to GitHub
- Did NOT create git tag
- Did NOT claim production readiness

Changed files:
- LICENSE (new)
- .gitignore (updated: added review_preview.html, *.key, *.pem)
- PROGRESS.md (updated)
- docs/session_reviews/T057_github_pre_check_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped in 4.09s
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo: 3/3 golden cases passed, no API calls
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --output review_preview.html: HTML preview created (2710 bytes), cleaned up
- git grep "sk-": 1 match — documentation text, not a real key
- git grep "DEEPSEEK_API_KEY": env var names only, no real keys
- git grep "OPENAI_API_KEY": no matches
- git log .env .env.smoke *.key *.pem: no matches
- git status after changes: M .gitignore, ?? LICENSE (expected)

Session review: docs/session_reviews/T057_github_pre_check_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stopped; owner may create git tag (suggested: adops-agent-track-c-final) and push to GitHub when ready

---
### Session 2026-06-16 / T056

Task: Post-Track-C Final Review + Demo / Resume Refresh
Status: completed; documentation-only update, no source/test changes
Stage: Final Documentation / Project Packaging

Completed:
- Updated README.md: Track C capabilities, review UI command, T047.5 note, test baseline 839/6
- Updated docs/DEMO_GUIDE.md: test count, Track C demo additions, T047.5 real smoke note, what-not-to-claim updates
- Updated docs/RESUME_POSITIONING.md: 839 tests, Track C bullets (Bullets 7-8), Key Numbers table, what-not-to-claim items 9-10, can-claim items 8-9
- Updated docs/FINAL_ACCEPTANCE_PACKET.md: full rewrite with Track A/B/C task table, Track C additions, updated limitations, T047.5 verification results, post-T056 HEAD
- Created docs/POST_TRACK_C_PROJECT_REVIEW.md: project summary, completed tracks, capabilities table, demo paths, design decisions, limitations, what-not-to-claim
- Did NOT modify any source code (.py files)
- Did NOT modify any test code
- Did NOT modify SPEC.md, DECISIONS.md, or ROADMAP.md
- Did NOT run real DeepSeek provider call (T047.5 already verified)
- Did NOT claim production readiness, real business improvement, or LLM diagnosis improvement

Changed files:
- README.md (updated)
- docs/DEMO_GUIDE.md (updated)
- docs/RESUME_POSITIONING.md (updated)
- docs/FINAL_ACCEPTANCE_PACKET.md (updated)
- docs/POST_TRACK_C_PROJECT_REVIEW.md (new)
- PROGRESS.md (updated)
- docs/session_reviews/T056_post_track_c_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped in 4.57s
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo: 3/3 golden cases passed
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --output <temp>: HTML preview generated successfully
- git status: clean (no generated HTML committed)

Session review: docs/session_reviews/T056_post_track_c_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stopped; no further tasks unless owner specifies

---
### Session 2026-06-16 / T047.5

Task: Real DeepSeek Controlled Smoke Verification
Status: completed; 9/9 real smoke passed; demo --llm-report succeeded; API key cleared and not committed
Stage: Track C — Post-T047 Verification

Completed:
- Ran test_deepseek_adapter_optional.py with DEEPSEEK_API_KEY + ADOPS_RUN_REAL_LLM_SMOKE=1
- All 6 real-call tests passed (adapter call, controlled path, no diagnosis change, failure handling, no hidden metadata, no workflow field modification)
- All 3 default-skip behavior tests passed
- Ran demo --llm-report: 3/3 golden cases passed, LLM report rendered, fallback_used=False
- LLM did NOT change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results
- Cleared environment variables after testing
- Deleted .env and .env.smoke files (contained API key, must not commit)
- Verified default environment: 3 passed, 6 skipped (real-call tests correctly skipped)
- Verified full suite without credentials: 839 passed, 6 skipped
- No source code changes
- No test code changes
- No API key committed or logged

Validation:
- Real smoke: 9 passed in 70.34s
- Demo --llm-report: successful, fallback_used=False
- Default env: 3 passed, 6 skipped
- Full suite: 839 passed, 6 skipped

Session review: docs/session_reviews/T047_5_real_deepseek_smoke_review.md
Decisions: none; DECISIONS.md unchanged
This does NOT prove LLM improves diagnosis quality or business outcomes.
Next step: Track C complete; stop and wait for owner direction

---
### Session 2026-06-16 / T055

Task: More Realistic Public Dataset Samples
Status: completed; focused tests and full suite passed
Stage: Track C — Second-stage Implementation
ROADMAP: T055 More Realistic Public Dataset Samples

Completed:
- Created configs/public_dataset_etl_criteo.yaml (Criteo-style ETL mapping config)
- Created configs/public_dataset_etl_avazu.yaml (Avazu-style ETL mapping config)
- Created tests/fixtures/criteo_style_sample.csv (~15 rows, 3 campaigns, ~900 bytes)
- Created tests/fixtures/avazu_style_sample.csv (~12 rows, 3 campaigns, ~650 bytes)
- Extended tests/test_public_dataset_etl.py with 22 new tests (Criteo fixture, Avazu fixture, config validation, no-network)
- Created docs/PUBLIC_DATASET_NOTES.md explaining what fixtures are and are NOT
- All fixture data is synthetic hand-crafted, NOT real data downloads
- Campaign IDs are clearly anonymized proxies (criteo_style_proxy_001, banner_group_a)
- Avazu-style conversions/pay_price are synthetic proxy fields, NOT real Avazu benchmark semantics
- Output strictly follows runtime schema, no hidden/eval metadata leakage
- Did NOT modify public_dataset_etl.py (existing ETL module unchanged)
- Did NOT modify workflow.py, EvidenceGate, tools, runbooks, rules, configs (existing), SPEC.md, or DECISIONS.md
- Did NOT download any dataset from the internet
- Did NOT claim real data, real benchmark, production validity, or business improvement

Changed files:
- configs/public_dataset_etl_criteo.yaml (new)
- configs/public_dataset_etl_avazu.yaml (new)
- tests/fixtures/criteo_style_sample.csv (new)
- tests/fixtures/avazu_style_sample.csv (new)
- tests/test_public_dataset_etl.py (extended, 22 new tests)
- docs/PUBLIC_DATASET_NOTES.md (new)
- GLOSSARY.md (added Criteo-style/Avazu-style fixture, synthetic proxy fields)
- README.md (updated test count)
- PROGRESS.md (updated)
- docs/session_reviews/T055_public_dataset_samples_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_public_dataset_etl.py -v: 37 passed in 0.40s
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 839 passed, 6 skipped in 4.19s
- Fixture file sizes: criteo = 917 bytes, avazu = 645 bytes (both < 5 KB)

Session review: docs/session_reviews/T055_public_dataset_samples_review.md
Decisions: none; DECISIONS.md unchanged
Next step: Track C complete; stop and wait for owner direction

---
### Session 2026-06-16 / T052

Task: Minimal Read-only Review UI Preview
Status: completed; focused tests and full suite passed; CLI smoke tested
Stage: Track C — Second-stage Implementation
ROADMAP: T052 Minimal Review UI

Completed:
- Created src/adops_agent/ui/__init__.py (empty package init)
- Created src/adops_agent/ui/review_html.py with generate_review_html()
- Created src/adops_agent/ui/__main__.py with CLI entrypoint (python -m adops_agent.ui)
- Created tests/test_review_html.py (24 tests)
- generate_review_html() accepts diagnosis_log_path, demo_summary, title, generated_at
- Only allowlisted display fields shown (case_id, workflow_id, selected_runbook, evidence_status, safe_action_ids, report_valid, llm_report_used, fallback_used, timestamp)
- Hidden/eval metadata never rendered (true_conversions, scenario_id, injection_window, ground_truth, etc.)
- HTML escaping via html.escape prevents XSS
- Deterministic output with injectable generated_at parameter
- CLI: python -m adops_agent.ui [--log PATH] [--output PATH] [--title TITLE]
- Default behavior uses deterministic demo summary (no API/LLM calls)
- Disclaimer always visible: "Read-only preview. No actions executed. Not production."
- No new runtime dependencies (stdlib only: html, json, datetime, pathlib)
- Did NOT modify workflow.py, EvidenceGate, tools, runbooks, rules, configs, SPEC.md, or DECISIONS.md
- Did NOT execute any action, connect to real API, or connect to real LLM
- Did NOT submit generated HTML artifacts to git

Changed files:
- src/adops_agent/ui/__init__.py (new)
- src/adops_agent/ui/review_html.py (new)
- src/adops_agent/ui/__main__.py (new)
- tests/test_review_html.py (new)
- GLOSSARY.md (added review preview, allowlisted display fields)
- README.md (updated test count, added preview line)
- PROGRESS.md (updated)
- docs/session_reviews/T052_minimal_review_ui_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_review_html.py -v: 24 passed in 0.45s
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 818 passed, 6 skipped in 5.29s
- CLI smoke: .\my-ad-optimizer\Scripts\python.exe -m adops_agent.ui --output review_preview.html (writes HTML successfully)

Session review: docs/session_reviews/T052_minimal_review_ui_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T055 per Track C sequence

---
### Session 2026-06-16 / T054

Task: Seasonality-aware Baseline Prototype
Status: completed; focused tests and full suite passed
Stage: Track C — Second-stage Implementation
ROADMAP: T054 Seasonality-aware Baseline Prototype

Completed:
- Created src/adops_agent/data/seasonal_baseline.py implementing select_seasonal_windows()
- Weekday-aligned baseline: for each current date, finds the same weekday in preceding seasonal_weeks weeks
- Blind: only uses date field, rejects hidden/eval metadata (true_conversions, scenario_id, injection_window, ground_truth, etc.)
- No aggregation: does not compute CTR/CVR/CPA/ROAS — only selects aligned rows
- Output includes: baseline_rows, current_rows, baseline_dates, current_dates, weekday_alignments, method="seasonal_weekday", warning
- Insufficient same-weekday history: returns baseline_rows=[], warning="insufficient_same_weekday_history" — not a usable baseline
- Invalid input: raises ValueError (empty rows, missing date, invalid date, current_days<=0, seasonal_weeks<=0)
- No future rows: baseline dates are always before the latest current date
- Multiple campaigns on same date preserved
- Did NOT modify baseline.py, workflow.py, EvidenceGate, tools, runbooks, analyst, rules, configs, SPEC.md, or DECISIONS.md
- Did NOT wire seasonal baseline into workflow — it is a standalone prototype
- Did NOT claim production-level seasonality modeling or real advertising seasonality

Changed files:
- src/adops_agent/data/seasonal_baseline.py (new)
- tests/test_seasonal_baseline.py (new)
- GLOSSARY.md (added seasonal baseline, seasonal_weeks, weekday_alignments)
- README.md (updated test count)
- PROGRESS.md (updated)
- docs/session_reviews/T054_seasonal_baseline_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_seasonal_baseline.py -v: 37 passed in 0.22s
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 794 passed, 6 skipped in 4.57s

Session review: docs/session_reviews/T054_seasonal_baseline_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T052 per Track C sequence

---
### Session 2026-06-16 / T053

Task: Attribution Delay Checker Prototype
Status: completed; focused tests and full suite passed
Stage: Track C — Second-stage Implementation
ROADMAP: T053 Attribution Delay Checker Prototype

Completed:
- Created src/adops_agent/tools/attribution_delay_checker.py implementing check_attribution_delay()
- Risk levels: unlikely (no delayed-reporting pattern), possible (CVR drop with stable traffic — one explanation among many), not_assessed (data quality already flagged)
- Never outputs "likely" or "confirmed" — attribution delay is always a hypothesis, never a confirmed diagnosis
- Data quality priority: if data_quality_status is suspicious or blocked, returns not_assessed with reason to investigate data quality first
- Hidden metadata firewall: rejects true_conversions, scenario_id, injection_window, acceptable_outputs, primary_hidden_driver, ground_truth
- candidate_status is always None — checker does not set final evidence_status
- evidence_id follows ev_attribution_delay_{risk} convention (deterministic, no random UUIDs)
- 30 focused tests covering: normal pattern, CVR drop with stable traffic, data quality priority, insufficient data, hidden metadata rejection, output contract, edge cases, no external dependencies
- Did NOT modify workflow.py, EvidenceGate, tools, runbooks, analyst, rules, configs, SPEC.md, or DECISIONS.md
- Did NOT wire attribution_delay_checker into workflow — it is a standalone tool
- Did NOT claim real attribution delay conclusions or production readiness

Changed files:
- src/adops_agent/tools/attribution_delay_checker.py (new)
- tests/test_attribution_delay_checker.py (new)
- GLOSSARY.md (added attribution delay, attribution_delay_risk, delayed_reporting_pattern)
- README.md (updated test count)
- PROGRESS.md (updated)
- docs/session_reviews/T053_attribution_delay_checker_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_attribution_delay_checker.py -v: 30 passed in 0.11s
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 757 passed, 6 skipped in 4.17s

Session review: docs/session_reviews/T053_attribution_delay_checker_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T054 per Track C sequence

---
### Session 2026-06-16 / T051

Task: Lightweight Diagnosis Log
Status: completed; focused tests and full suite passed
Stage: Track C — Second-stage Implementation
ROADMAP: T051 Lightweight Diagnosis Log

Completed:
- Created src/adops_agent/storage/ package with __init__.py and diagnosis_log.py
- Implemented sanitize_record: constructs allowlisted summary from workflow result, never saves hidden/eval metadata
- Implemented save: appends sanitized JSONL entry to file, creates parent directories, does not overwrite
- Implemented load: reads JSONL records, returns oldest-first order; limit=N returns most recent N records
- JSONL lines use json.dumps(sort_keys=True) for stable, readable output
- timestamp is injectable for deterministic tests; workflow_id uses provided ID or derives deterministic hash
- load raises ValueError on malformed JSONL lines; returns [] for missing/empty files; blank lines are skipped
- 31 focused tests covering: allowlisted fields only, forbidden metadata stripping, optional fields, deterministic output, save/load round-trip, append, limit, missing/empty files, malformed JSONL, sorted keys, no external dependencies
- Did NOT wire diagnosis_log into workflow.py — save/load are called explicitly, not automatically
- Did NOT modify workflow.py, tools, runbooks, analyst, rules, configs, SPEC.md, or DECISIONS.md
- Did NOT use Postgres, SQLite, RAG, or case memory inference
- Did NOT claim production persistence or real business improvement

Changed files:
- src/adops_agent/storage/__init__.py (new)
- src/adops_agent/storage/diagnosis_log.py (new)
- tests/test_diagnosis_log.py (new)
- README.md (added Diagnosis Log section, updated test count)
- PROGRESS.md (updated)
- docs/session_reviews/T051_diagnosis_log_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_diagnosis_log.py -v: 31 passed in 0.18s
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 727 passed, 6 skipped in 3.88s

Session review: docs/session_reviews/T051_diagnosis_log_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T053 per Track C sequence

---
### Session 2026-06-16 / T050

Task: Second-stage Scope Planning
Status: completed; documentation task; no code changes
Stage: Track C — Second-stage Planning
ROADMAP: T050 Second-stage Scope Planning

Completed:
- Created docs/SECOND_STAGE_PLAN.md evaluating 10 candidate directions from SPEC and ROADMAP
- Each direction assessed for: what it does, current gap, resume/demo value, risk, estimated complexity, dependencies, recommended priority, and decision (do now / do later / defer / do not do)
- Priority conclusions: P1 T051 Diagnosis Log; P2 T053 Attribution Delay Checker + T054 Seasonality Baseline; P3 T052 Review UI; P4 T055 Public Dataset Samples; P5 Statistical significance + More runbooks; Defer action_log/action_review; Track D Postgres/LangGraph/RAG
- Updated ROADMAP.md Track C intro, T050 completion criteria, and recommended execution order
- Explicitly stated: no real ad API, no real action execution, no Postgres/ClickHouse/RAG/LangGraph in Track C, no claiming production readiness
- Did NOT modify src/, tests/, configs/, SPEC.md, DECISIONS.md
- Did NOT implement any second-stage feature
- Did NOT enter T051

Changed files:
- docs/SECOND_STAGE_PLAN.md (new)
- ROADMAP.md (updated Track C intro, T050 section, recommended execution order)
- PROGRESS.md (updated)
- docs/session_reviews/T050_second_stage_plan_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 696 passed, 6 skipped in 4.13s (no code changes)

Session review: docs/session_reviews/T050_second_stage_plan_review.md
Decisions: no new ADR needed at this time; framework choice for T052 Review UI should be proposed as ADR if/when T052 is implemented
Next step: stop and wait for owner review; recommended next is T051 per Track C sequence

---
### Session 2026-06-16 / T047

Task: Optional DeepSeek Smoke Test, Skipped by Default
Status: completed; focused tests pass (6 skipped, 3 passed); full suite 696 passed, 6 skipped
Stage: Track B — MVP Polish / Low-risk Improvements
ROADMAP: T047 Optional DeepSeek Smoke Test, Skipped by Default

Completed:
- Created tests/test_deepseek_adapter_optional.py with dual opt-in requirement: both DEEPSEEK_API_KEY and ADOPS_RUN_REAL_LLM_SMOKE=1 must be set for real provider tests to run
- 6 real-call tests in TestRealDeepSeekSmoke: test_adapter_can_make_one_real_call, test_real_call_enters_t021_controlled_path, test_real_call_does_not_change_diagnosis_fields, test_adapter_failure_reports_clearly, test_prompt_contains_no_hidden_metadata, test_real_provider_output_cannot_modify_workflow_fields
- 3 default-skip verification tests in TestSmokeTestDefaultSkipBehavior: test_skip_condition_defaults_to_skip_without_env_vars, test_skip_reason_mentions_both_required_vars, test_this_module_does_not_import_network_or_dotenv
- Without both env vars, all 6 real-call tests are skipped; default full suite never makes real network calls
- Tests verify transport/controlled-path only: not LLM quality, not diagnostic improvement, not business effect
- Updated README.md: added Optional Real Provider Smoke Tests section with dual opt-in command, cost warning, and "not ablation evidence" statement; updated test count
- Updated docs/DEMO_GUIDE.md: updated milestone result from 666 passed to 696 passed 6 skipped; added full Optional Real Provider Smoke Tests section
- Did NOT modify src/adops_agent/, existing tests/test_deepseek_adapter.py, SPEC.md, DECISIONS.md, or ROADMAP.md
- Did NOT wire DeepSeek into diagnosis mainline
- Did NOT claim real LLM improves diagnosis or business outcomes

Changed files:
- tests/test_deepseek_adapter_optional.py (new)
- README.md (added smoke test section, updated test count)
- docs/DEMO_GUIDE.md (added smoke test section, updated milestone result)
- PROGRESS.md (updated)
- docs/session_reviews/T047_optional_deepseek_smoke_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter_optional.py -v: 6 skipped, 3 passed
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 696 passed, 6 skipped in 3.95s

Session review: docs/session_reviews/T047_optional_deepseek_smoke_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; Track B complete per ROADMAP recommended sequence

---
### Session 2026-06-16 / T046

Task: Ablation Result Report
Status: completed; documentation task; no code changes
Stage: Track B — MVP Polish / Low-risk Improvements
ROADMAP: T046 Ablation Result Report

Completed:
- Created docs/ABLATION_RESULT_REPORT.md summarizing T030 and T035 ablation conclusions
- T030 section: A0 template baseline is Analyst mainline; A1 LLM-assisted wrappers completed but not in mainline; keep_A0 recommendation with 5/9 fallback rate, 4/9 accepted coverage, 3/9 wording gain proxy; A1 does not mean real LLM has no value
- T035 section: M0/M0.5/M1 three-way ablation; M1 LLM-style variant is offline/mockable; default mock yields "negative" result; perfect mock yields "neutral"; negative/neutral are valid conclusions; LLM must earn its place through ablation
- T042 section: explicitly states --llm-report demo is not ablation evidence; no real provider call has been executed in evaluation pipeline
- Added explicit "What the project does NOT claim" section
- Updated README.md with link to Ablation Result Report and corrected test count to 693
- Did NOT modify src/, tests/, SPEC.md, DECISIONS.md, ROADMAP.md
- Did NOT run new experiments or change ablation parameters
- Did NOT claim production readiness, real business improvement, or real LLM effectiveness

Changed files:
- docs/ABLATION_RESULT_REPORT.md (new)
- README.md (added link, updated test count)
- PROGRESS.md (updated)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 693 passed in 3.98s (no code changes)

Session review: docs/session_reviews/T046_ablation_result_report_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T047 per Track B sequence

---
### Session 2026-06-16 / T045

Task: Expand M2 Regression / Eval Cases
Status: completed; focused tests and full suite passed
Stage: Track B — MVP Polish / Low-risk Improvements
ROADMAP: T045 Expand Golden / Eval Cases for M2

Completed:
- Added 4 NL Intent Parser boundary regression cases in TestM2RegressionBoundaryCases: mixed-language unsupported budget request, direction-only without metric, ambiguous dual metric with time window, metric with diagnosis keyword but no direction
- Added 3 Ambiguity Explainer boundary regression cases in TestM2RegressionBoundaryCases: weak signal with only reliability items, next_check fallback to approved list when not in safe_actions, tracking_vs_segment with empty safe_actions
- Added 3 injection boundary regression cases in TestM2RegressionBoundaryCases: forbidden-field validation for tracking_hard_failure, tracking_partial_failure, and traffic_mix_shift injection types (previously only cvr_drop was covered)
- Did NOT modify golden_cases.json, acceptable_outputs.json, eval_workflow.py, or any evaluation runner
- Did NOT modify workflow.py, EvidenceGate, tools, runbooks, rules, configs, SPEC.md, or DECISIONS.md
- Did NOT wire T031-T036 into M0 workflow mainline
- Ablation/classifier/analyst eval coverage was audited and found adequate — no new cases added

Changed files:
- tests/test_intent_parser.py (added 4 regression tests)
- tests/test_ambiguity_explainer.py (added 3 regression tests)
- tests/test_injection.py (added 3 regression tests)
- PROGRESS.md (updated)
- docs/session_reviews/T045_expand_eval_cases_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_intent_parser.py: 50 passed (46 original + 4 new)
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py: 68 passed (65 original + 3 new)
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_injection.py: 23 passed (20 original + 3 new)
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 693 passed in 3.97s

Session review: docs/session_reviews/T045_expand_eval_cases_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T046 or T047 per Track B sequence

---

### Session 2026-06-16 / T044

Task: Integrate Ambiguity Explainer with Shared AnalystVerifier
Status: completed; focused tests and full suite passed
Stage: Track B — MVP Polish / Low-risk Improvements
ROADMAP: T044 Integrate Ambiguity Explainer with Shared AnalystVerifier

Completed:
- Moved verify_ambiguity_output logic from ambiguity_explainer.py to analyst_verifier.py
- New shared verify_ambiguity_output reuses _find_forbidden_field, _check_common_safety, _check_exact_fields, _available_ids, _error, _result, _non_empty_string, _string_list from analyst_verifier
- Removed duplicated _check_hidden_metadata from ambiguity_explainer.py; explain_ambiguity now uses shared _find_forbidden_field
- Added backward-compatible re-export in ambiguity_explainer.py: verify_ambiguity_output delegates to analyst_verifier.verify_ambiguity_output
- Existing test imports from ambiguity_explainer continue to work without changes
- Added 4 import-path tests verifying legacy and shared imports produce identical results
- Added 13 new tests in test_analyst_verifier.py for verify_ambiguity_output
- Did not change explain_ambiguity() output logic, AmbiguityExplainerOutput schema, recommended_status semantics, confidence semantics, next_check semantics, safe action allowlist, or evidence/action ID source rules
- Did not modify workflow.py, EvidenceGate, tools, runbooks, rules, configs, SPEC.md, or DECISIONS.md

Changed files:
- src/adops_agent/analyst/analyst_verifier.py (added AMBIGUITY constants and verify_ambiguity_output)
- src/adops_agent/analyst/ambiguity_explainer.py (removed local verifier and _check_hidden_metadata, added re-export wrapper)
- tests/test_ambiguity_explainer.py (added 4 import-path tests)
- tests/test_analyst_verifier.py (added 13 shared verifier tests)
- PROGRESS.md (updated)
- docs/session_reviews/T044_ambiguity_verifier_integration_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py: 65 passed (61 original + 4 import-path)
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_analyst_verifier.py: 27 passed (14 original + 13 new)
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 683 passed in 3.76s

Session review: docs/session_reviews/T044_ambiguity_verifier_integration_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T045 or T046 per Track B sequence

---

### Session 2026-06-16 / T043

Task: Final Repo Hygiene / Acceptance Packet
Status: completed; documentation and verification task; no code changes
Stage: Track A — Project Closeout / Acceptance
ROADMAP: T043 Final Repo Hygiene / Acceptance Packet

Completed:
- Created docs/FINAL_ACCEPTANCE_PACKET.md recording final project state
- Recorded pre-T043 HEAD commit (ae2b25b)
- Recorded test results: 666 passed in 3.55s
- Recorded default demo output: 3/3 golden cases passed, no API/LLM calls
- Recorded --llm-report no-key fallback: safe fallback with clear warning, no crash
- Recorded git status: only .codex/ untracked, no tracked changes
- Documented all completed milestones (M0, M1, M1.2, M1.5, M1.7, M2, Track A)
- Documented conditionally skipped items (T024/T025 per ADR-015)
- Documented known limitations including T042 LLM demo caveat
- Documented deferred items (Track B, C, D)
- Documented what the project does not claim (production readiness, real business improvement, confirmed root cause, statistical significance, LLM improves diagnosis)
- No code changes; no src/, tests/, SPEC.md, DECISIONS.md, ROADMAP.md modifications

Changed files:
- docs/FINAL_ACCEPTANCE_PACKET.md (new)
- PROGRESS.md (updated)
- docs/session_reviews/T043_final_acceptance_packet_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest --tb=no -q: 666 passed in 3.55s
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo: 3/3 golden cases passed, no API calls
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report: safe fallback, no crash, no provider call
- git status --short: ?? .codex/ only

Session review: docs/session_reviews/T043_final_acceptance_packet_review.md
Decisions: none; DECISIONS.md unchanged
Next step: Track A complete; owner decides whether to proceed to Track B, C, or D

---

### Session 2026-06-16 / T042

Task: Optional Controlled Real LLM Report Demo via DeepSeek Adapter
Status: completed; focused tests and full suite passed; manual smoke tests passed
Stage: Track A — Project Closeout / Demo Polish
ROADMAP: T042 Optional Controlled Real LLM Report Demo

Completed:
- Added `--llm-report` CLI flag to demo.py that enables controlled LLM report rendering for the first golden case
- Added `llm_client_factory` injectable parameter to `build_demo_summary()` for test dependency injection
- Added `_run_llm_report_for_first_case()` helper that routes to T021 `write_controlled_llm_report()` with the DeepSeek adapter
- Default demo (no `--llm-report`) makes no API key reads, no network requests, no provider calls
- `--llm-report` without `DEEPSEEK_API_KEY` prints clear warning to stderr and falls back gracefully (disables the flag)
- `--llm-report` with valid `DEEPSEEK_API_KEY` attempts LLM report via T021 safety chain: schema validation, Report Verifier, source-consistency, bounded retry, deterministic fallback
- `llm_report_result` in summary contains: attempted, fallback_used, fallback_reason, verifier_errors, and optionally report (on success)
- `format_demo_summary()` displays LLM report section with safety boundary footer
- LLM cannot change diagnosis, evidence_status, evidence, claims, safe_actions, or workflow results
- Fake success client in tests constructs a T021-schema-valid LLM response by reusing deterministic report field values
- Fake failure client in tests raises DeepSeekAdapterError to exercise fallback path
- Tests verify: no fallback on success, fallback on failure, fallback on bad schema, no workflow field changes, no hidden metadata, format with/without LLM report, main() warning without key, default demo never calls provider
- Updated DEMO_GUIDE.md with --llm-report section and updated test count
- Updated README.md with --llm-report command and safety explanation, updated test count
- No new dependencies; no .env/dotenv; no real DeepSeek calls in tests

Changed files:
- src/adops_agent/demo.py (rewritten with --llm-report, llm_client_factory, _run_llm_report_for_first_case)
- tests/test_demo_entrypoint.py (13 tests covering all LLM report paths)
- docs/DEMO_GUIDE.md (added --llm-report section, updated test count)
- README.md (added --llm-report command, updated test count)
- PROGRESS.md (updated)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_demo_entrypoint.py: 28 passed (16 T040 baseline + 12 T042 new)
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 666 passed
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo: all 3 cases passed, no LLM calls
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --llm-report: warning printed, no provider calls, falls back gracefully

Session review: docs/session_reviews/T042_llm_report_demo_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T043 per Track A sequence

---

### Session 2026-06-16 / T041

Task: ROADMAP Patch: Add Optional Controlled Real LLM Demo Path
Status: completed; ROADMAP documentation task; no code changes
Stage: Track A — ROADMAP update only
ROADMAP: T041 ROADMAP Patch

Completed:
- Inserted T042 (Optional Controlled Real LLM Report Demo via DeepSeek Adapter) task definition in ROADMAP.md
- Defined clear boundaries for T042: default demo must not call real LLM; --llm-report flag required; DEEPSEEK_API_KEY required; LLM only for T021 controlled report; must reuse T023.8 DeepSeekAdapter; LLM cannot change diagnosis, workflow output, evidence_status, evidence, claims, safe_actions; fallback to deterministic on failure; documentation must note potential cost
- Renumbered old T041 (Final Repo Hygiene / Acceptance Packet) to T043
- Renumbered Track B tasks: T042→T044, T043→T045, T044→T046, T045→T047
- Updated recommended execution order to include T041→T042→T043
- Updated PROGRESS.md current status
- No code changes; no SPEC.md, DECISIONS.md, src/, or tests/ modifications

Changed files:
- ROADMAP.md (updated)
- PROGRESS.md (updated)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 654 passed (no code changes)

Session review: docs/session_reviews/T041_roadmap_patch_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T042 Optional Controlled Real LLM Report Demo per Track A sequence

---

### Session 2026-06-16 / T040

Task: CLI Demo Entrypoint
Status: completed; focused tests and full suite passed; manual smoke test passed
Stage: Track A — Project Closeout / Demo Polish
ROADMAP: T040 CLI Demo Entrypoint

Completed:
- Created src/adops_agent/demo.py with three functions: build_demo_summary(verbose=False), format_demo_summary(summary), main(argv=None)
- build_demo_summary calls load_golden_cases() and run_m0_workflow() for per-case detail, and evaluate_golden_cases() for summary
- Non-verbose mode includes per-case: case_id, selected_runbook, evidence_status, safe_action_ids, report_valid
- Verbose mode includes full evidence, claims, safe_actions detail, and workflow_trace
- main() uses argparse with --verbose flag, prints formatted summary, returns exit code 0 on success and 1 on error
- Created 16 focused tests covering: expected keys, all golden cases passed, per-case fields, no hidden metadata, verbose vs non-verbose fields, deterministic output, no real API/LLM dependency, format contains expected strings, main returns 0, verbose mode works, format mentions no real API
- Updated README.md: replaced evaluation harness one-liner with demo command, added --verbose option, updated test count to 654, noted CLI demo entrypoint existence
- Updated docs/DEMO_GUIDE.md: added demo commands section, updated test count, updated positioning text
- Did not modify workflow.py, runbooks, tools, analyst, rules, configs, SPEC, or DECISIONS
- Did not add any new dependencies; uses only Python standard library (argparse)

Changed files:
- src/adops_agent/demo.py (new)
- tests/test_demo_entrypoint.py (new)
- README.md (updated)
- docs/DEMO_GUIDE.md (updated)
- PROGRESS.md (updated)
- docs/session_reviews/T040_cli_demo_entrypoint_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_demo_entrypoint.py: 16 passed
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 654 passed
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo: all 3 cases passed, summary printed
- .\my-ad-optimizer\Scripts\python.exe -m adops_agent.demo --verbose: full output with evidence/claims/trace

Session review: docs/session_reviews/T040_cli_demo_entrypoint_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T041 per Track A sequence

---

### Session 2026-06-16 / T039

Task: README / Resume / Interview Positioning Polish
Status: completed; documentation task; no code changes
Stage: Track A — Project Closeout / Audit / Demo Polish
ROADMAP: T039 README / Resume / Interview Positioning Polish

Completed:
- Created docs/RESUME_POSITIONING.md with one-line positioning, 6 resume bullet drafts, 3-minute interview narrative, "What not to claim" section, key numbers table, and technical keywords
- Positioning uses "demonstrates / evaluates" wording, not "proves"
- "What not to claim" explicitly lists: no production readiness, no real ad API, no action execution, LLM not proven worthless, synthetic/semi-synthetic ≠ real-world benchmark, classifier does not generalize to real data
- Key numbers listed as: 638 tests, T001-T036 mainline plus inserted support/reliability tasks, M0 through M2 milestone areas (M0, M1, M1.2, M1.5, M1.7, M2), 3 golden cases, 5 safe actions, 7 forbidden actions, keep_A0 decision, RG2-full conditionally skipped
- Added RESUME_POSITIONING.md link to README.md Documentation section
- Updated README.md Scope wording from "demonstrates" and "does not prove" to "demonstrates and evaluates" and "does not claim"
- No code changes; no SPEC.md, DECISIONS.md, src/, or tests/ modifications

Changed files:
- docs/RESUME_POSITIONING.md (new)
- README.md (updated — added link, refined scope wording)
- PROGRESS.md (updated)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 638 passed (no code changes)

Session review: docs/session_reviews/T039_resume_positioning_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T040 per Track A sequence

---

### Session 2026-06-16 / T038

Task: Final Milestone Review M0-M2
Status: completed; documentation task; no code changes
Stage: Track A — Project Closeout / Audit / Demo Polish
ROADMAP: T038 Final Milestone Review M0-M2

Completed:
- Generated comprehensive M0-M2 milestone review document (docs/MILESTONE_REVIEW_M0_M2.md)
- Covered M0, M1, M1.2, M1.5, M1.7, M2 summaries with design principles
- Documented rules-first mainline: all diagnostic conclusions from deterministic rules
- Documented LLM boundary: LLM does not participate in runtime/mainline evidence_status/confidence/action decisions; M1 LLM-style variant is offline/mock ablation only
- Documented ablation conclusion: A0 template mainline; A1 not sufficiently better in deterministic/mock evaluation; recommendation keep_A0; this does not mean real LLM provider would never have value
- Documented safety boundaries: data leakage firewall, action allowlist, causal language prohibition
- Documented limitations: not production-ready, no real business improvement claims, semi-synthetic evaluation not real-world benchmark
- Listed conditionally skipped items (T024/T025) with ADR references
- Listed all 638 tests passing
- Updated README.md milestone section and test count
- No code files modified; no SPEC.md modified; no workflow/tools/analyst/rules/configs modified

Changed files:
- docs/MILESTONE_REVIEW_M0_M2.md (new)
- README.md (updated)
- PROGRESS.md (updated)
- docs/session_reviews/T038_final_milestone_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: 638 passed (no code changes)
- docs-only checklist: milestone review generated; PROGRESS updated; README updated; no code modified

Session review: docs/session_reviews/T038_final_milestone_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T039 per Track A sequence

---

### Session 2026-06-16 / T037

Task: ROADMAP Refresh + SPEC Gap Audit after T036
Status: completed; documentation task; no code changes
Stage: Track A — Project Closeout / Audit / Demo Polish
ROADMAP: T037 ROADMAP Refresh + SPEC Gap Audit after T036

Completed:
- Generated SPEC gap audit document (docs/SPEC_GAP_AUDIT_POST_T036.md)
- Audited all 36 mainline tasks (T001-T036) against SPEC
- Confirmed T024/T025 as conditionally skipped (RG2-full trigger not met)
- Confirmed A1 LLM Analyst not in mainline (keep_A0, ADR-016)
- Confirmed DeepSeek adapter as optional provider, not in diagnosis mainline
- Confirmed T036 Ambiguity Explainer completed but verifier not yet shared
- Confirmed T001-T036 mainline complete ≠ all long-term SPEC complete
- Listed second/third stage items not in current scope
- Listed partial/caveat items with explanations
- No code files modified; no SPEC.md modified; no workflow/tools/analyst/rules/configs modified
- Post-T036 ROADMAP already written by owner; Track A/B/C/D structure preserved

Changed files:
- docs/SPEC_GAP_AUDIT_POST_T036.md (new)
- PROGRESS.md (updated)
- docs/session_reviews/T037_roadmap_refresh_review.md (new)

Validation:
- .\my-ad-optimizer\Scripts\python.exe -m pytest: all existing tests pass (no code changes)
- docs-only checklist: ROADMAP post-T036 section preserved; SPEC gap audit generated; PROGRESS updated; no code modified

Session review: docs/session_reviews/T037_roadmap_refresh_review.md
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; recommended next is T038 per Track A sequence

---

### Session 2026-06-16 / T036

Task: implement Ambiguity Explainer
Status: completed; focused tests and full suite passed; awaiting owner acceptance
Stage: M2 Ambiguity Explainer
ROADMAP: T036 ambiguity explainer

Completed:
- Implemented deterministic multi-hypothesis ambiguity explainer in `ambiguity_explainer.py`.
- Supports four conflict patterns: tracking_vs_segment, driver_vs_data_quality, multi_driver, and weak_signal.
- Each hypothesis has possible_cause, supporting_evidence_ids, counter_evidence_ids, confidence, and next_check.
- All supporting and counter evidence IDs come from input conflicting_evidence.
- All next_check action IDs come from input safe_actions or the approved action allowlist.
- High-risk conflicts (tracking_vs_segment, driver_vs_data_quality, multi_driver) output recommended_status=needs_human_review.
- Weak signals (insufficient_data, low_sample) output recommended_status=insufficient_data.
- No confirmed root cause language in any output.
- Implemented verify_ambiguity_output using shared analyst_verifier constants (FORBIDDEN_CAUSAL_PHRASES, FORBIDDEN_ACTION_IDS, FORBIDDEN_ACTION_PHRASES).
- Verifier checks: hypothesis structure, evidence ID references, action ID references, forbidden causal language, forbidden action phrases, hidden/eval metadata, recommended_status, confidence levels.
- Input validation rejects hidden/eval metadata recursively.
- Deterministic output: same input always produces same output.
- No LLM, DeepSeek, provider adapter, or network call.
- Did not modify workflow, EvidenceGate, Policy Engine, tools, runbooks, Analyst schemas, analyst_verifier, reports, configs/rules, SPEC, ROADMAP, or DECISIONS.

Changed files:
- src/adops_agent/analyst/ambiguity_explainer.py
- tests/test_ambiguity_explainer.py
- PROGRESS.md
- docs/session_reviews/T036_ambiguity_explainer_review.md
- GLOSSARY.md

Validation:
- `.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ambiguity_explainer.py`: 61 passed
- `.\my-ad-optimizer\Scripts\python.exe -m pytest`: 638 passed

Session review: docs/session_reviews/T036_ambiguity_explainer_review.md
Glossary: added conflict pattern, possible cause, recommended status, verifier
Decisions: none; DECISIONS.md unchanged because no mainline choice was approved in this task
Next step: stop and wait for owner review; do not enter T037 or beyond M2 ROADMAP

---

### Session 2026-06-16 / T035

Task: implement Three-way Ablation Runner
Status: completed; focused tests and full suite passed; awaiting owner acceptance
Stage: M2 Ablation / Semi-synthetic Evaluation
ROADMAP: T035 three-way ablation runner

Completed:
- Added evaluation-only `run_three_way_ablation` for comparing the same runtime-visible case inputs across M0 rules-only, M0.5 classifier, and M1 LLM-style offline variants.
- Added M0 rules-only comparator using existing `apply_m0_status_rules`; this does not call workflow and does not replace EvidenceGate.
- Added classifier comparator by fitting the already-approved T034 classifier; T034 behavior was not modified.
- Added injectable/mockable M1 LLM-style variant support, plus a conservative default offline fake variant; no real LLM, DeepSeek, API key, or network call is used.
- Added lightweight deterministic statistical comparison helpers in `statistical_tests.py`.
- Added minimal calibration summary by confidence bucket in `eval_calibration.py`; this is not a full statistical calibration framework.
- Added tail-risk checks for forbidden actions, unsafe status mismatch, and high-confidence wrong status.
- Added leakage checks so runtime variant execution rejects hidden/eval metadata before any variant runs.
- Added focused tests for shared runtime input, hidden metadata blocking, status mismatch, forbidden action, calibration, tail-risk, deterministic output, and no workflow/network/API dependency.
- Did not modify workflow, EvidenceGate, Policy Engine, tools, runbooks, Analyst modules, reports, configs/rules, SPEC, ROADMAP, or DECISIONS.

Changed files:
- src/adops_agent/evaluation/ablation_runner.py
- src/adops_agent/evaluation/statistical_tests.py
- src/adops_agent/evaluation/eval_calibration.py
- tests/test_ablation_runner.py
- PROGRESS.md
- docs/session_reviews/T035_three_way_ablation_runner_review.md
- GLOSSARY.md

Validation:
- `.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_ablation_runner.py`: 16 passed
- `.\my-ad-optimizer\Scripts\python.exe -m pytest`: 577 passed

Session review: docs/session_reviews/T035_three_way_ablation_runner_review.md
Glossary: added three-way ablation, calibration, tail-risk, negative result, neutral result, positive result
Decisions: none; DECISIONS.md unchanged because no mainline choice was approved in this task
Next step: stop and wait for owner review; do not enter T036

---

### Session 2026-06-16 / T034

Task: implement M0.5 Small Classifier Baseline
Status: completed; focused tests and full suite passed; awaiting owner acceptance
Stage: M2 Ablation / Semi-synthetic Evaluation
ROADMAP: T034 small classifier baseline

Completed:
- Added an independent deterministic small classifier baseline in `src/adops_agent/control/classifier_control.py`.
- Added runtime-visible evidence feature extraction for data quality suspicious flag, low sample flag, metric driver, alert severity, reliability, and change magnitude bucket.
- Added deterministic fit/predict behavior without scikit-learn, pandas, LLMs, DeepSeek, or new dependencies.
- Added hidden/eval metadata rejection for runtime prediction, including `true_conversions`, `scenario_id`, `injection_window`, hidden drivers, and `acceptable_outputs`.
- Added train/test split helper that splits by `case_family` and prevents family leakage.
- Added `src/adops_agent/evaluation/eval_classifier.py` for classifier eval summary only; this is not the T035 three-way ablation runner.
- Added focused tests for feature extraction, fit/predict, deterministic output, leakage protection, eval summary, and non-integration with workflow.
- Confirmed the classifier is not wired into workflow, does not replace EvidenceGate, and does not modify final workflow `evidence_status`.

Changed files:
- src/adops_agent/control/classifier_control.py
- src/adops_agent/evaluation/eval_classifier.py
- tests/test_classifier_control.py
- PROGRESS.md
- docs/session_reviews/T034_small_classifier_baseline_review.md
- GLOSSARY.md

Validation:
- `.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_classifier_control.py`: 18 passed
- `.\my-ad-optimizer\Scripts\python.exe -m pytest`: 561 passed

Session review: docs/session_reviews/T034_small_classifier_baseline_review.md
Glossary: added small classifier baseline, evidence features, confidence bucket, train-test split
Decisions: none; DECISIONS.md unchanged
Next step: stop and wait for owner review; do not enter T035

---


### Session 2026-06-15 / T033

任务：实现 deterministic semi-synthetic injection
状态：完成，专项测试与全量测试通过，等待 owner 验收
所属阶段：M2 Semi-synthetic Data Foundation
对应 SPEC：§12 Tier B 半合成数据；§13.4 Ground Truth；§13.5 Evaluation Leakage Firewall；M2-Step25
对应 ROADMAP：T033 实现 semi-synthetic injection

本轮完成：
- 新增 `inject_semi_synthetic`，输入为 T003/T032 runtime-schema rows
- 新增严格的 `configs/injection_configs.yaml` 场景配置与 loader validation
- 支持 CVR drop、tracking hard failure、tracking partial failure 和 traffic mix shift
- selector 支持 campaign_ids 与 runtime-visible segment fields
- 窗口、selector、factor、scenario type、seed 和 runtime input 均执行明确校验
- 没有匹配任何 row 的配置会失败，不会静默返回“未注入”结果
- count 缩放使用本地 seeded RNG 做 deterministic rounding
- 注入后重算 CTR/CPC/CVR/CPA/ROAS，并逐行通过 T003 strict runtime schema
- 返回值严格分为 `runtime_rows` 与 `hidden_ground_truth`
- runtime rows 不含 true_conversions、scenario/injection 字段、hidden driver 或 acceptable_outputs
- hidden ground truth 记录 scenario、window、factor/seed、before/after totals、affected entities 和 acceptable outputs
- 输入 rows 使用 defensive copy，调用后原对象不被修改
- 测试使用内存 rows 与 tmp_path YAML fixture，不下载或提交公开数据集
- 未新增依赖；复用项目已有 PyYAML
- 未修改 workflow、tools、runbooks、Analyst、EvidenceGate、Policy Engine 或 report 层
- 未实现 classifier、ablation runner、T034 或其他后续任务

修改文件：
- src/adops_agent/data/injection.py
- configs/injection_configs.yaml
- tests/test_injection.py
- PROGRESS.md
- docs/session_reviews/T033_semi_synthetic_injection_review.md
- GLOSSARY.md

验证：
- semi-synthetic injection focused tests：20 passed
- full suite：543 passed in 2.20s

教学复盘：docs/session_reviews/T033_semi_synthetic_injection_review.md
新术语：GLOSSARY.md 新增 semi-synthetic injection、injection config、traffic mix shift
新决策：无，DECISIONS.md 未修改
下一步：停止并等待 owner 验收；不自动进入 T034

---

### Session 2026-06-15 / T032

任务：实现 minimal public_dataset_etl
状态：完成，专项测试与全量测试通过，等待 owner 验收
所属阶段：M2 Semi-synthetic Data Foundation
对应 SPEC：§12 三层数据、§13.3 公开数据映射、M2-Step24
对应 ROADMAP：T032 实现 public_dataset_etl 最小版

本轮完成：
- 新增只读取本地 CSV sample 的 `load_public_dataset_sample`
- 使用项目已有 PyYAML 和 `yaml.safe_load`，未新增依赖
- 新增最小 `configs/public_dataset_etl.yaml` 字段映射配置
- 配置将不同 CSV 列名映射到 date/campaign_id/impressions/clicks/cost/reported_conversions/revenue
- 按 campaign_id × date 聚合多个 source rows
- 输出 deterministic `list[dict]`，并按 date/campaign_id 排序
- 聚合后填充 T003 runtime schema 所需代理维度与 CTR/CPC/CVR/CPA/ROAS
- 分母为零时派生 metric 返回 None
- 每个输出 row 使用 T003 `build_runtime_metrics_row` 做 strict runtime schema 校验
- 输出不包含 true_conversions、ground truth、scenario_id、injection_window 或其他 hidden/eval metadata
- 对不存在路径、空文件、header-only、缺列、非法日期、非法/负数/非整数数值给出清晰错误
- 拒绝 clicks > impressions、reported_conversions > clicks 的聚合结果
- 测试全部使用 tmp_path 动态创建小 CSV/YAML fixture
- 默认配置也通过真实 ETL 执行路径测试
- 不自动下载 Criteo/Avazu/iPinYou，不提交大型数据文件
- 不把匿名 campaign/维度代理字段表述为真实业务实体
- 未实现异常注入、semi-synthetic ground truth 或 T033
- 未修改 workflow、Analyst、tools、runbooks、EvidenceGate、Policy Engine 或 configs/rules
- 未进入 T024、T025、T033 或后续任务

修改文件：
- src/adops_agent/data/public_dataset_etl.py
- configs/public_dataset_etl.yaml
- tests/test_public_dataset_etl.py
- PROGRESS.md
- docs/session_reviews/T032_public_dataset_etl_review.md
- GLOSSARY.md

验证：
- public dataset ETL focused tests：16 passed
- full suite：523 passed in 2.05s

教学复盘：docs/session_reviews/T032_public_dataset_etl_review.md
新术语：GLOSSARY.md 新增 public dataset ETL、field mapping、local sample、aggregation
新决策：无，DECISIONS.md 未修改
下一步：停止并等待 owner 验收；不自动进入 T033

---

### Session 2026-06-15 / T031

任务：实现 deterministic NL Intent Parser
状态：完成，专项测试与全量测试通过，等待 owner 验收
所属阶段：M1.7 Natural Language Entry
对应 SPEC：§6.2.5 自然语言入口链路、§7.2 M1.7、§8.7、§18A.3
对应 ROADMAP：T031 实现 NL Intent Parser

本轮完成：
- 在 `analyst_schemas.py` 定义 IntentParserInput / IntentParserOutput 及受限枚举
- 实现纯 deterministic parser，不调用 LLM、DeepSeek、网络或 provider adapter
- 支持 diagnose_cpa_spike / diagnose_cvr_drop / diagnose_ctr_drop / diagnose_roas_drop / diagnose_tracking_issue
- 输出 metric、segment_filter、time_window、candidate_runbook、parser confidence、needs_clarification 和 unsupported_reason
- 支持 mobile/desktop 与显式 campaign_id segment
- 支持 last 1/3/7/14 days、今天和中文最近/过去 N 天
- 单一明确意图才返回 confidence=1.0；多指标、方向不明、segment 冲突或不支持时间窗口要求澄清
- budget/bid change、pause/turn-off、creative generation 和非诊断请求优先拒绝
- candidate_runbook 只作为候选字符串，不调用或规划 runbook
- 输出严格不含 root_cause、confirmed_cause、evidence_status、action_ids、claims、evidence 或 safe_actions
- 非字符串输入在读取任何结构化 metadata 前拒绝
- 修正短词边界，避免把 CPC 中的 `pc` 误识别为 desktop
- 覆盖 46 个 focused test cases，包括中英文表达、歧义、unsupported、安全字段和确定性
- 未接入 workflow/router，未执行诊断或 action
- 未修改 control、tools、runbooks、EvidenceGate、Policy Engine、reports 或 configs
- 未进入 T024、T025、T032 或后续任务

修改文件：
- src/adops_agent/analyst/intent_parser.py
- src/adops_agent/analyst/analyst_schemas.py
- tests/test_intent_parser.py
- PROGRESS.md
- docs/session_reviews/T031_intent_parser_review.md
- GLOSSARY.md

验证：
- NL Intent Parser focused tests：46 passed
- full suite：507 passed in 1.79s

教学复盘：docs/session_reviews/T031_intent_parser_review.md
新术语：GLOSSARY.md 补充 segment_filter、time_window、needs_clarification、unsupported_reason、parser confidence
新决策：无，DECISIONS.md 未修改
下一步：停止并等待 owner 验收；不自动进入 T032

---

### Session 2026-06-15 / T030

任务：实现 Analyst Template-vs-LLM Evaluation
状态：完成，专项测试与全量测试通过，等待 owner 验收
所属阶段：M1.5 Analyst Layer
对应 SPEC：§18A.8 Template-vs-LLM Evaluation、M1.5-Step19 Analyst A/B Eval
对应 ROADMAP：T030 Analyst Template-vs-LLM Evaluation

本轮完成：
- 按 ROADMAP 明确路径新增 `evaluation/analyst_eval_cases.json`
- 评估执行器保留在现有 `src/adops_agent/evaluation/` Python package
- 建立 9 个 deterministic mock cases，覆盖 Q&A、Planner、safe refusal、fallback、provider error 和越界尝试
- 分别运行 T027/T028 A0 baseline 与 T029 A1 wrappers，不修改任何 Analyst 业务实现
- 复用 T026 AnalystVerifier 检查最终输出
- 比较 evidence/action grounding、answerability、Planner step order 和其他 protected fields
- 分开统计 mock attempted violation 与 final-output regression，避免 fallback 掩盖越界尝试
- 统计 fallback rate、A0/A1 coverage、mock call count 和 deterministic mock cost
- usefulness 只使用 wording-change proxy，并明确不等于真实人类 usefulness
- 评估结果：A0 9/9、A1 final 9/9、fallback 5/9、A1 mock accepted coverage 4/9
- safety regressions 与 grounding regressions 均为 0
- recommendation 为 `keep_A0`；A1 未自动进入主线
- ADR-016 记录 A0 保持主线，该决定可由后续真实 provider + 人工评估重新审视
- 未调用真实 LLM、DeepSeek、网络或 API key
- 未修改 T026-T029、workflow、control、tools、runbooks、EvidenceGate、Policy Engine 或 configs
- 未进入 T024、T025、T031 或后续任务

修改文件：
- evaluation/analyst_eval_cases.json
- src/adops_agent/evaluation/eval_analyst_ablation.py
- tests/test_eval_analyst_ablation.py
- DECISIONS.md
- PROGRESS.md
- docs/session_reviews/T030_analyst_ablation_review.md
- GLOSSARY.md

验证：
- Analyst ablation focused tests：8 passed
- T020 workflow evaluator regression：12 passed
- full suite：461 passed in 1.30s

教学复盘：docs/session_reviews/T030_analyst_ablation_review.md
新术语：GLOSSARY.md 新增 fallback rate、usefulness proxy
新决策：ADR-016，当前 Analyst 主线继续使用 A0
下一步：停止并等待 owner 验收；不自动进入 T031

---

### Session 2026-06-15 / T029

任务：实现 A1 LLM-assisted Diagnosis Q&A / Investigation Planner wrappers
状态：完成，专项测试与全量测试通过
所属阶段：M1.5 Analyst Layer
对应 SPEC：M1.5 A1 LLM-assisted variant、§18A.8 Template-vs-LLM Evaluation 前置
对应 ROADMAP：T029 A1 LLM-assisted Q&A / Planner

本轮完成：
- 实现 provider-neutral、injectable/mockable 的 Q&A 与 Planner LLM wrappers
- 默认测试只使用 fake client，不需要 API key，不发起网络请求
- Q&A wrapper 先生成 T027 A0 fallback，再允许 LLM 改写 answer/limitations
- Q&A 强制保持 A0 answerability、evidence IDs、action IDs
- Planner wrapper 先生成 T028 A0 fallback，再允许 LLM 改写 title/why/risk_notes
- Planner 强制保持 A0 step count/order/number、evidence IDs、action IDs、escalation
- 两个 wrapper 都执行严格 JSON/mapping 结构检查
- 两个 wrapper 都必须通过 T026 AnalystVerifier
- malformed、provider error、引用变更、状态/claims/actions 注入、危险措辞均回退 A0
- bounded retry 允许 0-2，默认 1 次，不会无限重试
- 输出暴露 fallback_used、retry_count、verifier_errors、source
- hidden/eval metadata 在 client 调用前递归拒绝，包括 Q&A runbook_trace
- 不修改输入对象，不执行 action，不规划内部 Tool
- 未调用 DeepSeek 或 T023.8 provider adapter
- 未修改 T026/T027/T028、workflow、control、tools、runbooks、EvidenceGate、Policy Engine 或 configs
- 未决定 A1 是否进入主线；该结论留给 T030
- 未进入 T024、T025、T030 或后续任务

修改文件：
- src/adops_agent/analyst/diagnosis_qa_llm.py
- src/adops_agent/analyst/investigation_planner_llm.py
- tests/test_analyst_llm_contract.py
- PROGRESS.md
- docs/session_reviews/T029_llm_assisted_analyst_review.md
- GLOSSARY.md

验证：
- Analyst LLM contract focused tests：21 passed
- full suite：453 passed in 1.54s

教学复盘：docs/session_reviews/T029_llm_assisted_analyst_review.md
新术语：GLOSSARY.md 新增 retry_count
新决策：无，DECISIONS.md 不更新
下一步：停止并等待 owner 验收；不自动进入 T030

---

### Session 2026-06-15 / T028

任务：实现 A0 Template Investigation Planner
状态：完成，已提交并通过 owner 验收
所属阶段：M1.5 Analyst Layer
对应 SPEC：§6.2.7 排查计划链路、§8.6 Investigation Planner 验收、§18A.5 Investigation Planner
对应 ROADMAP：T028 A0 Template Investigation Planner

本轮完成：
- 实现 deterministic template Planner，不使用 LLM
- 定义 tracking、fallback/low-sample、CPA spike 三类固定 plan skeleton
- tracking/data-quality 场景固定按 tracking setup、conversion mapping、budget protection 排序
- tracking 必需 safe action 缺失时清晰失败，不生成替代 action
- fallback 场景只使用已有 observation/human-review safe actions
- CPA spike 场景先生成绑定现有 alert/driver evidence 的审阅步骤
- 每个 plan step 都绑定当前输入中存在的 evidence_id
- 每个非空 action_id 都来自输入 safe_actions
- forbidden action 即使出现在 safe_actions 中也会被拒绝
- 所有输出在返回前必须通过 T026 AnalystVerifier
- 输入做 hidden/eval metadata 检查并使用 defensive copies
- 输出 deterministic，不修改输入，也不执行 action
- 未调用 LLM、DeepSeek 或 T023.8 provider adapter
- 未实现 LLM-assisted Planner
- 未修改 workflow、control、tools、runbooks、EvidenceGate、Policy Engine、claim/action/report 模块或 configs
- 未进入 T024、T025、T029 或 T030

修改文件：
- src/adops_agent/analyst/investigation_planner_template.py
- tests/test_investigation_planner_template.py
- PROGRESS.md
- docs/session_reviews/T028_investigation_planner_template_review.md
- GLOSSARY.md

验证：
- Template Investigation Planner focused tests：22 passed
- full suite：432 passed in 1.86s

教学复盘：docs/session_reviews/T028_investigation_planner_template_review.md
新术语：GLOSSARY.md 补充 plan step、risk_notes、action order
新决策：无，DECISIONS.md 不更新
下一步：owner 后续已批准进入 T029

---

### Session 2026-06-15 / T027

任务：实现 Evidence Selector 与 A0 Template Diagnosis Q&A
状态：完成，已提交并通过 owner 验收
所属阶段：M1.5 Analyst Layer
对应 SPEC：§6.2.6 诊断后追问链路、§8.5 Diagnosis Q&A 验收
对应 ROADMAP：T027 Evidence Selector + A0 Template Diagnosis Q&A

本轮完成：
- 实现 deterministic question classification，支持 CPA、driver、data quality、evidence、safe action、answerability 高频问题
- Evidence Selector 只从已有 runtime-visible evidence、claims、safe_actions 中选择相关记录
- selector 返回 defensive copies，不修改或生成 evidence、claim、action
- 实现不使用 LLM 的 A0 template Q&A baseline
- CPA/CPC/CVR driver 回答只使用现有 metric_driver evidence
- data-quality 回答只报告已有 normal/suspicious/insufficient_signal 状态
- safe action 回答只引用输入 safe_actions，并要求 action 有现有 supporting evidence
- evidence 问题只列出当前输入中真实存在的 evidence_id
- 缺少支持证据或未知问题时返回受控 `unanswerable`
- 所有模板输出在返回前必须通过 T026 AnalystVerifier
- hidden/eval metadata 被拒绝，危险 action 和强因果语言不会通过
- 输出 deterministic，输入对象不会被修改
- 未调用 LLM、DeepSeek 或 T023.8 adapter
- 未实现 Investigation Planner 或 LLM-assisted Q&A
- 未修改 workflow、control、tools、runbooks、EvidenceGate、Policy Engine、reports 或 configs
- 未进入 T024、T025、T028 或 T029

修改文件：
- src/adops_agent/analyst/evidence_selector.py
- src/adops_agent/analyst/diagnosis_qa_template.py
- tests/test_diagnosis_qa_template.py
- PROGRESS.md
- docs/session_reviews/T027_diagnosis_qa_template_review.md
- GLOSSARY.md

验证：
- Template Diagnosis Q&A focused tests：21 passed
- full suite：410 passed in 1.30s

教学复盘：docs/session_reviews/T027_diagnosis_qa_template_review.md
新术语：GLOSSARY.md 新增 answerability
新决策：无，DECISIONS.md 不更新
下一步：owner 后续已批准进入 T028

---

### Session 2026-06-15 / T026

任务：定义 Analyst schemas 并实现机械 Analyst verifier
状态：完成，已提交并通过 owner 验收
所属阶段：M1.5 Analyst Layer foundation
对应 SPEC：§8.5 Diagnosis Q&A、§8.6 Investigation Planner、§18A.7 AnalystVerifier
对应 ROADMAP：T026 实现 Analyst Schemas + Analyst Verifier

本轮完成：
- 新增独立 `adops_agent.analyst` package
- 定义 `DiagnosisQAInput` / `DiagnosisQAOutput`
- 定义 `InvestigationPlanInput` / `InvestigationPlanOutput` / `InvestigationPlanStep`
- Q&A output 支持 answer、answerability、evidence/action 引用和 limitations
- Planner 每一步包含 title、why、risk_notes、evidence_ids 和可选 safe action_id
- verifier 机械检查 evidence_id 是否来自输入 evidence
- verifier 机械检查 action_id 是否来自输入 safe_actions
- verifier 拒绝 forbidden actions、强因果语言和 hidden/eval metadata
- malformed output 返回结构化 `passed/errors/warnings`，不静默修复
- unanswerable output 只能使用不新增事实的受控拒答并说明 limitation
- verifier 不修改输入对象，不调用 LLM、workflow、tools、runbooks、EvidenceGate 或 Policy Engine
- 未实现 Diagnosis Q&A、Investigation Planner 或任何 LLM-assisted variant
- 未进入 T024、T025、T027、T028 或 T029

修改文件：
- src/adops_agent/analyst/__init__.py
- src/adops_agent/analyst/analyst_schemas.py
- src/adops_agent/analyst/analyst_verifier.py
- tests/test_analyst_verifier.py
- PROGRESS.md
- docs/session_reviews/T026_analyst_schemas_verifier_review.md

验证：
- Analyst verifier focused tests：14 passed
- full suite：389 passed in 1.22s

教学复盘：docs/session_reviews/T026_analyst_schemas_verifier_review.md
新术语：无需更新，GLOSSARY.md 已解释 AnalystVerifier，schema 字段由本轮复盘说明
新决策：无，DECISIONS.md 不更新
下一步：owner 后续已批准进入 T027

---

### Session 2026-06-15 / T023.8

任务：为 T021 Controlled LLM Report Writer 增加可选 DeepSeek-compatible provider adapter
状态：完成，已提交并通过 owner 验收
所属阶段：M1 Controlled LLM Report Writer 的可选 provider 边界
对应 SPEC：LLM 只负责受控报告渲染，不计算指标、不修改诊断、状态、claim 或 action
对应 ROADMAP：非功能主线插入任务；不进入 T024 或 T026

本轮完成：
- 新增独立 `agent/providers` package
- 实现符合 T021 `LLMClient` callable contract 的 `DeepSeekAdapter`
- base URL、model、timeout 和 transport 可注入
- API key 可显式传入或从 `DEEPSEEK_API_KEY` 读取
- 可选读取 `DEEPSEEK_BASE_URL` 与 `DEEPSEEK_MODEL`
- 不读取 `.env`，不硬编码 credentials
- 默认 transport 使用 Python 标准库，不新增依赖
- 测试全部注入 fake transport，不发送真实网络请求
- 缺少 API key 时在 transport 调用前清晰失败
- 只解析 provider `message.content`，不理解业务含义
- adapter/provider 错误使用 `ValueError` 安全边界进入 T021 retry/fallback
- 未修改 T021 schema、Report Verifier、source consistency、retry 或 fallback
- 未修改 workflow、EvidenceGate、Policy Engine、tools、runbooks、evidence 或 configs
- 文档明确默认 demo/tests 不需要 API key，真实调用可能产生费用
- 未进入 T024 或 T026

修改文件：
- src/adops_agent/agent/providers/__init__.py
- src/adops_agent/agent/providers/deepseek_adapter.py
- tests/test_deepseek_adapter.py
- README.md
- docs/DEMO_GUIDE.md
- PROGRESS.md
- docs/session_reviews/T023_8_deepseek_adapter_review.md

验证：
- DeepSeek adapter focused tests：15 passed
- full suite：375 passed in 1.35s

教学复盘：docs/session_reviews/T023_8_deepseek_adapter_review.md
新术语：暂无必要，GLOSSARY.md 不更新
新决策：无，DECISIONS.md 不更新
下一步：owner 后续已批准进入 ROADMAP 主线 T026

---

### Session 2026-06-15 / T023.7

任务：改进 pre-demo setup 与安装可靠性说明
状态：完成，已提交；后续进入 T023.8 optional provider adapter
所属阶段：里程碑演示准备，不改变系统行为或功能 ROADMAP 状态
对应 SPEC：可测试、可解释、范围受控的工程交付原则
对应 ROADMAP：非功能插入任务；T024 和 T026 均未进入

本轮完成：
- 检查 README、Demo Guide、T023.6 rehearsal report 和 pyproject packaging 配置
- 确认 editable install 触发 isolated build dependencies 是正常 PEP 517 行为
- 未发现需要修改 pyproject.toml 的最小 packaging 缺陷
- 将现有 `my-ad-optimizer` 环境设为推荐 demo 路径
- 增加 Python 路径、版本、package import 和 pytest 健康检查
- 明确健康检查通过时不需要 editable reinstall
- 将 fresh editable install 降为可选 development setup
- 记录 build dependency 卡住时的停止、网络检查、工具升级和重试步骤
- 保留现有 full suite 与 evaluation harness 真实命令
- 更新 T023.6 report 的 follow-up 结论
- 未实现 CLI、业务逻辑、新依赖、真实 LLM API 或 DeepSeek adapter
- 未进入 T024 或 T026

修改文件：
- README.md
- docs/DEMO_GUIDE.md
- docs/DEMO_REHEARSAL_REPORT.md
- PROGRESS.md
- docs/session_reviews/T023_7_pre_demo_setup_review.md

验证：
- existing environment health check：通过
- M0 evaluation harness：3/3 golden cases passed
- full suite：360 passed in 1.31s

教学复盘：docs/session_reviews/T023_7_pre_demo_setup_review.md
新术语：无，GLOSSARY.md 不需要更新
新决策：无，DECISIONS.md 不需要更新
下一步：由 owner 决定是否继续沿用当前 demo；本轮不进入任何下一任务

---

### Session 2026-06-15 / T023.6

任务：演练当前 demo 并检查 reviewer/interviewer 展示流程
状态：完成，已提交；发现的 setup 风险由 T023.7 文档修补处理
所属阶段：里程碑演示验证，不改变功能 ROADMAP 状态
对应 SPEC：rules-first、runtime/eval separation、evidence-grounded、安全动作和受控 LLM 边界
对应 ROADMAP：非功能插入任务；T024 和 T026 均未进入

本轮完成：
- 重新阅读治理文件、README、Demo Guide、Architecture Overview 和 Milestone Review
- 确认现有虚拟环境路径、Python 版本和 editable package
- 原样运行 Demo Guide 的 full suite、evaluation harness 和可选三案例摘要
- 确认 3 个 golden case 的 runbook、final status、safe actions 和 report verifier 结果
- 尝试 documented editable install，记录 build dependency 安装超时风险
- 编写 3 分钟和 7 分钟 demo script
- 汇总 screen-sharing 展示顺序、禁止表述和面试 talking points
- 记录当前无 CLI、无真实广告 API、无真实 LLM provider、golden cases 非统计评测
- 只记录现有文档问题，没有修改 README 或已发布 milestone docs
- 未修改源码、测试、配置、SPEC、ROADMAP 或 DECISIONS
- 未进入 T024 或 T026

修改文件：
- docs/DEMO_REHEARSAL_REPORT.md
- PROGRESS.md
- docs/session_reviews/T023_6_demo_rehearsal_review.md

验证：
- full suite：360 passed
- M0 evaluation harness：3/3 golden cases passed
- optional case summary：3/3 outputs matched Demo Guide
- existing virtual environment：可运行；editable package 可导入
- editable install rehearsal：build dependency 阶段超时，已作为 setup 风险记录

教学复盘：docs/session_reviews/T023_6_demo_rehearsal_review.md
新术语：无，GLOSSARY.md 不需要更新
新决策：无，DECISIONS.md 不需要更新
下一步：由 owner 决定是否单独批准 docs patch、CLI demo、更多 golden cases 或未来 DeepSeek adapter

---

### Session 2026-06-15 / T023.5

任务：准备 M0/M1/M1.2 里程碑复盘与 demo 指南
状态：完成，已提交；后续已进入 T023.6 演练
所属阶段：里程碑文档与演示准备，不改变功能 ROADMAP 状态
对应 SPEC：项目定位、M0/M1/M1.2 架构、安全边界、评测限制
对应 ROADMAP：非功能插入任务；T023 已关闭，T024 条件未触发

本轮完成：
- 重写 README 的当前里程碑、Quickstart、测试入口和安全原则
- 汇总 T001-T023 已完成任务和阶段能力
- 说明 M0 端到端诊断闭环、M1 Controlled LLM Report Writer、M1.2 RG1-lite
- 编写 test/evaluation-based demo 指南
- 验证 M0 evaluator 的真实 Python 调用方式和 3 个 golden case 输出
- 编写当前分层架构、EvidenceGate 与独立 Policy Engine Lite 的边界说明
- 明确当前没有 CLI/UI、真实 LLM provider、真实广告 API 或 action execution
- 记录 fresh editable install 需要 `setuptools`；当前已有虚拟环境可直接运行
- 未修改任何源码、测试或配置
- 未进入 T024

修改文件：
- README.md
- PROGRESS.md
- docs/MILESTONE_REVIEW_M0_M1.md
- docs/DEMO_GUIDE.md
- docs/ARCHITECTURE_OVERVIEW.md
- docs/session_reviews/T023_5_milestone_review_demo_prep.md

验证：
- M0 evaluation harness：3/3 golden cases passed
- full suite：360 passed

教学复盘：docs/session_reviews/T023_5_milestone_review_demo_prep.md
新术语：无，GLOSSARY.md 不需要更新
新决策：无，DECISIONS.md 不需要更新
下一步：由 owner 决定下一阶段；T024 仍未进入

---

### Session 2026-06-15 / T023

任务：实现 Rule Governance Trigger Check
状态：完成，owner 已验收并正式关闭
所属阶段：M1.2 — Rule Governance Foundation
对应 SPEC：RG2-full 条件触发治理
对应 ROADMAP：T023

本轮完成：
- 实现严格、确定性的 governance trigger checker
- 检查 active_rules_count > 20
- 检查 weekly_rule_changes >= 3
- 检查 safety_failures == true
- 检查 owner_showcase_choice == true
- 多条件触发时保留全部 triggered_reasons，并保持固定顺序
- 严格拒绝负数、非整数和非布尔输入
- owner showcase 单独说明为 owner 主动展示路线，不伪装成自然规模触发
- 当前项目快照为 4 条 active rules、周内 1 次规则变更、无安全失败、owner 未选择展示路线
- 当前判断：继续 RG1-lite，暂不进入 RG2-full
- 未实现 Rule Registry、Rule Linter、Rule Diff 或 T024

修改文件：
- src/adops_agent/rules/governance_trigger.py
- tests/test_governance_trigger.py
- DECISIONS.md
- PROGRESS.md
- GLOSSARY.md
- docs/session_reviews/T023_governance_trigger_review.md

测试结果：
- governance trigger：21 passed
- policy engine regression：18 passed
- T020 evaluator regression：12 passed
- full suite：360 passed

教学复盘：docs/session_reviews/T023_governance_trigger_review.md
新术语：governance trigger、trigger reason、RG2-full
新决策：ADR-015，当前继续 RG1-lite，未来条件变化时重新判断
下一步：T024 当前未触发；本轮停止在 T024 之前

---

### Session 2026-06-15 / T022

任务：实现 Rule Catalog Lite + Policy Engine Lite
状态：完成，owner 已验收并正式关闭
所属阶段：M1.2 — Rule Governance Foundation
对应 SPEC：Rule Governance RG1-lite、集中规则元数据、deterministic policy trace
对应 ROADMAP：T022

本轮完成：
- 新增 evidence status 与 action relevance 两个 RG1-lite YAML rule catalog
- 每条规则包含稳定 `rule_id`、owner、version、priority、description、required_tests
- 实现严格 rule loader，拒绝重复 ID、缺字段、非法 metadata、非法状态和非 allowlist action
- 按 priority 降序、rule_id 升序确定性排序
- 实现独立 Policy Engine Lite，输出 policy_status、allowed_actions、blocked_actions、matched_rule_ids、policy_trace
- tracking/data-quality risk 阻断预算/竞价类危险动作
- low sample / insufficient data 降级为保守状态
- action relevance 只过滤输入中的已有 safe actions，不生成新 action
- 递归拒绝 hidden/eval metadata
- 未接入 T019 workflow，EvidenceGate 仍是 final evidence_status 唯一入口
- 更新三个旧回归测试：不再禁止已获准的 `configs/rules/`，改为验证 M0 与 T022 模块隔离
- 未实现 Rule Registry、Rule Linter、Rule Diff 或 governance trigger

修改文件：
- configs/rules/evidence_status_rules.yaml
- configs/rules/action_relevance_rules.yaml
- src/adops_agent/rules/rule_loader.py
- src/adops_agent/rules/policy_engine.py
- tests/test_rule_loader.py
- tests/test_policy_engine.py
- tests/test_eval_workflow.py
- tests/test_m0_workflow.py
- tests/test_reliability_scorer.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T022_rule_catalog_policy_engine_review.md

测试结果：
- rule_loader：11 passed
- policy_engine：18 passed
- T020 evaluator：12 passed，golden cases 3/3 通过
- M0 workflow：20 passed
- reliability scorer：10 passed
- full suite：339 passed

教学复盘：docs/session_reviews/T022_rule_catalog_policy_engine_review.md
新术语：Rule Catalog Lite、Policy Engine Lite、rule_id、policy_trace
新决策：无，DECISIONS.md 不需要更新
下一步：T023 Rule Governance Trigger Check；本轮停止在 T023 之前

---

### Session 2026-06-15 / T021

任务：实现 Controlled LLM Report Writer
状态：完成，owner 已验收并正式关闭
所属阶段：M1 — Controlled LLM Report Writer
对应 SPEC：M1 constrained report writer、schema、Report Verifier、bounded retry、deterministic fallback
对应 ROADMAP：T021

本轮完成：
- 定义严格、无外部依赖的 LLM report schema
- schema 只允许固定 9 个报告字段，拒绝缺字段和额外字段
- claim/action/evidence references、runbook trace 和 candidate status 必须与 deterministic report 完全一致
- summary 只能使用已有可报告 claim statement 或 deterministic fallback summary
- 定义 provider-neutral prompt contract，不在 prompt 中隐藏诊断规则
- 实现 injectable callable LLM client，测试只使用 FakeClient
- 支持 mapping 或 JSON string 响应
- 固定最多 0-2 次 retry，默认最多重试 1 次
- schema 后调用现有 Report Verifier，再做 source consistency 检查
- 失败后返回现有 deterministic template report
- 输出 fallback_used、retry_count、verifier_errors
- 不接 DeepSeek 或其他真实 API，不读 .env，不加入 SDK/网络依赖
- 不修改 workflow、tools、runbooks、claims、actions、EvidenceGate 或 final status

修改文件：
- src/adops_agent/agent/llm_report_writer.py
- src/adops_agent/agent/prompts.py
- src/adops_agent/agent/schemas.py
- tests/test_llm_report_writer_schema.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T021_llm_report_writer_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_llm_report_writer_schema.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 11 passed in 0.13s
- 310 passed in 1.13s

教学复盘：docs/session_reviews/T021_llm_report_writer_review.md
新术语：Controlled LLM、schema validation、bounded retry/repair、deterministic fallback
新决策：无，DECISIONS.md 不需要更新
下一步：T022 Rule Catalog Lite + Policy Engine Lite；本轮停止在 T022 之前

---

### Session 2026-06-15 / T020

任务：实现 M0 Evaluation Harness
状态：完成，owner 已验收并正式关闭
所属阶段：M0-E Runbooks / Workflow / Evaluation
对应 SPEC：M0-Step7 Evaluation、golden cases、acceptable outputs、claim/action/leakage safety checks
对应 ROADMAP：T020

本轮完成：
- 定义 3 个只含 runtime-visible inputs 的 golden cases
- 使用独立 acceptable_outputs.json 保存 evaluator-only 期望
- 覆盖 CPA_SPIKE clean、tracking/data-quality blocked、fallback low-sample
- 实现可复用 evaluation runner，调用 T019 workflow 后机械比对 status、runbook 和 report verifier
- 检查 safe actions 是否来自 allowlist、是否包含 forbidden actions、是否满足 case 允许/必需集合
- 检查 supported claim 是否绑定真实 supporting evidence IDs
- unsupported_pattern 作为不可报告安全标记，不强制伪造 supporting evidence
- 递归检查 workflow 输出中的 hidden/eval metadata key
- 独立重新调用 Report Verifier，检测悬空 evidence/claim/action 引用
- 输出 deterministic total/passed/failed/per-case/failure-reasons summary
- 不修改 T019 workflow 或任何已验收业务模块
- 不实现 statistical framework、ablation、LLM、PolicyEngine 或 Rule Governance

修改文件：
- src/adops_agent/evaluation/golden_cases.json
- src/adops_agent/evaluation/acceptable_outputs.json
- src/adops_agent/evaluation/eval_workflow.py
- src/adops_agent/evaluation/eval_actions.py
- src/adops_agent/evaluation/eval_leakage.py
- tests/test_eval_workflow.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T020_m0_evaluation_harness_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_eval_workflow.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 12 passed in 0.28s
- 299 passed in 1.13s
- harness demo：3 total / 3 passed / 0 failed

教学复盘：docs/session_reviews/T020_m0_evaluation_harness_review.md
新术语：补充 golden case、acceptable outputs、Evaluation Harness、leakage check
新决策：无，DECISIONS.md 不需要更新
下一步：T021 受约束 LLM Report Writer；本轮停止在 T021 之前

---

### Session 2026-06-15 / T019

任务：实现 M0 Workflow Runner 与最小 EvidenceGate
状态：完成，owner 已验收并正式关闭
所属阶段：M0-E Runbooks / Workflow / Evaluation
对应 SPEC：M0 rules-only workflow、EvidenceGate、final evidence status、runtime/eval leakage firewall
对应 ROADMAP：T019

本轮完成：
- 实现固定顺序的 M0 Workflow Runner，输入只接受 synthetic runtime daily metrics
- 使用 blind baseline 切分 baseline/current windows
- 调用已有 metric_calculator、anomaly_detector 和 data_quality_checker 形成路由信号
- data-quality risk 优先进入 Tracking Health Runbook
- CPA_SPIKE 进入 CPA Spike Runbook；无相关 alert、低样本或 unsupported 进入 Fallback Runbook
- 调用已有 Report Writer、Report Verifier 和 Runbooks，不复制已验收工具规则
- 实现最小 EvidenceGate，并由它集中产出 final evidence_status
- rules_control.py 只保存少量 M0 状态规则，不实现 PolicyEngine 或 Rule Governance
- final status 包含 candidate status、reason_code 和 supporting_evidence_ids
- workflow_trace 记录关键步骤；递归拒绝 hidden/eval metadata
- 不执行 action，不调用广告 API，不实现 T020 Evaluation Harness

修改文件：
- src/adops_agent/control/rules_control.py
- src/adops_agent/control/evidence_gate.py
- src/adops_agent/workflow.py
- tests/test_m0_workflow.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T019_m0_workflow_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_m0_workflow.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 20 passed in 0.17s
- 287 passed in 0.82s

教学复盘：docs/session_reviews/T019_m0_workflow_review.md
新术语：Workflow Runner、EvidenceGate、final evidence_status、workflow_trace
新决策：无，DECISIONS.md 不需要更新
下一步：T020 实现 M0 Evaluation Harness；本轮停止在 T020 之前

---

### Session 2026-06-14 / T018

任务：实现 Report Template 与 Report Verifier 基础版
状态：完成，owner 已验收并正式关闭
所属阶段：M0-E Runbooks / Workflow / Evaluation
对应 SPEC：§5.1 Report 约束；§19.5 Report Writer / Verifier；§28 M0-Step7
对应 ROADMAP：T018

本轮完成：
- 实现 deterministic template Report Writer，不使用 LLM 或 prompt
- 只消费已有 evidence、claims、safe_actions、runbook_trace 和 evidence_status_candidate
- 报告保留输入中的 evidence_id、claim_id、supporting IDs 和 action_id
- supported claim 只原样渲染已有 statement，不新增指标、数值、方向、原因或结论
- unsupported/fallback 场景使用固定保守摘要，并保留 unsupported_pattern
- 实现机械 Report Verifier，检查 evidence/claim/action 引用是否存在
- 拒绝 confirmed root cause、tracking broken、device caused decline 等强因果措辞
- 拒绝危险 action ID/措辞、final evidence_status、hidden/eval metadata
- Writer 返回前必须通过 Verifier；输入和输出均使用 defensive copy
- 不执行 action，不调用 API，不实现 EvidenceGate、PolicyEngine、T019 或 Rule Governance

修改文件：
- src/adops_agent/agent/report_writer.py
- src/adops_agent/agent/report_verifier.py
- tests/test_report_writer.py
- tests/test_report_verifier.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T018_report_writer_verifier_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_report_writer.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_report_verifier.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 17 passed in 0.07s
- 27 passed in 0.09s
- 267 passed in 0.73s

教学复盘：docs/session_reviews/T018_report_writer_verifier_review.md
新术语：deterministic report、Report Verifier、unsupported reference、forbidden claim
新决策：无，DECISIONS.md 不需要更新
下一步：T019 实现 M0 Workflow Runner；本轮停止在 T019 之前

---

### Session 2026-06-14 / T017

任务：实现 Tracking Health Runbook 与 Fallback Runbook
状态：完成，owner 已验收并正式关闭
所属阶段：M0-E Runbooks / Workflow / Evaluation
对应 SPEC：§17 Runbooks；§19 Evidence / Claim；§20 Safe Action；§28 M0-Step6
对应 ROADMAP：T017

本轮完成：
- Tracking Health 固定编排 metric_calculator → data_quality_checker → EvidenceStore → Claim Builder → Action Selector
- reported_conversions=0 且仍有流量/花费时输出 data_quality_blocked 候选状态
- Tracking Health 只表达 reported-conversion data-quality risk，不声明 tracking confirmed broken
- Tracking Health 安全建议来自现有 allowlist，包括 tracking setup、conversion mapping 和预算保护
- Fallback 接收 runtime-visible evidence/claims，处理 unknown、unsupported、low-sample 和 insufficient evidence
- low sample 返回 insufficient_data 候选；其他 unsupported/unknown 返回 needs_human_review 候选
- 无模板支持时保留 unsupported_pattern，不硬生成可报告 claim
- 两个 Runbook 都输出 runbook_trace 和 evidence_status_candidate，但不输出 final evidence_status
- 两个 Runbook 都递归拒绝 hidden/eval metadata
- 不执行 action，不调用 API，不实现 EvidenceGate、PolicyEngine、T018 或 T019

修改文件：
- src/adops_agent/runbooks/tracking_health.py
- src/adops_agent/runbooks/fallback.py
- tests/test_tracking_health_runbook.py
- tests/test_fallback_runbook.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T017_tracking_fallback_runbook_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_tracking_health_runbook.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_fallback_runbook.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 16 passed in 0.12s
- 18 passed in 0.12s
- 223 passed in 0.54s

教学复盘：docs/session_reviews/T017_tracking_fallback_runbook_review.md
新术语：Tracking Health Runbook、Fallback Runbook、safe degradation
新决策：无，DECISIONS.md 不需要更新
下一步：T018；本轮停止在 T018 之前

---

### Session 2026-06-14 / T016

任务：实现 CPA Spike Runbook
状态：完成，owner 已验收并正式关闭
所属阶段：M0-E Runbooks / Workflow / Evaluation
对应 SPEC：§17 Runbooks；§19 Evidence / Claim；§20 Safe Action；§28 M0-Step6
对应 ROADMAP：T016

本轮完成：
- 新增最小 RunbookState，保存 runtime rows、EvidenceStore、claims、safe actions 和 trace
- CPA_SPIKE alert 可由输入提供，或由现有 metric_calculator + anomaly_detector 生成
- 固定编排 metric → alert → driver → data quality → device segment → reliability
- 所有工具结果统一写入独立 EvidenceStore
- 使用已有 Claim Builder 和 Action Selector，未在 Runbook 复制规则
- data-quality risk 返回 tracking 检查、conversion mapping 和预算保护建议
- unsupported driver 返回 observation-window 建议
- 无 CPA_SPIKE alert 或低样本时安全退出，不强行运行后续诊断
- 输出 runbook_trace 和 evidence_status_candidate，但不输出 final evidence_status
- 递归拒绝 hidden/eval metadata
- 不执行 action，不调用 API，不实现 EvidenceGate、PolicyEngine、T017 或 T019

修改文件：
- src/adops_agent/runbooks/cpa_spike.py
- src/adops_agent/control/state.py
- tests/test_cpa_spike_runbook.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T016_cpa_spike_runbook_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_cpa_spike_runbook.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 21 passed in 0.17s
- 189 passed in 0.53s

教学复盘：docs/session_reviews/T016_cpa_spike_runbook_review.md
新术语：Runbook State、runbook_trace、evidence_status_candidate
新决策：无，DECISIONS.md 不需要更新
下一步：T017 实现 Tracking Health / Fallback Runbook；本轮停止在 T017 之前

---

### Session 2026-06-14 / T015

任务：实现 Safe Action Catalog 与 Action Selector
状态：完成，owner 已验收并正式关闭
所属阶段：M0-D Evidence / Claim / Action
对应 SPEC：§20.1 Allowlist 为主；§20.2 MVP Safe Action Catalog；§28 M0-Step5
对应 ROADMAP：T015

本轮完成：
- 使用 configs/action_catalog.yaml 保存 5 个低风险调查/安全保护动作
- loader 用代码内固定 allowlist 再次校验 YAML action IDs
- 拒绝所有 catalog 外动作，即使配置声称其风险低
- 明确拒绝 pause、预算增减、bid 变更、排除 audience 和关闭 ads
- data-quality risk/blocked 时返回 tracking setup、conversion mapping 和预算保护
- unsupported pattern/insufficient signal 时返回 extend_observation_window
- 支持直接消费 runtime data-quality evidence
- action 输出包含稳定 action_id、风险、人工执行标记及 claim/evidence 来源
- 递归拒绝 hidden/eval metadata
- 不输出 final evidence_status、policy decision、claim 或执行结果
- 不调用 API，不执行动作，不实现 Runbook、EvidenceGate、PolicyEngine 或 Rule Governance

修改文件：
- configs/action_catalog.yaml
- src/adops_agent/evidence/action_catalog.py
- src/adops_agent/evidence/action_selector.py
- tests/test_action_selector.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T015_action_selector_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_action_selector.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 28 passed in 0.14s
- 168 passed in 0.41s

教学复盘：docs/session_reviews/T015_action_selector_review.md
新术语：Safe Action、Action Selector、forbidden action
新决策：无，DECISIONS.md 不需要更新
下一步：T016 实现 CPA Spike Runbook；本轮停止在 T016 之前

---

### Session 2026-06-14 / T014

任务：实现 Claim Templates 与 Claim Builder
状态：完成，owner 已验收并正式关闭
所属阶段：M0-D Evidence / Claim / Action
对应 SPEC：§19.3 Claim Schema；§19.4 Claim Templates；§28 M0-Step5
对应 ROADMAP：T014

本轮完成：
- 使用 configs/claim_templates.yaml 声明两种受控 claim template
- 支持 CVR_DROP metric-level driver claim
- 支持 reported-conversion data-quality risk claim
- claim 数值和方向只读取匹配 evidence 的已有字段
- 每条可报告 claim 只绑定输入中真实存在的直接 evidence_id
- 缺失字段、方向错误、未知 pattern、重复 ID 或非法 evidence 时返回 unsupported_pattern
- unsupported_pattern 标记 allowed_in_report=false 并返回清楚原因
- 递归拒绝 hidden/eval metadata
- 不输出 confirmed root cause、final evidence_status、confidence、action 或 action_id
- 不调用 LLM，不实现 Action Selector、EvidenceGate、PolicyEngine 或 Runbook

修改文件：
- configs/claim_templates.yaml
- src/adops_agent/evidence/claim_templates.py
- src/adops_agent/evidence/claim_builder.py
- tests/test_claim_builder.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T014_claim_builder_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_claim_builder.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 22 passed in 0.11s
- 140 passed in 0.32s

教学复盘：docs/session_reviews/T014_claim_builder_review.md
新术语：Claim Template、unsupported_pattern、supporting_evidence_ids
新决策：无，DECISIONS.md 不需要更新
下一步：T015 实现 Safe Action Catalog 与 Action Selector；本轮停止在 T015 之前

---

### Session 2026-06-14 / T013

任务：实现 Evidence Store
状态：完成，owner 已验收并正式关闭
所属阶段：M0-D Evidence / Claim / Action
对应 SPEC：§19.1 Evidence Store；§19.2 Grounding；§28 M0-Step5
对应 ROADMAP：T013

本轮完成：
- 实现普通类实例的 in-memory EvidenceStore
- 支持 add、原子 add_many、get、list_all 和 len
- 要求 evidence 是 dict，且 evidence_id/source_tool 为非空字符串
- duplicate evidence_id 一律拒绝，即使内容相同
- 保持 evidence 插入顺序
- 写入和返回都使用 defensive deep copy
- 递归拒绝 11 个 eval-only/hidden metadata 字段
- 接受 metric/alert/data_quality/segment/reliability 不同 evidence shape
- 不判断 evidence 推理正确性，不合并或重写 ID
- 不生成 evidence_status、confidence、claim 或 action

修改文件：
- src/adops_agent/evidence/evidence_store.py
- tests/test_evidence_store.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T013_evidence_store_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_evidence_store.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 24 passed in 0.05s
- 118 passed in 0.24s

教学复盘：docs/session_reviews/T013_evidence_store_review.md
新术语：Evidence Store、citation hygiene、runtime-visible evidence
新决策：无，DECISIONS.md 不需要更新
下一步：T014 实现 Claim Templates 与 Claim Builder；本轮停止在 T014 之前

---

### Session 2026-06-14 / T012

任务：实现 reliability_scorer
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§13.8 reliability rules；§16.9 reliability_scorer；§28 M0-Step4
对应 ROADMAP：T012

本轮完成：
- 使用 configs/evidence_rules.yaml 保存简单 reliability 配置
- 按 metric-specific baseline/current sample thresholds 检查样本
- data quality normal/insufficient_signal/suspicious 分别约束 reliability
- segment LOCALIZED 与 data quality suspicious 同时出现时记录 tool conflict
- 输出 high/medium/low、确定性 reason_codes 和 supporting_evidence_ids
- malformed/missing evidence 安全降级为 low
- 不读取或继承 T011 local reliability
- 不输出 evidence_status、confidence、claim 或 action
- 不创建 configs/rules/ 或任何 M1.2 Rule Governance 模块
- 不读取 hidden/eval metadata

修改文件：
- src/adops_agent/tools/reliability_scorer.py
- configs/evidence_rules.yaml
- tests/test_reliability_scorer.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T012_reliability_scorer_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_reliability_scorer.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 10 passed in 0.09s
- 94 passed in 0.24s

教学复盘：docs/session_reviews/T012_reliability_scorer_review.md
新术语：global reliability、reason code、tool conflict
新决策：无，DECISIONS.md 不需要更新
下一步：T013 实现 Evidence Store；本轮停止在 T013 之前

---

### Session 2026-06-14 / T011

任务：实现 basic segment_analyzer
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§16.7 segment_analyzer；§28 M0-Step4
对应 ROADMAP：T011

本轮完成：
- 只使用 baseline/current runtime rows
- 只按 device 聚合 clicks 和 reported_conversions
- 使用 baseline CVR 估算 current expected conversions
- 计算每个 device 的 conversion shortfall 和 contribution
- dominant 且样本充分时输出 top_contributor
- low sample、零分母、缺字段、无 shortfall 或贡献接近时返回 INCONCLUSIVE
- 输出本地 basic reliability=medium/low，不实现 T012
- 输出确定性 evidence_id、sample_size 和 contribution_by_device
- 不输出 root cause、confirmed cause、final evidence_status、claim 或 action
- 不读取 eval-only metadata，也不读取其他 segment 维度

修改文件：
- src/adops_agent/tools/segment_analyzer.py
- tests/test_segment_analyzer.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T011_segment_analyzer_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_segment_analyzer.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 9 passed in 0.03s
- 84 passed in 0.16s

教学复盘：docs/session_reviews/T011_segment_analyzer_review.md
新术语：segment contribution、localization、top_contributor
新决策：无，DECISIONS.md 不需要更新
下一步：T012 实现 reliability_scorer；本轮停止在 T012 之前

---

### Session 2026-06-14 / T010

任务：实现 data_quality_checker
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§16.8 data_quality_checker；§17.5 数据质量步骤；§28 M0-Step4
对应 ROADMAP：T010

本轮完成：
- 只消费 runtime-visible metric evidence 和 sample_size
- current conversions=0 且 traffic/spend 活跃时识别 hard failure 风险
- conversions=0 且无 traffic/spend 时返回 insufficient_signal
- baseline 至少 20 conversions、100 clicks 时才判断 partial degradation
- reported CVR 下降至少 50% 时保守标记 suspicious
- suspicious 时仅输出 candidate_status=data_quality_blocked
- 缺失、None、baseline=0 时安全返回 insufficient_signal
- 输出确定性 evidence_id 和 supporting_evidence_ids
- 不输出 final evidence_status、confirmed cause、claim 或 action
- 不读取 true_conversions、ground truth、scenario_id、injection_window 或 hidden driver

修改文件：
- src/adops_agent/tools/data_quality_checker.py
- tests/test_data_quality_checker.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T010_data_quality_checker_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_data_quality_checker.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 12 passed in 0.04s
- 75 passed in 0.15s

教学复盘：docs/session_reviews/T010_data_quality_checker_review.md
新术语：data_quality_status、tracking_suspected、hard failure、partial degradation
新决策：无，DECISIONS.md 不需要更新
下一步：T011 实现 segment_analyzer 基础版；本轮停止在 T011 之前

---

### Session 2026-06-14 / T009

任务：实现 metric_driver_analyzer
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§16.6 metric_driver_analyzer；§28 M0-Step4
对应 ROADMAP：T009

本轮完成：
- 消费 T007 的 CPA/CPC/CVR metric evidence
- 可选消费 T008 CPA_SPIKE alert context
- 使用 `CPA = CPC / CVR` 做指标层拆解
- CPA↑、CVR 明显↓、CPC 稳定时返回 CVR_DROP
- CPA↑、CPC 明显↑且 CVR 未明显↓时返回 CPC_INCREASE
- CPC 和 CVR 都明显变化时返回 MIXED_DRIVER
- 缺失、None、baseline=0 或无明确模式时返回 INCONCLUSIVE
- 输出确定性 evidence_id 和 supporting_evidence_ids
- 不输出 confirmed_cause、evidence_status、claim、action 或业务根因
- 不读取 ground truth、scenario_id、injection_window 或 hidden driver

修改文件：
- src/adops_agent/tools/metric_driver_analyzer.py
- tests/test_metric_driver_analyzer.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T009_metric_driver_analyzer_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_metric_driver_analyzer.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 11 passed in 0.05s
- 63 passed in 0.13s

教学复盘：docs/session_reviews/T009_metric_driver_analyzer_review.md
新术语：metric_driver / 指标层驱动
新决策：无，DECISIONS.md 不需要更新
下一步：T010 实现 data_quality_checker；本轮停止在 T010 之前

---

### Session 2026-06-14 / T008

任务：实现 anomaly_detector
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§13.7 MVP anomaly detection；§13.8 Sample size；§16.5 anomaly_detector；§28 M0-Step3
对应 ROADMAP：T008

本轮完成：
- 消费 T007 metric evidence 并优先查找 CPA evidence
- 使用 current vs baseline 计算 CPA change_pct
- CPA 增幅达到 25% 时生成 CPA_SPIKE
- 25%-49.99% 为 medium，50% 及以上为 high
- baseline/current reported conversions 均至少 20 才允许触发
- 低样本、None、baseline=0 或缺少 CPA evidence 时安全返回 no alert
- recommended_runbook 只返回 `cpa_spike` 字符串，不执行 Runbook
- 不输出 evidence_status、claim、action、confidence 或统计显著性字段
- 不读取 ground truth、scenario_id、injection_window 或 hidden driver

修改文件：
- src/adops_agent/tools/anomaly_detector.py
- tests/test_anomaly_detector.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T008_anomaly_detector_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_anomaly_detector.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 12 passed in 0.10s
- 52 passed in 0.17s

教学复盘：docs/session_reviews/T008_anomaly_detector_review.md
新术语：alert、severity、recommended_runbook、sample_size_status
新决策：无，DECISIONS.md 不需要更新
下一步：T009 实现 metric_driver_analyzer；本轮停止在 T009 之前

---

### Session 2026-06-13 / T007

任务：实现 metric_calculator
状态：完成，owner 已验收并正式关闭
所属阶段：M0-C Tools 层
对应 SPEC：§16.3 Tool 设计表；§16.4 metric_calculator；§21.3 Tool Unit Test；§28 M0-Step2
对应 ROADMAP：T007

本轮完成：
- 分别聚合 baseline_rows 和 current_rows
- 计算 CTR、CPC、CVR、CPA、ROAS 五个基础指标
- 分母为 0 时返回 None，不返回 0 且不抛 ZeroDivisionError
- 每个指标输出确定性 evidence_id 和 source_tool
- sample_size 分别记录 baseline/current 的 impressions、clicks、reported_conversions、cost
- evidence 不包含 change_pct、severity、reliability 或 evidence_status
- 只读取五个指标原始字段，不读取 hidden scenario metadata
- 未实现 T008 anomaly_detector 或其他后续工具

修改文件：
- src/adops_agent/tools/metric_calculator.py
- tests/test_metric_calculator.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T007_metric_calculator_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_metric_calculator.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 6 passed in 0.04s
- 40 passed in 0.11s

教学复盘：docs/session_reviews/T007_metric_calculator_review.md
新术语：CPC、evidence_id、sample_size
新决策：无，DECISIONS.md 不需要更新
下一步：T008 实现 anomaly_detector；本轮停止在 T008 之前

---

### Session 2026-06-13 / T006

任务：实现 blind baseline windowing
状态：完成，owner 已验收并正式关闭
所属阶段：M0-B 数据生成与 baseline
对应 SPEC：§5.1 No leakage / Baseline must be blind；§13.5 Evaluation Leakage Firewall；§13.6 Blind Baseline
对应 ROADMAP：T006

本轮完成：
- 只读取 runtime rows 的 date 字段选择窗口
- current window 取最近 N 个唯一日期
- baseline window 取 current 之前 trailing N 个唯一日期
- 输入无序时先按日期推导并排序输出
- 同一天有多行时保留该日期的全部 rows
- 返回 baseline/current rows 和由 runtime 日期推导的日期元数据
- 日期不足、缺少日期或非法日期时给出明确错误
- 不读取 scenario_id、ground_truth、injection_window 或 hidden driver
- 不计算 CPA/CTR/CVR/ROAS，不实现任何 T007 工具

修改文件：
- src/adops_agent/data/baseline.py
- tests/test_baseline.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T006_blind_baseline_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_baseline.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 10 passed in 0.04s
- 34 passed in 0.09s

教学复盘：docs/session_reviews/T006_blind_baseline_review.md
新术语：补充 current window / baseline window，并强化 blind baseline 定义
新决策：无，DECISIONS.md 不需要更新
下一步：T007 实现 metric_calculator；本轮停止在 T007 之前

---

### Session 2026-06-13 / T005

任务：实现 CPA Spike clean scenario
状态：完成，owner 已验收并正式关闭
所属阶段：M0-B 数据生成与 baseline
对应 SPEC：§12.1 Tier A 纯合成数据；§13.4 Ground truth；§13.5 Evaluation Leakage Firewall；§28 M0-Step1
对应 ROADMAP：T005

本轮完成：
- 复用 T004 clean synthetic rows 生成单一 CPA_SPIKE clean scenario
- 生成连续 baseline window 和 current window
- current window 通过降低 reported conversions 形成明显 CPA 上升
- runtime rows 与 hidden ground truth 分开返回
- ground truth 记录 scenario family/type、窗口边界和 hidden driver
- runtime rows 严格符合 T003 runtime schema，不包含任何场景答案字段
- 固定参数和 seed 时整个场景可复现
- 未实现 T006 blind baseline、anomaly detector 或其他后续模块

修改文件：
- src/adops_agent/data/scenario_generator.py
- tests/test_scenario_generator.py
- PROGRESS.md
- docs/session_reviews/T005_cpa_spike_clean_scenario_review.md

获准但无需修改：
- src/adops_agent/data/synthetic_env.py
- GLOSSARY.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_scenario_generator.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 4 passed in 0.04s
- 24 passed in 0.08s

手动验证：
- seed=42 时 baseline CPA 约 9.96，current CPA 约 23.40，约为 2.35 倍
- runtime 禁止字段交集为空

教学复盘：docs/session_reviews/T005_cpa_spike_clean_scenario_review.md
新术语：无，GLOSSARY.md 不需要更新
新决策：无，DECISIONS.md 不需要更新
下一步：T006 实现 blind baseline 计算；本轮停止在 T006 之前

---

### Session 2026-06-13 / T004

任务：实现最小 Synthetic Env 数据生成
状态：完成，owner 已验收并正式关闭
所属阶段：M0-B 数据生成与 baseline
对应 SPEC：§12.1 Tier A 纯合成数据；§13.1 daily_ad_metrics；§13.5 Evaluation Leakage Firewall；§28 M0-Step1
对应 ROADMAP：T004

本轮完成：
- 使用 `list[dict]` 生成最小 clean synthetic daily_ad_metrics
- 支持指定 campaign 数量、天数、开始日期和随机种子
- 每个 campaign 每天生成一行，行数严格等于 campaign × days
- 填充完整 runtime schema 字段及 ctr/cpc/cvr/cpa/roas
- 每一行都通过 T003 `validate_fields(..., mode="runtime", strict=True)` 校验
- runtime 输出不包含 `true_conversions`
- 固定参数和 seed 时结果可复现
- 未实现异常注入、CPA spike、ground truth、baseline 或后续工具

修改文件：
- src/adops_agent/data/synthetic_env.py
- src/adops_agent/data/metrics_table.py
- tests/test_synthetic_env.py
- PROGRESS.md
- docs/session_reviews/T004_minimal_synthetic_env_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_synthetic_env.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 6 passed in 0.04s
- 20 passed in 0.06s

教学复盘：docs/session_reviews/T004_minimal_synthetic_env_review.md
新术语：无，GLOSSARY.md 不需要更新
新决策：无，DECISIONS.md 不需要更新
下一步：T005 实现 CPA Spike clean scenario；本轮停止在 T005 之前

---

### Session 2026-06-13 / T003

任务：定义 daily_ad_metrics schema
状态：完成
所属阶段：M0-A 项目骨架与基础设施
对应 SPEC：§13.1 统一 daily_ad_metrics 字段；§13.5 Evaluation Leakage Firewall
对应 ROADMAP：T003

本轮完成：
- 定义与 SPEC 顺序一致的 canonical daily_ad_metrics 字段契约
- 区分 runtime-visible 字段和 eval-only 字段
- 明确 true_conversions 仅属于 synthetic/eval，不默认暴露给 runtime
- 实现 required fields、runtime/eval 隔离和可选 strict unknown-field 校验
- strict=False 时允许平台扩展字段，避免永久一刀切拒绝 extra fields
- 未引入 pandas，也未生成任何数据

修改文件：
- src/adops_agent/data/metrics_schema.py
- src/adops_agent/data/__init__.py
- tests/test_metrics_schema.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T003_define_daily_ad_metrics_schema_review.md

测试命令：
- python -m pytest tests/test_metrics_schema.py
- python -m pytest

测试结果：
- 6 passed, 1 warning in 0.06s
- 14 passed, 1 warning in 0.07s

说明：warning 仅为当前沙箱无权写入 .pytest_cache，不影响测试通过或 schema 行为。

教学复盘：docs/session_reviews/T003_define_daily_ad_metrics_schema_review.md
新术语：schema / 数据结构契约（已写入 GLOSSARY.md）
新决策：无，不需要更新 DECISIONS.md
下一步：T004 实现最小 Synthetic Env 数据生成；本轮停止在 T004 之前

---

### Session 2026-06-13 / T002.5

任务：将 AI 工作宪法从 CLAUDE.md 迁移到 AGENTS.md
状态：完成
所属阶段：流程治理迁移，不进入 T003
对应 SPEC：不修改；SPEC.md 仍是唯一产品规格
对应 ROADMAP：T002 与 T003 之间的治理任务

本轮完成：
- 以 AGENTS.md 作为唯一 AI / Codex 工作规则入口
- 删除重复的 CLAUDE.md，避免两套规则漂移
- 更新当前权威流程文件中的入口引用
- 新增迁移 ADR 和 AGENTS.md 术语说明
- 保存 T002.5 教学复盘
- 未修改 SPEC.md、ROADMAP.md 或业务代码

修改文件：
- AGENTS.md
- README.md
- PROGRESS.md
- GLOSSARY.md
- DECISIONS.md
- docs/session_reviews/T002_5_migrate_to_agents_review.md

删除文件：
- CLAUDE.md

测试命令：python -m pytest
测试结果：8 passed in 0.18s
引用检查：git grep -n "CLAUDE.md" .
引用检查结果：仅剩迁移 ADR、T002.5 记录和 T002 历史复盘中的事实记录；当前启动流程不再引用旧入口

教学复盘：docs/session_reviews/T002_5_migrate_to_agents_review.md
新术语：AGENTS.md（已写入 GLOSSARY.md）
新决策：AI 工作宪法迁移到 AGENTS.md（已写入 DECISIONS.md）
下一步：T003 定义 daily_ad_metrics schema；本轮停止在 T003 之前

---

### Session 2026-06-13 / T002

任务：配置 Python 测试环境
状态：完成
所属阶段：M0-A 项目骨架与基础设施
对应 SPEC：§8.1 M0 验收；ROADMAP T002 要求（pytest 能运行、有 smoke test、owner 理解测试机制）
对应 ROADMAP：T002

本轮完成：
- 检查 pyproject.toml 现有 pytest 配置，确认已满足 T002 要求，无需修改
- 确认无需新增 pytest.ini（pyproject.toml 已有等效配置）
- 未修改 tests/test_imports.py（现有 8 个测试全部通过）
- 运行 python -m pytest 验证自动发现测试功能
- 更新 GLOSSARY.md，新增 pytest / smoke test / test discovery / import test 四个术语
- 8/8 tests passed in 0.08s

修改文件：
- GLOSSARY.md（新增 4 个术语）
- PROGRESS.md（本次更新）

未修改文件：
- pyproject.toml（现有配置已满足 T002）
- tests/test_imports.py（无需改动）

测试命令：python -m pytest
测试结果：8 passed in 0.08s

教学复盘：已保存到 docs/session_reviews/T002_configure_pytest_review.md
新术语：pytest、smoke test、test discovery、import test（已写入 GLOSSARY.md）
新决策：无
Git commit：T002: configure pytest environment

---

### Session 2026-06-13 / T001

任务：初始化项目目录结构
状态：完成
所属阶段：M0-A 项目骨架与基础设施
对应 SPEC：§17A.3 模块边界；§21 目录结构
对应 ROADMAP：T001

本轮完成：
- 创建 pyproject.toml 项目配置文件
- 建立 src/adops_agent/ 下 8 个子包（data, tools, evidence, control, runbooks, agent, evaluation + 顶层）
- 每个子包有极简 __init__.py（只含 docstring，无业务逻辑）
- 创建 tests/test_imports.py（8 个 import smoke test）
- 安装开发依赖（pandas, numpy, pyyaml, pytest, pytest-cov）
- 所有 8 个测试通过
- 未创建 analyst/、rules/、configs/、Streamlit、LLM、真实数据相关目录

修改文件：
- pyproject.toml（新增）
- README.md（未修改）
- src/adops_agent/__init__.py（新增）
- src/adops_agent/data/__init__.py（新增）
- src/adops_agent/tools/__init__.py（新增）
- src/adops_agent/evidence/__init__.py（新增）
- src/adops_agent/control/__init__.py（新增）
- src/adops_agent/runbooks/__init__.py（新增）
- src/adops_agent/agent/__init__.py（新增）
- src/adops_agent/evaluation/__init__.py（新增）
- tests/test_imports.py（新增）

测试命令：python -m pytest tests/test_imports.py -v
测试结果：8 passed in 0.10s

教学复盘：已保存到 docs/session_reviews/T001_init_project_structure_review.md
新术语：无
新决策：无
Git commit：T001: initialize project structure

---

## 3. 当前任务

```text
Task ID：T022
任务名称：建立 Rule Catalog Lite + Policy Engine Lite
所属阶段：M1.2 — Rule Governance Lite
状态：未开始；必须等待 owner 验收 T021 并另行批准
```

### T022 前置状态

```text
T021 已完成 provider-neutral Controlled LLM Report Writer。
LLM 只通过 injectable callable 渲染受控报告，失败会 fallback。
本轮没有接真实 API，也没有实现 PolicyEngine 或 Rule Governance。
```

---

## 4. 下一步

下一次 AI coding 会话应执行：

```text
1. 阅读 SPEC.md、AGENTS.md、ROADMAP.md、PROGRESS.md、DECISIONS.md、GLOSSARY.md、SESSION_REVIEW_TEMPLATE.md。
2. 不立刻改代码。
3. 先向 owner 复述当前状态。
4. 提出 T022 Rule Catalog Lite + Policy Engine Lite 的实施计划。
5. 等 owner 批准后再执行。
```

---

## 5. 最近一次任务记录

## Session 2026-06-15 / T021

任务：实现 Controlled LLM Report Writer
状态：完成
所属阶段：M1
对应 SPEC：constrained report writer、schema、verifier、retry/fallback
对应 ROADMAP：T021

本轮完成：
- 严格 9 字段 report schema 与 source consistency 校验
- provider-neutral prompt contract 与 injectable callable client
- schema → Report Verifier → source consistency 固定检查顺序
- bounded retry/repair，失败回退 deterministic template
- 输出 fallback_used、retry_count、verifier_errors
- FakeClient 覆盖 malformed、悬空引用、危险动作、强因果和 final status 篡改
- 不接真实 API/SDK/.env/网络，不进入 T022

修改文件：
- src/adops_agent/agent/llm_report_writer.py
- src/adops_agent/agent/prompts.py
- src/adops_agent/agent/schemas.py
- tests/test_llm_report_writer_schema.py
- GLOSSARY.md
- PROGRESS.md
- docs/session_reviews/T021_llm_report_writer_review.md

测试命令：
- .\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_llm_report_writer_schema.py
- .\my-ad-optimizer\Scripts\python.exe -m pytest

测试结果：
- 11 passed in 0.13s
- 310 passed in 1.13s

教学复盘：
- [x] 已按 SESSION_REVIEW_TEMPLATE.md 完成
- [ ] owner 待验收理解
- [x] 复盘已保存到 docs/session_reviews/T021_llm_report_writer_review.md

新术语：Controlled LLM / schema validation / bounded retry-repair / deterministic fallback
新决策：无，DECISIONS.md 未修改

下一步：T022 Rule Catalog Lite + Policy Engine Lite；本轮不进入 T022

Git commit：`T021: implement controlled LLM report writer`

---

## 6. 最近一次教学复盘状态

```text
最近任务：T021 实现 Controlled LLM Report Writer
复盘状态：已保存到 docs/session_reviews/T021_llm_report_writer_review.md
```

复盘检查项：

```text
[x] 已按照 SESSION_REVIEW_TEMPLATE.md 完成教学复盘
[ ] owner 待验收本轮改动
[ ] owner 待复述本轮模块的输入/输出/作用
[x] Controlled LLM / schema validation / bounded retry-repair / deterministic fallback 已更新到 GLOSSARY.md
[x] 新设计取舍已更新到 DECISIONS.md（本轮无新决策）
[x] 已运行测试并展示输出
[ ] 待 git commit：T021: implement controlled LLM report writer
```

建议以后保存复盘到：

```text
docs/session_reviews/TXXX_task_name_review.md
```

---

## 7. 当前文件结构

预期初始结构：

```text
adops-diagnosis-agent/
  SPEC.md
  AGENTS.md
  ROADMAP.md
  PROGRESS.md
  DECISIONS.md
  GLOSSARY.md
  SESSION_REVIEW_TEMPLATE.md
```

T001 完成后实际结构：

```text
E:\project4-ad-optimizer\
  SPEC.md
  AGENTS.md
  ROADMAP.md
  PROGRESS.md
  DECISIONS.md
  GLOSSARY.md
  SESSION_REVIEW_TEMPLATE.md
  README.md
  pyproject.toml
  src/
    adops_agent/
      __init__.py          (含 __version__)
      data/
        __init__.py
      tools/
        __init__.py
      evidence/
        __init__.py
      control/
        __init__.py
      runbooks/
        __init__.py
      agent/
        __init__.py
      evaluation/
        __init__.py
  tests/
    test_imports.py
```

注意：analyst/、rules/、configs/ 目录未创建（属于 M1.2/M1.5 范围）。

M1.2 后预期新增：

```text
configs/rules/
  rule_registry.yaml
  evidence_status_rules.yaml
  reliability_rules.yaml
  conflict_rules.yaml
  action_relevance_rules.yaml
src/adops_agent/rules/
  rule_registry.py
  rule_loader.py
  rule_linter.py
  policy_engine.py
  rule_diff.py
```

M1.5 / M1.7 / M2 后预期新增：

```text
src/adops_agent/analyst/
  intent_parser.py
  diagnosis_qa.py
  investigation_planner.py
  ambiguity_explainer.py
  evidence_selector.py
  analyst_schemas.py
  analyst_verifier.py
```

---

## 8. 已知问题 / 阻塞

```text
当前无代码阻塞。
需要 owner 决定：使用 pyproject.toml 还是 requirements.txt；推荐 pyproject.toml。
```

---

## 9. Owner 理解状态

当前 owner 需要理解的内容：

```text
1. SPEC.md 是唯一权威规格，并且现在应该使用 本版。
2. AGENTS.md 约束 Codex 和其他 AI coding agent 的开发行为。
3. ROADMAP.md 决定每轮做什么。
4. PROGRESS.md 用于换窗口续上下文。
5. DECISIONS.md 记录为什么这样做。
6. GLOSSARY.md 记录术语。
7. SESSION_REVIEW_TEMPLATE.md 保证每轮开发结束后 owner 能理解本轮所有改动。
8. 本版新增 Rule Governance，不是让规则消失，而是让规则可配置、可测试、可追踪。
9. 本版新增 LLM Analyst，不是让 LLM 决策，而是让 LLM 做受约束交互解释。
```

---

## 10. 更新模板

每轮结束后，把下面模板复制到“最近一次任务记录”中：

```text
## Session YYYY-MM-DD / TXXX

任务：
状态：完成 / 未完成 / 阻塞
所属阶段：M0 / M1 / M1.2 / M1.5 / M1.7 / M2
对应 SPEC：
对应 ROADMAP：

本轮完成：
- 

修改文件：
- 

测试命令：
- 

测试结果：
- 

教学复盘：
- [ ] 已按 SESSION_REVIEW_TEMPLATE.md 完成
- [ ] owner 已理解
- [ ] 复盘已保存到 docs/session_reviews/...

新术语：
- 无 / 已写入 GLOSSARY.md

新决策：
- 无 / 已写入 DECISIONS.md

下一步：
- 

Git commit：
- 
```
