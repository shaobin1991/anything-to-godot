# Anything to Godot

[English](README.md) | 简体中文

**通过 agent，将 Cocos2d-x、Cocos Creator、Unity、Unreal Engine、LayaAir 和 Egret 游戏工程移植到 Godot。**

[快速开始](docs/quickstart.zh-CN.md) · [支持的工作流](docs/first-usable.zh-CN.md) · [API 对照](docs/migration/README.zh-CN.md) · [可玩案例](#playable-migration-examples) · [Roadmap](ROADMAP.zh-CN.md) · [参与贡献](CONTRIBUTING.zh-CN.md)

## 三大模块

| 模块 | 提供什么 | 从这里开始 |
|---|---|---|
| **工具** | 源码与工程检查、场景与资产转换，以及可重复执行的验证命令。 | [工具与工作流](docs/first-usable.zh-CN.md) |
| **API 映射与适配** | 按版本整理接口与行为映射、语义差异，以及可复用的 Godot 运行时适配器。 | [API 对照](docs/migration/README.zh-CN.md) |
| **Agent** | 通过共享 skill 和工作流程，指导源码分析、工具选择、玩法适配及验证后的修正。编程 agent 的宿主和模型由用户选择。 | [Agent 接入](docs/agent-skill.zh-CN.md) |

<a id="what-you-can-use-today"></a>
<a id="supported-source-engines"></a>

## 支持的源引擎

各引擎提供工程与资产工具，以及供 Agent 使用的 API 对照、适配器或迁移方法。

| 源引擎 | 工具 | API 对照与适配方法 |
|---|---|---|
| **Cocos2d-x** | C++ 源码与资源线索检查；重力／半径粒子 plist 转为可编辑 Godot 资产。 | [节点、坐标、输入、UI、动作、存储及物理对照](docs/migration/README.zh-CN.md#cocos2d-x)；区间动作时钟与拖尾运行时适配器。 |
| **Cocos Creator 2.4** | 工程、Prefab 与资源引用检查；保留层级、精灵、文本和按钮区域的静态 2D 场景草稿。 | [场景与 UI 绑定、动作阶段、数值语义、存储及对象生命周期](docs/migration/cocos-creator-24.zh-CN.md)的映射与适配规则。 |
| **Cocos Creator 3.x** | 工程与引用检查；从已导入的 3.3 资源生成场景、网格、动画和粒子资产。 | [组件生命周期、Prefab、相机、动画、粒子及对象池](docs/migration/cocos-creator.zh-CN.md)对照；动画、文本与粒子运行时适配器。 |
| **Unity** | 原生编辑器场景与组件检查、Sprite／UI 静态草稿；可接入 Unidot 导入资产。 | [Sprite 几何、坐标变换及 UGUI 布局](docs/migration/README.zh-CN.md#unity)对照；UI Image 网格运行时适配器。 |
| **Unreal Engine** | 原生编辑器地图、Actor、组件与 GameMode 检查；可接入 UnrealToGodot 导入场景布局、模型及纹理。 | [有效默认值、组件挂接、相机变换、输入归属及玩法](docs/migration/unreal.zh-CN.md)的移植方法。 |
| **LayaAir** | 3.x 工程与引用检查、静态场景草稿；旧版 .ui 页面转换（1.7.19.1beta）。 | [帧／毫秒计时、显示树、坐标、输入及数值语义](docs/migration/layaair.zh-CN.md)对照；点击事件运行时适配器。 |
| **Egret** | 5.x 工程检查、图片／图集转换；限定 EUI／EXML 静态皮肤与状态场景生成。 | [入口、显示树、事件、资源及图集帧映射](docs/migration/egret.zh-CN.md)；EUI 布局与皮肤状态适配方法。 |

具体版本、组件覆盖与验证范围见[支持的工作流](docs/first-usable.zh-CN.md)。

<a id="agent-setup"></a>
<a id="try-a-conversion"></a>
<a id="command-line-tools"></a>

## 快速开始

需要 Python 3.11+。在工具源码目录安装 CLI 和迁移 skill：

```sh
python -m pip install .
anything-to-godot skill install --agent codex --user
anything-to-godot skill check --agent codex --user
```

向 agent 提供源工程、目标版本和独立输出目录：

> 使用 $anything-to-godot，将 /work/game 移植到 /work/ports/game。保留原玩法和布局，与原版对照，并列出未解决的差异。

支持 Codex、CodeBuddy、Gemini、Grok、Cursor 等宿主，完整列表及安装选项见[Agent 接入](docs/agent-skill.zh-CN.md)。CLI 核心命令无需 API key；agent 使用其宿主的模型配置。工具用法见[快速开始指南](docs/quickstart.zh-CN.md)。

<a id="how-it-works"></a>

## 如何工作

```mermaid
flowchart LR
    A[分析与原版基线] --> B[迁移方案]
    B --> C[资产与玩法适配]
    C --> D[对照验证]
    D -- 通过 --> E[回归与交付]
    D -- 差异修正 --> C
```

按模块适配、验证并修正差异，最后回归完整流程。详细步骤见[迁移指南](docs/migration-playbook.zh-CN.md#workflow-overview)。

<a id="playable-migration-examples"></a>

## 可玩的移植案例

共 **13 个移植案例，覆盖六类源引擎**：Cocos Creator 三个，其余各两个。现已全部部署，可直接[在线试玩](https://shaobin1991.github.io/anything-to-godot-examples/)。案例经过人工试玩及浏览器交互检查，Godot 移植工程与构建流程见[案例仓库](https://github.com/shaobin1991/anything-to-godot-examples)。

| 源引擎 | 原作工程 | 在线试玩 |
| --- | --- | --- |
| Cocos2d-x | [2048](https://github.com/dzzhyk/2048_Game-Cocos2d-x/tree/136e44d521f836a1f96351e433d275b1ab86c2c8) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/cocos-2048/) |
| Cocos2d-x | [BlockGame](https://github.com/josue-lopes/BlockGame/tree/e380a5ec47de0166d3205cb2b27f9170b63e7297) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/cocos-blockgame/) |
| Cocos Creator | [FlappyBird](https://github.com/Ade0408/FlappyBird/tree/91653b12158962b61eb8292413dd5b876610869e) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-flappy/) |
| Cocos Creator | [官方飞机教程](https://github.com/cocos/cocos-tutorial-airplane/tree/2aa02adc51144327a163356f019a77560eb04460)（[移植与验证](docs/validation-inputs.zh-CN.md#creator-airplane)） | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-airplane/) |
| Cocos Creator | [接星星](https://github.com/iakud/star-catcher/tree/534c8ce4df87a3fc89ec161f5b2f08f9afa40f8c) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/creator-star-catcher/) |
| Unity | [TicTacToe 井字棋](https://github.com/kadzyly/TicTacToe/tree/542ad1a79c2322e113b7c851b15c10b2a1b08d9a) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unity-tictactoe/) |
| Unity | [Pong](https://github.com/enessfk/pong-game/tree/908c5313a2943835b16bfc219e9e873904fafaf4) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unity-pong/) |
| Unreal Engine | [PingPong](https://github.com/rbmoman/pingpong/tree/b79906391a11bdc1e88078581cae512bdf4cad8f) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unreal-pong/) |
| Unreal Engine | [俄罗斯方块](https://github.com/Marron510/UnrealTetris/tree/65a85b85bdf399382d7b2116fff324dfaae086a3) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/unreal-tetris/) |
| LayaAir | [官方贪吃蛇示例](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/samples/2d/InputDevice_GluttonousSnake.ts) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/laya-snake/) |
| LayaAir | [HitMole 打地鼠](https://github.com/victorruan/HitMole/tree/6084c875362f67b6866a636ba2d249617fe72384) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/laya-hitmole/) |
| Egret | [贪吃蛇](https://github.com/barrychen38/snake/tree/700c8ffdbced02d8e185cdd42168cbc7a85adbbf) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/egret-snake/) |
| Egret | [猜拳](https://github.com/chenyinkai/egret-games/tree/e541ba79f25f8968d8f32c877d0abab5b9810b51/fingerGuess) | [试玩](https://shaobin1991.github.io/anything-to-godot-examples/egret-finger-guess/) |

表中保留原作固定版本链接；移植工程和 Web 构建由独立案例仓库维护，不随工具安装包分发。[验证范围](docs/validation/showcase-expansion.zh-CN.md)、[复现条件](docs/validation-inputs.zh-CN.md)及[素材分发要求](docs/examples.zh-CN.md#public-showcase-requirements)见对应文档。

<a id="migration-knowledge"></a>
<a id="contribute"></a>

## 参与贡献

项目随实际移植和社区贡献持续完善：

- **API 对照**：核对官方定义，先做最小验证，再接入实际游戏验证。
- **工具与适配器**：将流程固定、可复用、可脚本化的操作提炼为共享实现，并补充回归检查。
- **迁移发现**：提交可复现问题、适用版本和证据，让后续项目复用已确认的方法。

参与方式见[贡献指南](CONTRIBUTING.zh-CN.md)和[迁移贡献流程](docs/migration-contributions.zh-CN.md#validate-and-generalize-findings)。API 知识见[迁移知识库](docs/migration/README.zh-CN.md)。

<a id="technology"></a>

更多内容：[文档索引](docs/README.zh-CN.md) · [技术架构](docs/architecture.zh-CN.md) · [路线图](ROADMAP.zh-CN.md)

<a id="license"></a>
<a id="disclaimer"></a>

## 许可证

Anything to Godot 采用 [MIT 许可证](LICENSE)。第三方代码、源游戏、资产及 SDK 保留各自许可，见[第三方声明](THIRD_PARTY_NOTICES.zh-CN.md)。仅处理有权使用的内容；转换不授予额外再分发权，发布前应审阅并测试结果。第三方名称用于标识适配目标，不表示获得其背书。
