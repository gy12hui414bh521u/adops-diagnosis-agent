# T058 Session Review: Example Gallery + Human-readable Demo Walkthrough

## 1. Task
T058 — Example Gallery + Human-readable Demo Walkthrough

## 2. Why
The project had complete engineering and test coverage, but GitHub visitors and interviewers could not quickly understand what the system does, what the input data looks like, what evidence is produced, or why each diagnosis path is chosen. The existing demo output was a verification summary, not a human-readable walkthrough. This task makes the project accessible to newcomers in 5 minutes.

## 3. SPEC / ROADMAP Reference
Not a SPEC feature task. This is a post-release usability task following T057.

## 4. Changed Files
- `examples/README.md` (new) — overview, quick start, caveats
- `examples/01_run_builtin_demo.py` (new) — runs 3 golden cases, prints summary
- `examples/02_run_single_case_with_evidence.py` (new) — single case evidence walkthrough with --case flag
- `examples/03_generate_html_preview.py` (new) — generates HTML preview with --output flag
- `examples/04_optional_llm_report.py` (new) — explains LLM boundary, no real provider call
- `examples/sample_outputs/cpa_spike_walkthrough.md` (new) — CPA spike case walkthrough
- `examples/sample_outputs/tracking_risk_walkthrough.md` (new) — tracking risk case walkthrough
- `examples/sample_outputs/fallback_low_sample_walkthrough.md` (new) — low sample case walkthrough
- `README.md` (updated) — added Quick Examples section near top
- `docs/DEMO_GUIDE.md` (updated) — added Examples-Driven Demo Path section
- `PROGRESS.md` (updated) — T058 entry

## 5. Role of Each File
- `examples/01_run_builtin_demo.py`: Entry point — runs deterministic demo, prints case summaries
- `examples/02_run_single_case_with_evidence.py`: Main walkthrough — input, evidence, claims, actions, plain-language explanation per case
- `examples/03_generate_html_preview.py`: Generates static HTML, warns about not committing artifacts
- `examples/04_optional_llm_report.py`: Explains LLM safety boundaries without making any provider call
- `examples/sample_outputs/*.md`: Human-readable walkthroughs explaining each case's input, diagnosis logic, and safety design
- `README.md Quick Examples`: Reduces time-to-first-understanding for GitHub visitors
- `DEMO_GUIDE.md Examples-Driven Demo Path`: Interview/review recommended order starting from examples

## 6. Core Flow
1. `01_run_builtin_demo.py`: calls `build_demo_summary()`, prints per-case runbook/status/actions
2. `02_run_single_case_with_evidence.py`: calls `build_demo_summary(verbose=True)`, shows input metrics, alert evidence, driver analysis, data quality, reliability, claims, actions, plain-language explanation
3. `03_generate_html_preview.py`: calls `generate_review_html()`, writes to temp or custom path, warns about git
4. `04_optional_llm_report.py`: prints boundary explanation only, no import of DeepSeek adapter, no network call

## 7. Key Design Decisions
- All examples use existing public APIs (`build_demo_summary`, `generate_review_html`), no new src/ code
- `02_run_single_case_with_evidence.py` uses `build_demo_summary(verbose=True)` to get evidence detail — this avoids needing to call `run_m0_workflow` directly with runtime_rows
- `04_optional_llm_report.py` never imports DeepSeek adapter, never makes a real provider call — even `--real-provider` flag only prints a warning
- CPA spike walkthrough uses `evidence_status = sufficient` (correct per demo output), not `data_quality_suspicious then confirmed`
- All walkthrough docs explicitly state "built-in synthetic data, not real advertising metrics"

## 8. Input
- Built-in golden cases from `load_golden_cases()` / `build_demo_summary()`
- No external data, no API keys, no network calls

## 9. Output
- Human-readable terminal output explaining each case
- Static HTML file (generated, not committed)
- LLM boundary explanation (text only, no provider call)

## 10. How to Test
```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest
.\my-ad-optimizer\Scripts\python.exe examples\01_run_builtin_demo.py
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py
.\my-ad-optimizer\Scripts\python.exe examples\02_run_single_case_with_evidence.py --case 1
.\my-ad-optimizer\Scripts\python.exe examples\03_generate_html_preview.py --output review_preview.html
Remove-Item review_preview.html
.\my-ad-optimizer\Scripts\python.exe examples\04_optional_llm_report.py
git status --short
```

## 11. Test Results
- Full suite: **839 passed, 6 skipped** in 4.21s
- Example 01: 3/3 cases passed, human-readable summary
- Example 02 (default): CPA spike case with evidence, claims, explanation
- Example 02 (--case 1): tracking_risk case with data quality walkthrough
- Example 03: HTML preview created (2710 bytes), cleaned up
- Example 04: boundary explanation printed, no real provider call

## 12. Edge Cases
- `02_run_single_case_with_evidence.py --case` accepts 0, 1, 2; argparse validates
- `03_generate_html_preview.py` defaults to temp file if --output not specified
- `04_optional_llm_report.py --real-provider` disabled by design; does not call provider
- All examples work without any API key or network access

## 13. Concepts Owner Should Understand
- **Examples**: runnable Python scripts that demonstrate the system without setup
- **Walkthrough**: plain-language explanation of each case's input, evidence, and diagnosis
- **LLM boundary**: what the LLM layer can and cannot do (render report text only, not change diagnosis)
- **Safety degradation**: when data is unreliable or insufficient, the system says so instead of guessing

## 14. Owner Should Be Able to Recount
- Why examples were needed: demo output was a verification summary, not human-readable
- What each example does: 01=summary, 02=evidence walkthrough, 03=HTML preview, 04=LLM boundary explanation
- Why CPA spike walkthrough says `sufficient` not `confirmed`: metric-level observation, not confirmed root cause
- Why tracking risk blocks budget changes: data quality is suspicious, action on bad data is dangerous
- Why low sample recommends observation: do not force diagnosis from weak evidence
- No src/ or tests/ were modified

## 15. Next Steps
- Stopped; awaiting owner direction for next phase