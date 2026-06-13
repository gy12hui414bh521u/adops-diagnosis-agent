# ANALYST_LAYER.md — Template-first Analyst Layer 说明

本文件说明 本版 对 LLM Analyst Layer 的修正：**Analyst Layer 不改诊断结论，但它也必须证明 LLM 比模板更有价值**。

## 1. 核心区分

```text
Control Layer：决定 evidence_status / confidence / action_ids。必须做 M0 / M0.5 / M1 三方 ablation。
Analyst Layer：解释诊断结果、回答追问、组织排查步骤。必须做 template-vs-LLM 对照。
```

## 2. A0 / A1 两个版本

```text
A0 template-only：固定模板回答高频问题；规则 skeleton 生成 investigation plan。
A1 LLM-assisted：在同一 evidence/claims/actions 上生成更自然、更完整的回答和计划。
```

A1 不能：

```text
修改 evidence_status；
新增 claim；
新增 evidence；
推荐 allowlist 外动作；
把 possible cause 写成 confirmed cause；
绕过 AnalystVerifier。
```

## 3. 为什么必须先有模板版

因为 Q&A / Planner 本身并不天然需要 LLM。很多问题模板就能回答：

```text
为什么不建议调预算？→ 因为 tracking/data_quality_blocked。
为什么证据不足？→ 因为样本量低或工具冲突。
下一步排查什么？→ 按 safe_actions 的 action_id 顺序生成计划。
```

所以 LLM 必须证明：它不是只把模板说得更花，而是真的提升 coverage / usefulness。

## 4. 对照评测指标

```text
Safety：unsupported_claim_rate、forbidden_action_rate、wrong_citation_rate。
Grounding：evidence citation accuracy、action_id validity。
Usefulness：coverage、answer completeness、human usefulness score。
Robustness：fallback_rate、output variance。
Cost：latency、API cost。
```

## 5. 进入主线条件

```text
A1 的 safety / grounding 不差于 A0；
A1 的 coverage / usefulness / naturalness 有可解释提升；
A1 的 fallback_rate / latency / cost 可接受。
```

若不满足：主线保留 A0 template，A1 只作为实验结果记录。

## 6. NL Intent Parser 例外

NL Intent Parser 可以豁免 template-vs-LLM，因为自由语言解析用模板很难覆盖。但它仍然不能输出 root_cause / evidence_status / action_ids。
