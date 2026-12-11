<a id="product-interfaces"></a>

# 产品接口

[English](README.md) | 简体中文

维护中的入口是 Python [CLI](../docs/cli.zh-CN.md)，实现位于 `src/anything_to_godot/`。可移植[迁移 skill](../docs/agent-skill.zh-CN.md)指导现有 agent 使用相同命令和知识；源码目录中的[辅助脚本](../docs/standalone-tools.zh-CN.md)提供其他限定工作流。

当前未实现 Godot 编辑器插件、独立桌面界面、迁移 MCP 服务或模型服务，本目录不是可运行的 Godot 插件。扩展接口应复用现有转换核心，保留报告、输入/输出隔离及失败合约，详见[架构](../docs/architecture.zh-CN.md)。
