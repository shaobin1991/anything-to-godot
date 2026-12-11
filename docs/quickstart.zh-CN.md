<a id="quickstart"></a>

# 快速开始

[English](quickstart.md) | 简体中文

使用 Python 3.11+。核心 CLI 不需要第三方运行包或 API key。本指南使用源码目录或解压后的源码发行包，其中包含示例输入和辅助脚本。以下命令在该目录执行，输出放在目录之外。

<a id="install-and-check-the-cli"></a>

## 安装并检查 CLI

```sh
python -m pip install .
anything-to-godot --version
anything-to-godot engines --json
```

安装后的 CLI 与 `python scripts/dev.py` 使用相同命令。wheel 包含共享 skill，但不包含源码示例、仅源码提供的脚本或完整文档，详见[发行内容与安装](preview-release.zh-CN.md#distribution-and-installation)。引擎列表区分已提供的工作流与通用整工程转换。

<a id="draft-a-creator-24-scene"></a>

## 生成 Creator 2.4 场景草稿

```sh
python scripts/dev.py inspect-creator --source /path/to/creator-project --output ../ports/inspection
python scripts/dev.py draft-creator2d --source /path/to/creator-project --output ../ports/scene
```

用 Godot 4.7 打开输出的 `project.godot`。先检查节点/资产映射和诊断，再适配脚本、回调与运行时布局。输出为静态场景草稿，详见 [Creator 2.4 指南](migration/cocos-creator-24.zh-CN.md)。

`inspect-creator` 也能读取支持的 Creator 3.x 工程。已导入的 Creator 3.3 资产及参考移植有独立前提，见[支持的工作流](first-usable.zh-CN.md)。

<a id="work-with-an-agent"></a>

## 配合 agent 使用

通过 `anything-to-godot skill install --agent codex --user`（或 `--agent codebuddy`、`--agent gemini`、`--agent grok`）安装 [anything-to-godot skill](agent-skill.zh-CN.md)，提供工具源码位置、源工程、Godot 版本及独立目标路径。例如：

> 使用 $anything-to-godot。检查 /work/game 下的 Creator 工程，将支持的场景生成到 /work/ports/game，然后依据 API 对照适配其余行为。与原版比较玩法，并报告未解决差异。

Agent 使用相同的 CLI 和[迁移知识](migration/README.zh-CN.md)。保持源工程只读，适配过程中保留输出报告。

<a id="find-another-workflow"></a>

## 查找其他工作流

- [支持的输入与输出](first-usable.zh-CN.md)
- [CLI 参考](cli.zh-CN.md)及 `python scripts/dev.py --help`
- [参考工程输入](validation-inputs.zh-CN.md)
- [开发与测试](../CONTRIBUTING.zh-CN.md)
