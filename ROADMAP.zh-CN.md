<a id="roadmap"></a>

# 路线图

[English](ROADMAP.md) | 简体中文

Anything to Godot 的发展围绕工具、API 模块和 Agent 三部分展开，目标是让游戏迁移更准确、结果可编辑、过程可验证。优先级会随实际需求调整，不承诺固定发布日期。已有能力及版本范围见[支持的工作流](docs/first-usable.zh-CN.md)。

<a id="priorities"></a>

## 当前重点

准备首个版本：完善现有工作流的安装、命令说明和参考案例，让用户能找到合适的入口、获得可编辑输出，并了解需要继续适配的部分。

## 近期方向

| 模块 | 方向 | 预期结果 |
|---|---|---|
| 工具 | 扩展场景、Prefab、UI、动画和粒子等资产转换，完善资源引用与诊断 | 支持的资产可独立转换为 Godot 场景和资源，未覆盖内容可定位 |
| API 模块 | 扩充版本化 API 与行为对照、可复用运行时适配模块 | 不同工程和相邻版本能够复用已验证的方法，并明确适用条件 |
| Agent | 完善 skill、宿主接入、任务分解和差异验证流程 | Agent 能按步骤推进完整迁移，记录缺口，并根据检查结果修正 |

输入回放、状态／事件轨迹、图像对照和导出检查将用于改进上述流程。优先把实际迁移中重复出现的问题提炼为通用方法和工具。

<a id="source-engine-and-framework-tracks"></a>

## 后续探索

- 根据实际项目需求扩展现有引擎的版本与组件覆盖。
- 评估 Three.js、Bevy 等新来源，先验证限定范围的小型迁移流程。
- 完善平台服务适配接口，按需接入广告、排行榜等真实 SDK。

这些方向尚未排期，不代表已有支持。

<a id="onboarding-an-engine-or-framework"></a>
<a id="pick-up-a-contribution"></a>

## 参与贡献

可以从缺失的 API 对照、未支持的资产属性或可复现的迁移差异入手。贡献流程见[贡献指南](CONTRIBUTING.zh-CN.md)，新增引擎的方法见[接入清单](docs/migration-contributions.zh-CN.md#onboarding-an-engine-or-framework)。已发布的改动见[变更记录](CHANGELOG.zh-CN.md)。
