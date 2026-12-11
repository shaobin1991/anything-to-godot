<a id="supported-workflows"></a>

# 支持的工作流

[English](first-usable.md) | 简体中文

根据源格式和所需输出选择工作流。自动工具生成支持范围内的结构并报告诊断；完整游戏迁移还包括项目适配及原版/目标验收。

<a id="inputs-and-outputs"></a>

## 输入与输出

| 源引擎 | 覆盖范围 |
|---|---|
| Cocos2d-x | 部分支持：限定粒子、源码检查及参考移植 |
| Cocos Creator 2.4 | 部分支持：工程检查与静态 2D 场景草稿 |
| Cocos Creator 3.x | 部分支持：工程检查；已导入的 3.3 资产另有限定场景/运行时工具 |
| Unity | 源码辅助工具：外部资产及原生场景/脚本/引用上下文；玩法由 agent 编写 |
| Unreal Engine | 源码辅助工具：外部资产及原生地图/组件/GameMode 上下文；玩法由 agent 编写 |
| LayaAir | 部分覆盖：离线 3.x 检查／静态草稿、限定版本的旧 .ui 适配层及 agent 玩法适配 |
| Egret | 离线 5.x 检查、图片／图集和限定 EUI／EXML 资产，以及 agent 玩法适配 |

安装后的 CLI 提供 `inspect-unity`、`inspect-unreal` 和 `draft-unity-scene`；外部资产导入仍使用独立源码脚本。这些工作流不提供通用整工程转换。准确版本和未覆盖输入以各工作流合约为准。

| 工作流 | 输入 | 输出与范围 |
|---|---|---|
| [源码检查](cocos-source-inspection.zh-CN.md) | 原始 Cocos2d-x 工程 | 源码摘要、方法／类位置及上下文，不生成玩法代码 |
| `inspect-creator` | 支持的 Creator 3.x 或 2.4.x 工程 | 只读的元数据、脚本、资产与引用清单 |
| [Egret 资源工作流](egret-workflow.zh-CN.md) | 常规 Egret 5.x 工程 | 离线入口／资源／源码线索及可编辑 PNG／JPEG／图集资产，不翻译 EXML 或 TypeScript／玩法 |
| [EUI／EXML 资产](egret-exml.zh-CN.md) | Egret 5.x EXML、清单资源及参考尺寸 | 可编辑静态层级、图片／文本／九宫格及状态场景，不生成绑定、主题注入或运行时状态机 |
| `draft-creator2d` | Creator 2.4.x 工程 | Godot 4.7 静态 2D 场景、SpriteFrame 清单、映射及诊断；脚本和运行时行为需要适配 |
| Creator 3.3 场景准备 | 已导入的 Creator 3.3 工程与检查清单 | Godot 4.6.3 场景资产，覆盖限定的 prefab、网格、UI、动画和粒子适配 |
| [粒子资产转换](standalone-tools.zh-CN.md) | 支持的 Cocos2d-x 重力／半径 plist 与纹理 | 可编辑预设、场景和运行时；未覆盖功能单独报告；资产/配置检查不证明轨迹或画面相同 |
| `inspect-laya` | LayaAir 3.x 工程 | 元数据、场景、脚本/资源 UUID 清点及未解析引用，不执行源工程 |
| `draft-laya2d` | LayaAir 3.x 工程及一个 .ls 场景 | 原生 Godot 4.6.3 静态场景、PNG、源映射和诊断，不翻译玩法或动画 |
| [旧版 Laya UI](laya-legacy-ui.zh-CN.md) | 1.7.19.1beta 的 .ui 页面及本地 PNG 皮肤 | 复用静态生成器，隔离版本特定的规范化与切片，不翻译动画或玩法 |
| [参考流水线](sample-pipeline.zh-CN.md) | 固定 Cocos2d-x 源码、参考配置、编译器与 Godot | 一条命令准备工程、新编译原版逻辑、检查目标及可选导出 Web |
| 参考工程准备 | 固定版本的源码与外部配置 | 对应范围内的 Godot 工程和对照工具 |
| Agent 辅助迁移 | 源工程、目标版本和独立输出路径 | Agent 使用工具、skill 和映射补充适配，并报告验证结果 |
| [外部 Unity/Unreal 资产导入](external-engine-assets.zh-CN.md) | 序列化 Unity Assets 或完整 Unreal 布局包、独立后端与 Godot | 源码辅助工具；生成场景资产及诊断，玩法由 agent 适配 |
| [原生 Unity/Unreal 上下文](external-engine-assets.zh-CN.md) | 可信工程、选定场景/地图及匹配的已安装编辑器 | 脚本/组件/引用上下文与 Unreal GameMode/HUD/控制器候选；不翻译玩法 |
| [玩法轨迹](gameplay-traces.zh-CN.md) | 独立、有序的原版/目标观察 | 精确事件/状态对照、显式数值阈值及哈希；未观察行为仍未验证 |

核心命令见[快速开始](quickstart.zh-CN.md)。场景范围见 [Creator 2.4 映射](migration/cocos-creator-24.zh-CN.md)和 [Creator 3.3 规范](../specs/0008-creator-scene-draft.zh-CN.md)。

<a id="requirements"></a>

## 环境要求

- **核心 CLI**：Python 3.11+，安装 wheel 或使用源码发行包；使用标准库运行，不需要 API key。
- **运行 Godot 输出**：使用所选工作流规定的目标版本。
- **Creator 3.3 准备**：另行提供已导入的源工程数据。
- **参考配置**：通过 `ANYTHING_TO_GODOT_VALIDATION_ROOT` 指定[外部验证输入](validation-inputs.zh-CN.md)。
- **Agent 工作**：用户现有的编程 agent，加上[迁移 skill](agent-skill.zh-CN.md)。
- **原生 Unity/Unreal 检查**：匹配的已安装源编辑器及可信输入；工具使用临时副本，不安装编辑器、不编译缺失原生模块。
- **可选浏览器/图像对照**：Playwright、Pillow、浏览器和可运行的原版 Web 构建。

Python 包包含 CLI、Unity/Unreal 原生检查、Unity 静态草稿、可复用运行时适配器及共享 skill 包和安装器。准备脚本、引擎测试与文档由源码发行包提供。

选择引擎前查看[预览版安装与版本边界](preview-release.zh-CN.md)。可选 [SDK 辅助工具](standalone-tools.zh-CN.md#admob-mediation-and-game-center)需要独立供应商配置与设备验收；桌面 mock 不证明原生集成通过。

<a id="prepared-reference-projects"></a>

## 参考工程

参考移植覆盖代码创建 UI、棋盘逻辑、原生物理，以及包含输入、战斗、对象池、音频和特效的 Creator 教程。参考输入独立提供，固定源码、许可和复现命令见[输入合约](validation-inputs.zh-CN.md)。

各引擎的完整案例与验证范围见项目主页的[可玩案例](../README.zh-CN.md#playable-migration-examples)。[LayaAir 官方示例](validation/laya-snake.zh-CN.md)分别记录桌面倾斜模拟与真实传感器验收。

输出目录必须是新路径，并位于源工程与工具目录之外。适配过程中保留映射、诊断和必要声明。

<a id="acceptance"></a>

## 验收

分别验证生成、引擎导入、运行和行为。比较玩法状态、事件时序、所有权和存档；在相同分辨率下比较显示，并通过真实输入路径操作。

每条规则与适配器只覆盖声明的条件。完整游戏还需要完整流程、不同帧率和相关设备验收。方法见[测试指南](testing.zh-CN.md)，未解决差异保留在迁移报告中。

<a id="rights-and-dependencies"></a>

## 权利与依赖

Anything to Godot 采用 [MIT 许可证](../LICENSE)。使用有权处理的源码与资产，保留其声明，并分别核对 SDK 和素材许可。参见[第三方使用说明](third-party.zh-CN.md)。
