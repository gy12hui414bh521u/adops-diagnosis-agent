# T002.5 教学复盘：迁移 AI 工作宪法到 AGENTS.md

## 一、本轮任务总览

任务 ID：T002.5

任务标题：migrate AI workflow guide to AGENTS.md

所属阶段：流程治理迁移，位于 T002 与 T003 之间。

一句话总结：把项目唯一的 AI 工作规则入口迁移到 `AGENTS.md`，删除重复旧入口，并同步所有当前流程文档。

## 二、为什么要做

后续主要使用 Codex。继续维护面向特定工具命名的旧文件，会让仓库里出现两份相同职责的规则，并产生内容漂移。迁移后：

```text
SPEC.md
  -> 唯一产品规格，决定做什么

AGENTS.md
  -> 唯一 AI 工作规则，决定 coding agent 怎么做
```

两者职责不同，本次没有修改 `SPEC.md`。

## 三、修改内容

新增：

- `docs/session_reviews/T002_5_migrate_to_agents_review.md`：记录本次教学复盘。

修改：

- `AGENTS.md`：继承原核心规则，修正为 Codex / 通用 AI coding agent 措辞。
- `README.md`：将必读规则入口改为 `AGENTS.md`。
- `PROGRESS.md`：记录 T002.5，并更新当前入口、目录结构和 owner 理解项。
- `GLOSSARY.md`：用 `AGENTS.md` 替换旧术语。
- `DECISIONS.md`：新增 ADR-014，记录迁移原因和单一入口原则。

删除：

- `CLAUDE.md`：避免保留重复的 AI 工作宪法。

已检查但未修改：

- `SESSION_REVIEW_TEMPLATE.md`：没有旧入口引用。
- `SPEC.md`：没有要求读取旧入口，且仍是唯一产品规格。
- `ROADMAP.md`：没有旧入口引用。
- `docs/session_reviews/T002_configure_pytest_review.md`：保留当时“未修改旧文件”的历史事实。

本轮超过 5 个文件，是因为 owner 在 T002.5 任务中明确要求同步这些治理文件。

## 四、核心流程解释

本轮没有业务代码。迁移逻辑是：

```text
检查旧入口与所有引用
  -> 确认 SPEC.md / ROADMAP.md 无阻断引用
  -> 修正 AGENTS.md 的通用 agent 措辞
  -> 更新当前权威流程文件
  -> 删除重复旧入口
  -> 运行测试和 git grep
  -> 提交后停止，不进入 T003
```

owner 需要理解：

```text
SPEC.md 管产品范围；
AGENTS.md 管 AI 开发行为；
仓库只保留一份当前 AI 工作宪法；
历史复盘中的旧文件名可以作为历史事实保留。
```

## 五、测试与验证

测试命令：

```bash
python -m pytest
```

测试结果：

```text
8 passed in 0.18s
```

引用检查：

```bash
git grep -n "CLAUDE.md" .
```

引用检查结果：剩余引用仅位于 ADR-014、T002.5 迁移记录和 T002 历史复盘，用于描述迁移或当时事实；当前权威启动流程不再要求读取旧入口。

验收重点：

- Python 测试全部通过。
- 当前权威流程文件不再要求读取旧入口。
- 剩余旧文件名只允许出现在迁移 ADR 或历史复盘中。
- 根目录不存在 `AGENT.MD`、`AGNENTS.md` 或重复工作宪法。

## 六、边界与风险

- 没有修改 `SPEC.md`。
- 没有修改 `ROADMAP.md`。
- 没有进入 T003。
- 没有编写业务代码。
- 没有创建 analyst/、rules/、configs/、LLM、UI 或真实数据内容。
- 历史记录中的旧文件名不是当前流程入口。

## 七、更新记录

- PROGRESS.md：已更新。
- GLOSSARY.md：已更新。
- DECISIONS.md：已新增 ADR-014。
- Session review：已保存到本文件。

## 八、下一步

下一任务仍是 T003：定义 `daily_ad_metrics` schema。本轮完成后停止，不开始 T003。
