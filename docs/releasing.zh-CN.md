# 准备预览版发布

[English](releasing.md) | 简体中文

本指南准备可审阅的候选版本，构建包不等于发布。[预览版合约](preview-release.zh-CN.md)定义已有工作流与排除项，[变更记录](../CHANGELOG.zh-CN.md)列出候选内容。

版本使用常规数字编号：`0.1.0`、`0.1.1`、`0.1.2`，依次迭代。同步更新包版本、变更日志、发布说明和安装示例。“候选”表示审核状态，不使用 `a1` 后缀，也不要求将远端发布标为预发布。


## 固定源码

使用干净的独立检出目录，根目录包含 `pyproject.toml`、`.github/`、`src/`、`docs/`、`scripts/`、`tests/` 和共享 skill。不要发布个人工作区的归档，也不要混入外部参考游戏。保留 MIT 与第三方声明；附带游戏演示前分别核查代码和资产的再分发权限。

完成候选改动并本地提交，记录 Git revision、Python/Godot 版本和外部源文件哈希。修改打包文件后不能继续沿用旧回执。发布标签必须指向已验收的精确提交，版本与 `anything-to-godot --version` 一致。

## 执行验收

```sh
python -m unittest discover -s tests -v
python scripts/check_repository.py
python scripts/check_documentation.py
python scripts/dev.py --version
python scripts/dev.py engines --json
python -m pip install build wheel "setuptools>=77.0.0"
python scripts/build_preview.py --workspace /external/checks/preview
```

构建会生成源码包和 wheel，核对声明与必需文件，检查解包后的文档，并在干净环境离线安装 wheel。自有工作区保留 `dist/`、`build.log`、`artifacts.json`，临时目录自动清理。依赖 Git 索引的内容检查前，必须将候选文件纳入版本管理；源码包白名单和打包回执另行提供文件清单。

设置 `GODOT_BIN` 可执行原生图标检查。匹配版本的引擎验收单独运行。至少一条具有代表性的已安装 wheel／源码包流程应覆盖目标导入和执行、错误对照及人工编辑保护。Agent 编写的参考游戏证明该游戏的迁移结果，不证明通用翻译。源码专用脚本与安装后的 CLI 功能分别报告；基础安装不应依赖外部游戏。

独立仓库 CI 覆盖 Windows/Linux 和 Python 3.11/3.13，支持手动触发并保留候选产物。本地 Windows 通过不等于 Linux CI 通过，记录矩阵结果前需检查实际运行。原生引擎、移动 SDK 和宿主客户端验收与离线 CI 分开。

## 整理审阅材料

在工程外集中保留候选 wheel／源码包、SHA-256 清单、源码回执、精确验证命令及限定结果。关联选定参考流程和已知限制。报告与错误对照应为新结果，并区分失败、跳过和未观察。工具的 MIT 声明不授予外部游戏或美术的许可。

用 [0.1.0 发布说明](releases/0.1.0.zh-CN.md)作为草稿正文。发布前替换候选状态描述，核对附件哈希，完成项目要求的审阅和发布确认。草稿或标签不能描述成已经发布。

确认后再按需建立独立仓库，推送审阅过的提交／标签，检查远端 CI，再创建带验证包及校验和的发布版本。明确仓库可见性和推送目标。本项目构建不会自动创建仓库、发送审核留言、推送标签或上传 PyPI。
