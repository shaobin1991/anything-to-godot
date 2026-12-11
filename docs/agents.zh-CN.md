<a id="agent-entry-point"></a>

# Agent 任务入口

[English](agents.md) | 简体中文

实际执行使用维护中的[迁移 skill](../skills/anything-to-godot/SKILL.md)。本页只导航到权威资料，不复制 skill 或规则台账。人类安装和调用说明见[skill 使用](agent-skill.zh-CN.md)。

<a id="select-the-material"></a>

## 选择资料

| 需要 | 阅读或检查 |
|---|---|
| 发现可执行能力 | `python scripts/dev.py --help`、`python scripts/dev.py engines --json`；[工具合约](../skills/anything-to-godot/references/tools.md) |
| 执行限定迁移 | [Skill](../skills/anything-to-godot/SKILL.md)及[工作流](../skills/anything-to-godot/references/workflow.md) |
| 复用知识 | [知识索引](migration/README.zh-CN.md)、匹配引擎族/子系统，再读版本适配 |
| 处理其他 Creator 版本 | [引擎族复用](migration/cocos-creator-family.zh-CN.md)，相邻版本结论是待核对候选，不自动兼容 |
| 实现工具能力 | 对应[规范](../specs/README.zh-CN.md)、[架构](architecture.zh-CN.md)、实现与测试 |
| 请求审核 | [贡献与审核前检查](../CONTRIBUTING.zh-CN.md#before-requesting-review)、[PR 模板（英文提交模板）](../.github/PULL_REQUEST_TEMPLATE.md) |
| 协调或交接开发 | [范围、状态与交接合约](../CONTRIBUTING.zh-CN.md#coordinate-work-and-leave-a-handoff) |
| 理解外部服务 | [平台接口](platform-services.zh-CN.md)，明确 unavailable/mock/real |
| 记录发现 | [贡献合约](migration-contributions.zh-CN.md)与现有规则 ID |

只读相关分支，需要缺失语义或证据时再跟进链接，不把所有引擎资料一起加载。区分实际能力与候选知识；生成、导入、执行和行为比较是不同状态。

<a id="report-the-outcome"></a>

## 报告结果

注明输入/版本、输出、复用规则 ID、适配、实际检查和缺口。源游戏、目标和证据保留在工具外。遵循 skill 完整约束，本页不替代执行规范。
