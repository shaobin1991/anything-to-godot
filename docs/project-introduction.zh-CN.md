<a id="about-anything-to-godot"></a>

# 关于 Anything to Godot

[English](project-introduction.md) | 简体中文

Anything to Godot 通过转换工具、迁移 skill 和版本化 API 对照，帮助编程 agent 将有源码的游戏工程迁移到 Godot。目标是保留游戏原有的玩法与呈现，并提供可在 Godot 中继续编辑的工程。

## Anything to Godot

项目面向有源码的游戏工程，通过可复用工具、API 模块和 Agent 工作流，支持跨引擎、跨版本的迁移。具体覆盖以维护中的工作流说明为准。

<a id="why-godot"></a>

## 为什么选 Godot？

- **对 AI 友好。** GDScript、文本格式的场景和资源，方便 agent 直接阅读、修改和审查。[命令行与 headless 工作流](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)也方便它导入、运行检查和导出工程。
- **开源，遇到问题能追到底。** Godot 采用 [MIT 许可](https://godotengine.org/license/)，引擎怎么实现的可以直接看，需要的工具能力也可以自己补。
- **够小，也够轻。** 编辑器紧凑、独立，方便在本地准备移植工程、反复运行验证。少折腾一点环境，早点把游戏跑起来。

当前引擎覆盖与版本边界见[支持的工作流](first-usable.zh-CN.md)。本项目采用 [MIT 许可](../LICENSE)，源游戏和第三方组件保留各自条款。
