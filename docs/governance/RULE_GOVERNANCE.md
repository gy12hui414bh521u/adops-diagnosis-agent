# RULE_GOVERNANCE.md — 分级规则治理说明

本文件说明 本版 对 Rule Governance 的修正：**原则第一天成立，但完整框架不默认第一天实现**。

## 1. 为什么修改

本版 原本把 Rule Registry / Loader / Linter / Policy Engine / Diff Report 都放入 M1.2。这个方向长期正确，但对单人 owner 和早期十几条规则来说可能过度工程。

本版 改成三层：

```text
RG0：M0 必须。集中 if-else，只允许 EvidenceGate / rules_control.py 产生 evidence_status。
RG1-lite：M1.2 默认。少量配置化规则 + PolicyEngine + policy_trace + golden regression。
RG2-full：条件触发。完整 Registry / Linter / Diff Report。
```

## 2. RG2 触发条件

满足任一条件才进入完整规则治理：

```text
active rules > 20；
一周内规则变更 ≥ 3 次；
规则冲突导致 safety tests 失败；
owner 明确选择把 Rule Governance 作为简历展示点。
```

## 3. M0 红线

M0 不得为了“以后会需要”提前创建完整 rules 框架。M0 只需要：

```text
Tool 产 evidence；
Runbook 编排 Tool；
EvidenceGate / rules_control.py 统一给 evidence_status；
测试覆盖 tracking、low sample、safe action 等关键规则。
```

## 4. M1.2-lite 交付物

```text
configs/rules/evidence_status_rules.yaml
configs/rules/action_relevance_rules.yaml
src/adops_agent/rules/rule_loader.py
src/adops_agent/rules/policy_engine.py
tests/test_rule_loader.py
tests/test_policy_engine.py
```

## 5. M1.2-full 交付物（条件触发）

```text
configs/rules/rule_registry.yaml
src/adops_agent/rules/rule_registry.py
src/adops_agent/rules/rule_linter.py
src/adops_agent/rules/rule_diff.py
tests/test_rule_registry.py
tests/test_rule_linter.py
tests/test_rule_diff.py
```

## 6. 大白话总结

```text
先把规则集中，不要散落；
再把最常改的规则配置化；
等规则真的多了、乱了、常改了，再造完整治理工具。
```
