# 0001：离线 CLI 入口

[English](0001-cli-bootstrap.md) | 简体中文

状态：已实现。

## 范围

提供独立 Python CLI 入口和能力发现。要求 Python 3.11+；运行和单元测试使用标准库，发行打包采用 setuptools。各项检查与迁移工作流由独立规范定义；本规范负责帮助、版本报告和引擎能力列表。

包与 CLI 名为 `anything-to-godot`，Python 模块为 `anything_to_godot`，共享 skill 为 `skills/anything-to-godot/` 下的 `$anything-to-godot`。配置使用 `ANYTHING_TO_GODOT` 前缀。

## 行为与验收

| 命令 | 行为 |
|---|---|
| `--help` | 显示真实可用命令，退出 0 |
| `--version` | 显示版本，退出 0 |
| `engines` | 显示引擎状态与可用 CLI 工作流 |
| `engines --json` | stdout 仅输出 JSON，schema_version 为 1，六个引擎均为 status=partial，cli_workflows 列出可用命令，conversion_available=false 表示无通用整工程转换 |
| 无子命令、未知子命令 | 用法错误，退出 2，不产生成功报告 |

列表包含 unity、unreal、cocos-creator、cocos2d-x、layaair、egret。这些发现命令不访问网络、不执行引擎或模型、不修改输入或当前目录、不读取本地私人路径。测试通过独立于工作目录的真实子进程验证模块入口。

## 边界

引擎出现在列表中，不代表能够转换任意工程。可用工作流及其限制见 [CLI 参考](../docs/cli.zh-CN.md)和[预览版范围](../docs/preview-release.zh-CN.md)。新增命令需要已实现的工作流和对应规范；占位命令不得宣称具备转换能力。

Unity 和 Unreal 的 CLI 状态为 `partial`：`inspect-unity`、`inspect-unreal` 调用本地编辑器；`draft-unity-scene` 使用原生上下文生成静态场景。参数及边界见 CLI 参考；这些命令随 wheel 分发，不表示整工程自动转换。

LayaAir 通过 `inspect-laya`、`draft-laya2d`、限定版本的 `draft-laya-ui` 和 agent 指引标为部分覆盖；静态草稿不翻译玩法，合约见规范 0036–0037、0046。Egret 检查、图片资产和 EXML 命令分别遵循规范 0045、0047。
