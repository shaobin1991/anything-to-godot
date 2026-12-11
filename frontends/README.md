# Product interfaces

English | [简体中文](README.zh-CN.md)

The maintained interface is the Python [CLI](../docs/cli.md), implemented in `src/anything_to_godot/`. The portable [migration skill](../docs/agent-skill.md) guides an existing agent through the same commands and knowledge. Source-checkout [helper scripts](../docs/standalone-tools.md) provide additional scoped workflows.

No Godot editor plugin, standalone desktop interface, migration MCP server or model service is implemented. This directory is not a runnable Godot plugin. Interface extensions must use the existing conversion core and preserve its reports, input/output isolation and failure contracts; see [architecture](../docs/architecture.md).
