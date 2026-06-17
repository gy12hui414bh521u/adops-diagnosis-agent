# External Reuse and Integration Plan

> 本文件说明如何参考、复用或接入外部项目。默认原则：不直接复制代码，优先复用产品形态、输出格式和能力边界。

---

## 1. 复用分级

### Level 0 — Reference Only

只在文档中引用作为参考，不接入代码。

适用：

```text
项目定位参考
功能边界参考
README / demo 组织方式参考
```

### Level 1 — Product Shape Reuse

复用“能力模型”和“交付形态”，自己重新实现。

例子：

```text
CSV 输入 → 分析结果 CSV → Markdown 报告 → 策略建议
Keyword workflow → campaign structure → spreadsheet output
Skill Hub → 多能力入口
Creative agent → brief generation
```

### Level 2 — Optional Connector

把外部项目作为可选 connector。

要求：

```text
默认测试不依赖外部项目；
没有账号/key 时跳过；
不能影响主线；
输出必须转成项目内部 schema；
不能引入真实 action execution。
```

### Level 3 — Direct Code Import

直接引入外部代码。

必须满足：

```text
license 明确且兼容；
代码稳定；
接口可测试；
保留 attribution；
默认离线测试可通过；
owner 单独批准。
```

默认不做 Level 3。

---

## 2. 参考项目清单

### 2.1 facebook-ads-analyzer

- GitHub: https://github.com/liangdabiao/facebook-ads-analyzer
- 可参考：
  ```text
  Facebook Ads Manager CSV 导入；
  根据 objective 使用不同分析规则；
  输出 results.csv / analysis_report.md / strategy_proposal.md；
  面向运营者的报告结构。
  ```
- 不可直接继承：
  ```text
  increase budget / pause ads 这类高风险动作建议；
  没有 safe action allowlist 的建议；
  未经过本项目 verifier 的报告结论。
  ```
- 推荐复用级别：Level 1。

### 2.2 amz-ads-keyword-architect

- GitHub: https://github.com/Derek95king/amz-ads-keyword-architect
- 可参考：
  ```text
  Amazon Ads keyword workflow；
  Skill 文档组织方式；
  keyword → campaign architecture → Excel/飞书交付形态；
  “缺数据不虚构数值”的边界。
  ```
- 不可直接继承：
  ```text
  未经 license check 的 prompt / 代码；
  自动化生成真实 campaign 架构后直接执行；
  无数据验证的 ACOS/CTR/CVR 假设。
  ```
- 推荐复用级别：Level 1；后期可做 optional skill connector。

### 2.3 claudesdk-amazon-skills-chat / amazon chat hub 类项目

- 示例：
  ```text
  https://github.com/liangdabiao/claudesdk-amazon-chat
  https://github.com/liangdabiao/claudesdk-amazon-skills-chat
  ```
- 可参考：
  ```text
  多 skill hub 的产品形态；
  WebSocket + Agent SDK + 多技能；
  自然语言对话调用不同运营技能。
  ```
- 当前不做：
  ```text
  React/Express/WebSocket 全栈；
  Claude SDK 绑定；
  MCP 实时接口；
  Amazon seller 全链路功能。
  ```
- 推荐复用级别：Level 0-1。

### 2.4 agentic-ai-advertisement-generator

- GitHub: https://github.com/christiananpp/agentic-ai-advertisement-generator
- 可参考：
  ```text
  content generation agent；
  creative concept generation；
  multi-agent roles；
  Streamlit demo 思路。
  ```
- 当前不做：
  ```text
  CrewAI 重框架；
  多 Agent 自由协作；
  图片/视频生成；
  无诊断触发的自由创意生成。
  ```
- 推荐复用级别：Level 0-1。

### 2.5 Meta Ads Analyzer 类项目

- 示例：https://github.com/mathiaschu/meta-ads-analyzer
- 可参考：
  ```text
  Meta Ads performance report analysis；
  Learning Phase / Auction Overlap / Pacing / Creative Fatigue 等平台机制；
  MCP/API connector 作为后期可选方向。
  ```
- 当前不做：
  ```text
  真实 Meta API 连接；
  live campaign data；
  action execution。
  ```
- 推荐复用级别：Level 0-2，只有后期做 connector 时才考虑。

### 2.6 Amazon-Skills by Nexscope / MarketplaceAdPros

- 示例：
  ```text
  https://github.com/nexscope-ai/Amazon-Skills
  https://github.com/MarketplaceAdPros/skill-amazon-ads
  ```
- 可参考：
  ```text
  Skill pack 的目录结构；
  Amazon ads keyword/listing/review skill；
  可选 MCP connector 的设计。
  ```
- 风险：
  ```text
  可能涉及真实账号权限、bid/budget recommendation、外部 MCP。
  ```
- 推荐复用级别：Level 0-2。

---

## 3. 可复用能力映射

| 外部能力 | 本项目对应模块 | 复用方式 |
|---|---|---|
| Facebook CSV analysis | PlatformReportAdapter | 自己实现字段 mapping；参考报告结构 |
| Objective-based scoring | ImportedReportReviewRunbook | 只作为 signal，不作为动作执行依据 |
| Keyword campaign architecture | KeywordIntentAnalyzer / CreativeBrief | 参考 workflow 和 output，不直接复制 |
| Skill Hub | InsightOrchestratorAgent | 参考多能力编排，不上复杂 web app |
| Creative generation | CreativeBriefGenerator | 只生成 brief，不生成投放动作 |
| Real API/MCP connector | Future optional connector | 当前不做，必须 default-off |

---

## 4. License review checklist

如果未来要直接引入任何代码：

```text
[ ] license 类型明确
[ ] 是否允许商业/修改/再分发
[ ] 是否需要保留 attribution
[ ] 是否引入网络/API/key/账号依赖
[ ] 是否与本项目 MIT license 冲突
[ ] 是否可以放入 optional connector
[ ] 是否有独立测试
[ ] owner 明确批准
```

---

## 5. 当前建议

下一阶段默认采用：

```text
Level 0-1：参考能力与输出形态，自己实现轻量版本。
```

不建议马上做：

```text
git submodule
pip install 外部广告项目
runtime 调用外部 repo
复制外部 prompt / 代码
接真实广告 API / MCP
```
