# T021 教学复盘：实现 Controlled LLM Report Writer

## 一、本轮任务总览

任务 ID：T021

所属阶段：M1 — Controlled LLM Report Writer。

对应规格：`SPEC.md` constrained LLM report writer、strict schema、Report Verifier、bounded retry/repair 和 deterministic fallback；`ROADMAP.md` T021。

一句话总结：增加一个可注入的 LLM 报告渲染入口，但所有诊断事实仍由已有 rules-only 系统决定，LLM 越界或格式错误就回退模板报告。

## 二、为什么要做

M0 已能稳定输出结构化报告，但表达完全是固定模板。T021 建立未来接入 LLM 的安全壳：

```text
existing evidence / claims / actions / trace
  -> deterministic report as source contract
  -> injectable LLM client
  -> schema validation
  -> Report Verifier
  -> source consistency
  -> accepted report OR deterministic fallback
```

本轮没有接 DeepSeek 或任何真实 provider。以后 provider adapter 只需实现 callable，不能绕过这些检查。

## 三、修改文件

- `agent/schemas.py`：严格 report 字段、类型和 source consistency。
- `agent/prompts.py`：provider-neutral、安全边界明确的 prompt payload。
- `agent/llm_report_writer.py`：client 注入、解析、重试、校验、fallback 和可观察元数据。
- `tests/test_llm_report_writer_schema.py`：全部使用 FakeClient。
- `GLOSSARY.md`：补充 Controlled LLM、schema、repair、fallback。
- `PROGRESS.md`：记录 T021 完成和 T022 未开始。
- `docs/session_reviews/T021_llm_report_writer_review.md`：本复盘。

7 个文件均在 owner 批准范围内。没有修改 workflow、tools、runbooks、claim/action、EvidenceGate、SPEC、ROADMAP 或 DECISIONS。

## 四、输入与输出

输入：

```python
write_controlled_llm_report(
    llm_client=fake_client,
    evidence=[...],
    claims=[...],
    safe_actions=[...],
    runbook_trace=[...],
    evidence_status="sufficient",
    evidence_status_candidate="sufficient",
)
```

输出：

```python
{
    "report": {...},
    "fallback_used": False,
    "retry_count": 0,
    "verifier_errors": [],
}
```

## 五、核心流程

1. 递归拒绝输入中的 hidden/eval metadata，并 defensive copy。
2. 先用 T018 Writer 生成 deterministic source/fallback report。
3. 构造只含 runtime artifacts、输出合同和 repair errors 的 prompt payload。
4. 调用注入的 callable；接受 mapping 或 JSON string。
5. 严格 schema validation。
6. 调用现有 Report Verifier。
7. 检查 claim/action/evidence/trace/candidate 是否与 source 完全一致。
8. 成功则返回 LLM report；失败可有限重试，耗尽后返回模板 report。

## 六、关键实现解释

### 1. client 与 provider 解耦

```python
LLMClient = Callable[[dict[str, Any]], Any]
```

Writer 不知道 client 是 DeepSeek、其他 provider 还是 FakeClient。它不读取 key，也不发网络请求。

### 2. schema 拒绝额外字段

```python
extra = keys - REPORT_FIELDS
if extra:
    raise ReportSchemaError(...)
```

因此 LLM 添加 final `evidence_status` 或其他自由字段会直接失败。

### 3. artifact 必须完全一致

```python
if report[field] != deterministic_report[field]:
    raise ReportSchemaError(...)
```

LLM 不能新增 claim、替换 action、改 evidence ID 或重写 trace。

### 4. 失败后稳定 fallback

```python
return {
    "report": fallback_report,
    "fallback_used": True,
    "retry_count": max_retries,
    "verifier_errors": verifier_errors,
}
```

无论 LLM 返回坏 JSON、危险动作还是强因果，最终都有安全模板报告。

## 七、测试与结果

命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_llm_report_writer_schema.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

结果：

```text
11 passed in 0.13s
310 passed in 1.13s
```

覆盖：

- 合法 mock JSON 通过；
- malformed JSON/structure fallback；
- unsupported evidence reference fallback；
- dangerous action fallback；
- confirmed root cause fallback；
- final evidence status 篡改失败；
- 首次失败、第二次修复成功；
- 新增/修改 claim 被拒绝；
- prompt 不含 hidden data；
- 无 SDK、API key、`.env` 或网络依赖。

## 八、边界与风险

- 本轮没有真实 LLM，因此没有 latency、cost、provider error 或输出方差数据。
- 为机械保证“不新增事实”，summary 目前非常保守，只能使用已有 claim statement；这限制了语言润色自由度。
- `verifier_errors` 同时保存 schema/source 错误和 Verifier error codes，便于后续观察 fallback 原因。
- DeepSeek 接入必须是后续单独批准任务，并通过 callable adapter 进入，不能把 provider 逻辑写进安全内核。

## 九、owner 需要理解

这个模块像“有严格审稿制度的文字编辑”：可以交稿，但不能改事实，审不过就用原模板。

owner 应能复述：

```text
LLM 不做诊断，只渲染已有结果。
schema 管格式，Verifier 管引用和危险措辞，source consistency 管事实不被改。
重试次数有限，最后一定能 fallback。
当前没有接 DeepSeek，只预留了安全注入接口。
```

## 十、项目原则检查

- LLM earned boundary：只进入报告层，不进入诊断内核。
- evidence-grounded：所有 IDs 和 claim statements 来自输入。
- safe actions：LLM 不能新增或替换 action。
- final status：只能作为上下文，不能出现在报告输出。
- fallback-first：失败不阻塞系统安全出稿。
- scope control：未实现 T022、Analyst、Q&A、Planner、PolicyEngine 或 Rule Governance。

## 十一、下一步

ROADMAP 下一任务是 T022 Rule Catalog Lite + Policy Engine Lite。

本轮停止在 T022 之前，等待 owner 验收和下一轮批准。
