# T023.8 教学复盘：Controlled DeepSeek Adapter

## 一、本轮任务总览

任务 ID：T023.8

任务类型：给 T021 Controlled LLM Report Writer 增加可选 provider transport。

所属阶段：M1 Controlled LLM Report Writer 的 provider 扩展，不进入
Analyst Layer。

一句话总结：让现有受控报告生成器可以选择调用 DeepSeek-compatible API，
但 provider 只负责传输，不能获得诊断权。

## 二、为什么要做

T021 已经完成严格的：

```text
prompt contract
  -> schema validation
  -> Report Verifier
  -> source consistency
  -> bounded retry
  -> deterministic fallback
```

它之前只接受 fake/mock callable，没有真实 provider adapter。本轮补上最薄的
DeepSeek-compatible transport，使真实 provider 将来可以被显式选择，同时
不改变 T021 的安全结构。

## 三、对应规格与路线图

- 对应 SPEC：LLM 只做自然语言报告渲染，不计算指标或控制诊断。
- 对应 ROADMAP：T021 的可选 provider 补充，不改变正式任务状态。
- T024 与 T026 均未进入。

## 四、修改文件

新增：

- `src/adops_agent/agent/providers/__init__.py`
- `src/adops_agent/agent/providers/deepseek_adapter.py`
- `tests/test_deepseek_adapter.py`
- `docs/session_reviews/T023_8_deepseek_adapter_review.md`

修改：

- `README.md`
- `docs/DEMO_GUIDE.md`
- `PROGRESS.md`

没有修改：

- T021 的 `llm_report_writer.py`、`schemas.py`、`report_verifier.py`；
- workflow、EvidenceGate、Policy Engine；
- tools、runbooks、evidence、configs；
- `pyproject.toml`，因此没有新增依赖；
- `SPEC.md`、`ROADMAP.md`、`DECISIONS.md`；
- `GLOSSARY.md`，现有 Controlled LLM、schema、fallback 术语已足够。

## 五、输入与输出

### 输入

adapter 接收 T021 已构造好的 prompt dict：

```python
adapter(prompt)
```

配置包括：

- `api_key`
- `base_url`
- `model`
- `timeout`
- `transport`

除 `api_key` 外都有安全默认值；所有配置都可注入。环境变量仅支持：

```text
DEEPSEEK_API_KEY
DEEPSEEK_BASE_URL
DEEPSEEK_MODEL
```

不读取 `.env` 文件。

### 输出

adapter 只返回：

```text
choices[0].message.content
```

它不返回 status，不创建 evidence，不创建 claim，不创建 action。

## 六、核心流程

```text
T021 controlled prompt
  -> DeepSeekAdapter
  -> configurable transport
  -> provider response content
  -> T021 schema validation
  -> Report Verifier
  -> source consistency
  -> accepted report or deterministic fallback
```

adapter 自己不判断 content 是否正确。判断仍由 T021 完成。

## 七、关键实现解释

### 1. Callable contract

```python
def __call__(self, prompt: dict[str, Any]) -> str:
```

这让 `DeepSeekAdapter` 可以直接作为 `llm_client` 注入
`write_controlled_llm_report`，不需要修改 T021。

### 2. Injectable transport

```python
Transport = Callable[[str, dict[str, str], bytes, float], Any]
```

测试使用 `FakeTransport` 捕获 URL、headers、body 和 timeout。默认测试完全
不会进入 `urlopen`，所以不会产生费用或依赖网络。

### 3. Safe provider errors

```python
class DeepSeekAdapterError(ValueError):
```

T021 已捕获 `ValueError` 并进入 retry/fallback。adapter 不需要绕过或重写
安全链，provider error、malformed response 和 transport error 都能安全降级。

## 八、请求结构

adapter 构造 DeepSeek-compatible chat-completions 请求：

```text
POST {base_url}/chat/completions
Authorization: Bearer <key>
Content-Type: application/json
```

body 包含：

- configurable model；
- 一个序列化 controlled prompt 的 user message；
- JSON object response format；
- `stream=false`；
- `temperature=0`。

这些字段只控制 provider 传输和输出形式，不包含新诊断规则。

## 九、测试覆盖

专项测试覆盖：

- 缺 API key 时请求前失败；
- URL、headers、model、timeout、body 正确；
- 环境变量配置；
- mapping、JSON bytes 和 content 解析；
- provider error；
- malformed response；
- transport error；
- callable 注入 T021；
- 合法 report 仍经过 T021；
- 非法 report 使用 deterministic fallback；
- provider error 使用 deterministic fallback；
- adapter 不包含 hidden/eval 字段或业务决策模块；
- 默认测试不调用真实网络；
- 没有新增 SDK 或 HTTP 依赖。

运行命令：

```powershell
.\my-ad-optimizer\Scripts\python.exe -m pytest tests/test_deepseek_adapter.py
.\my-ad-optimizer\Scripts\python.exe -m pytest
```

专项结果：

```text
15 passed
```

full suite 结果：

```text
375 passed in 1.35s
```

## 十、安全边界

adapter 不能：

- 计算 CPA、CVR 或其他指标；
- 选择 runbook；
- 修改 diagnosis；
- 查看 hidden/eval metadata；
- 新增或修改 evidence；
- 新增或修改 claim；
- 新增或修改 action；
- 修改 final `evidence_status`；
- 绕过 schema、Verifier 或 fallback；
- 自动执行广告动作。

真实调用是 optional，可能产生 provider 费用。默认测试和标准 demo 不需要
API key，也不会发起真实调用。

## 十一、owner 应能复述

```text
DeepSeekAdapter 像翻译和快递层：它把受控 prompt 发给 provider，再把 content
交回 T021。报告能不能用，仍由 schema 和 Verifier 决定；失败就回退模板。
```

## 十二、更新记录

- `PROGRESS.md`：已更新。
- `DECISIONS.md`：不需要更新，没有改变系统决策权。
- `GLOSSARY.md`：不需要更新。
- 教学复盘：已保存到本文件。

## 十三、下一步

本轮提交后停止。不会自动进行真实 API 调用，也不会进入 CLI、T024、T026
或 Analyst Layer。
