<a id="api-and-behavior-mappings"></a>
<a id="migration-knowledge"></a>

# API 与行为对照

[English](README.md) | 简体中文

先确定源引擎和版本，再查子系统、类和成员。每条对照说明源定义、Godot 实现或替代方案、语义差异和验证范围。缺少覆盖表示未知，不代表 Godot 缺少该功能。

<a id="available-records"></a>
<a id="cocos2d-x"></a>

## Cocos2d-x

| 参考 | 范围 |
|---|---|
| [API 参考](cocos2dx.zh-CN.md) | 源子系统、类和成员层级 |
| [基础配方](cocos2dx-foundations.zh-CN.md) | 入口、循环、坐标、显示、UI、3D、存储、网络与资源所有权 |
| [2D 物理](cocos2dx-physics.zh-CN.md) | 单位、积分、形状、材质、接触与拖拽 |
| [粒子 plist 规则](../standalone-tools.zh-CN.md#plist-position-and-parameter-rules) | 发射器位置、参数和内嵌纹理 |

<a id="cocos-creator"></a>

## Cocos Creator

| 参考 | 范围 |
|---|---|
| [引擎族与版本选择](cocos-creator-family.zh-CN.md) | 共享语义与版本特定扩展 |
| [基础配方](cocos-creator-foundations.zh-CN.md) | 按源 API 组织的核心子系统 |
| [Creator 2.4](cocos-creator-24.zh-CN.md) | 元数据、静态二维场景草稿、UI 与运行时适配 |
| [Creator 3.4 适配](cocos-creator-34.zh-CN.md) | CPU 粒子形状出生及限定 Cannon.js／GodotPhysics 配置 |
| [Creator 3.3](cocos-creator.zh-CN.md) | Prefab、网格、相机、动画、文本与粒子 |
| [早期 Creator 版本](cocos-creator-legacy.zh-CN.md) | 应用管理的 Chipmunk 物理与所有权 |

<a id="unity"></a>

## Unity

| 参考 | 范围 |
|---|---|
| [Sprite 渲染](unity-sprites.zh-CN.md) | 限定版本的像素几何、平面变换及原生上下文静态草稿 |
| [UI 布局](unity-ui.zh-CN.md) | 受控 Overlay 框架／文本快照，明确字体与运行时缺口 |
| [2D 物理数值规则](foundations.zh-CN.md#physics-backend-semantics) | 形状坐标、后端语义和限定 float32 几何，不自动转换物理 |

<a id="unreal-engine"></a>

## Unreal Engine

| 参考 | 范围 |
|---|---|
| [原生上下文与外部资产](../external-engine-assets.zh-CN.md) | 选定地图／Actor／组件上下文及后端资产约定，不提供通用蓝图／C++ 翻译 |
| [移植方法](unreal.zh-CN.md) | 有效默认值、挂接／相机变换、输入归属、源绘制及证据边界 |
| [参考案例集](../validation/showcase-expansion.zh-CN.md) | Agent 适配案例及证据边界，尚未维护完整引擎 API 参考 |

<a id="layaair"></a>

## LayaAir

| 参考 | 范围 |
|---|---|
| [限定版本的 API 映射](layaair.zh-CN.md) | 初始化、帧／时间循环、2D 变换、层级、命中检测、数值状态及输入替代 |
| [旧版 UI 草稿](../laya-legacy-ui.zh-CN.md) | 独立的 1.7.19.1beta 格式适配层复用共享静态生成器，不代表全版本兼容 |
| [官方参考记录](../validation/laya-snake.zh-CN.md) | 示例专用证据，与可复用规则分开维护 |

<a id="egret"></a>

## Egret

| 参考 | 范围 |
|---|---|
| [Egret 移植方法](egret.zh-CN.md) | 入口、资源、显示树、输入／更新流程及限定图集帧映射 |
| [资源工具](../egret-workflow.zh-CN.md) | 离线 Egret 5.x 上下文与可编辑图片／图集资产，玩法仍由 agent 适配 |
| [EUI／EXML 资产](../egret-exml.zh-CN.md) | 可编辑静态皮肤／UI 层级、部件 ID、限定布局及独立状态场景 |

<a id="shared-concerns"></a>

## 共用规则

| 参考 | 范围 |
|---|---|
| [基础游戏覆盖](foundations.zh-CN.md) | 跨引擎族的子系统覆盖范围 |
| [跨模块检查](cross-cutting.zh-CN.md) | 原版一致性、生命周期、音频、异步所有权、数据语义及导出 |
| [外部工具规则](../external-engine-assets.zh-CN.md#version-scoped-rules) | 指定 Unity／Unreal 后端的约定及限定相机适配 |
| [平台服务](../platform-services.zh-CN.md) | 服务适配器与 mock 边界 |
| [独立工具](../standalone-tools.zh-CN.md) | 资产工具及可选供应商接入 |
| [应用图标](application-icons.zh-CN.md) | 源美术、目标配置及导出应用标识 |

<a id="recording-a-migration"></a>
<a id="reading-and-maintaining-a-rule"></a>

## 阅读与维护规则

<a id="api-reference-and-verification-contract"></a>

### API 参考与验证合约

英文为维护基准，按源引擎、版本、子系统、类和成员组织，中文提供对应译文。优先复用本地条目。当前有 [Cocos2d-x API](cocos2dx.zh-CN.md)及 [Creator 映射](cocos-creator.zh-CN.md)，不代表全引擎兼容。跨 API 配方与成员条目分开，应用决策及结果放验证工程记录；验证工程名称不定义 API 标题或导航。

每项需要：

- 稳定 ID、源符号/版本、目标符号或多步骤配方及 Godot 版本。
- 双方官方版本链接；缺文档时标明并用官方版本源码声明替代，不能静默换版本或社区答案。
- 前提、所有权/生命周期、语义差异和未支持项；同名不是等价证据。
- 独立的实现与验证状态、实现链接及已测/未测范围。
- 每项声明的依据：`official-definition`、`document-derived`、`runtime-observed`。引用定义不等于跨引擎推导已实测。
- 验证声明注明源版本、引擎/编译器、可复现命令、结果和日期/证据版本。有 PR 可链接，但编号本身不是证据。

状态只适用于对应声明和版本：

| 状态 | 含义 |
|---|---|
| `unverified` | 无运行证据，官方文档或实现存在都不足以证明 |
| `partial` | 所列部分行为有证据，重要缺口明确保留 |
| `verified-in-scope` | 明确边界内检查通过，不保证任意输入或工程 |
| `stale` | 验证后源、目标、版本或假设变化，复用前重跑 |

它们不同于 `sample-implemented`、`proposed`、`unsupported`。官方定义能证明 API 意图，不证明测试通过；缺条目表示未知，不表示不支持。

<a id="contributing-api-validation-through-prs"></a>

### 通过 PR 贡献验证

复用已有规则 ID 和[规则模板](RULE_TEMPLATE.zh-CN.md)，按[迁移贡献指南](../migration-contributions.zh-CN.md)提交官方引用、有范围的推导、最小检查和未解决行为。译文保留相同 ID、范围和证据状态，不另建验证台账。链接官方资料，不复制整本手册。

<a id="from-knowledge-to-drafts"></a>

## 从知识到草稿

工具只实现各自声明的输入子集。引擎 API 对照仍是人与 agent 的参考，不是自动转换注册表。配方进入工具前需要定义输入子集、显式诊断和回归证据。工具与 agent 的职责见[架构](../architecture.zh-CN.md)。

<a id="rule-identities"></a>

## 规则标识

使用稳定的小写语义 ID：`engine.subsystem.member`，例如 `cocos2dx.node.add-child` 或 `unity.transform.local-position`。各段以字母开头，仅含小写字母、数字和连字符，不分配流水号。新增前搜索已有 ID；其他版本优先扩展同一规则，只有语义需要独立适配时才拆分。已有版本族命名空间表示独立适用范围，不是编号分配器。

每条权威规则只用 `ID: ` 加反引号包裹的 ID 声明一次。译文使用相同 ID，其他页面引用权威声明而不重复定义。验证行为使用独立的 `validation.<engine>.<behavior>` 命名空间，不将其作为引擎通用 API 规则。PR 前运行 `python scripts/check_documentation.py`，检查无效声明、权威 ID 重复及译文 ID 不一致。改名时同步产品内所有引用，以及报告的生成和使用位置。
