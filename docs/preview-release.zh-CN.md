<a id="preview-scope-and-acceptance"></a>

# 版本范围与验收

[English](preview-release.md) | 简体中文

首个版本为 `0.1.0`，提供确定性转换工具、限定范围的 Godot 适配器和可移植迁移 skill。通用整游戏转换仍由 agent 辅助完成。生成结果须审阅，并与原版验证。

<a id="distribution-and-installation"></a>

## 发行内容与安装

源码发行包包含文档、脚本、skill、夹具和 CLI 开发内容。wheel 安装 CLI、原生 Unity／Unreal 检查辅助工具、Unity 静态草稿、运行时适配器及共享 skill 安装器／文件包；源码目录专用脚本和外部参考游戏不会安装成命令。两种发行包均包含项目 MIT 许可及所需的已捆绑组件声明。

从解压的源码包开始，可按需创建独立虚拟环境，安装项目并检查入口：

```sh
python -m pip install .
anything-to-godot --version
anything-to-godot engines --json
python scripts/check_documentation.py
```

需要 Python 3.11+。能力发现、离线检查和静态草稿使用标准库，不需要 API key。原生 Unity／Unreal 检查需要匹配的源编辑器；`run-sample` 需要 C++ 编译器和 Godot，Web 导出另需匹配模板。[Skill](agent-skill.zh-CN.md)安装到 agent 宿主，浏览器／图像比较按各自文档准备依赖。

<a id="capability-boundaries"></a>

## 能力边界

可用输入、输出、版本和限制统一见[支持的工作流](first-usable.zh-CN.md)。安装说明见[快速开始](quickstart.zh-CN.md)，宿主配置见[Agent 安装与使用](agent-skill.zh-CN.md)。

支持范围遵循所选工作流的精确版本。Godot 4.6.3 检查不能证明 4.7 或原生 SDK 兼容。贴近源结构和 Godot 原生组织是迁移选择；自动场景草稿并未为每种引擎实现全部选择。

发行验收使用各工作流声明的基线。定制 Godot 构建属于可选验证后端，不是安装包前提，也不替代既有基线。其编辑器、原生依赖和导出应用需要按配套构建来源分别检查。编辑器或 headless 轨迹通过，不代表导出应用已兼容。

自动输入注入、合成音频清理和静态图像检查各有范围。真实键盘/设备输入、硬件声音/延迟及完整显示适配需要独立验收，见[测试说明](testing.zh-CN.md)。未覆盖结构和未解决的玩法差异必须保留为明确排除项或失败，不能计为移植完成。

可选原生[物理参考](migration/cocos2dx-physics.zh-CN.md)仍属实验性内容：有界位置回归通过，并未解决严格速度/接触时序差异。它不属于本版本已验收的物理等价结果；评估依赖物理的移植时，必须保留这些失败。

<a id="diagnostics-and-manual-work"></a>

## 诊断与人工适配

改草稿前读取源位置、规则 ID、映射和版本前提。粒子 `uncovered` 表示转换器缺少实现，与无效输入、执行失败分开。空实现不能证明玩法等价。

报告区分生成、引擎执行和行为比较。未解决的逻辑/时序/生命周期问题保留为失败；细微显示差异可在验收范围内记录。记录实际源/后端、目标版本、输入及执行检查，参见[测试](testing.zh-CN.md)。

<a id="reproducible-release-checks"></a>

## 可复现发行检查

构建工具检查解包后的源码文档及 wheel 内容，创建干净临时环境，离线安装 wheel 并执行能力发现及源码／资产检查；该检查移除私人输入环境变量，临时环境与中转内容一同清理。CI 复用这些发行检查，与可选引擎对照分开执行。

执行离线测试与文档检查，仅对需要的参考检查配置外部输入。声明运行支持时执行对应 Godot/源对照并保留真实结果；导出应用与编辑器/无界面脚本运行分开测试。

构建环境需要 `build`、`wheel` 及满足 `pyproject.toml` 的 setuptools：

```sh
python scripts/build_preview.py --workspace /work/checks/preview-build
```

固定自有目录保留 `dist/`、`artifacts.json`、`build.log`，`work/` 中转内容即使失败也清理；不要放人工成果。源码包包含可复用夹具与工具文档；不包含源游戏、SDK 二进制或生成工程。

候选版本要求干净环境 wheel 安装、源码包完整、能力发现准确、用户编辑受保护、失败诊断可用及相关运行检查通过。仅参考工程成功不会扩大为任意游戏支持。发布、源/资产再分发及目标设备验收是独立步骤。
