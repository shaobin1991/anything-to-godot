<a id="documentation"></a>

# Anything to Godot 文档

[English](README.md) | 简体中文

按任务选择入口：工具生成支持范围内的资产，API 对照与运行时模块处理语义差异，Agent 工作流组织迁移和验证。

<a id="use-anything-to-godot"></a>

## 开始使用

| 指南 | 用途 |
|---|---|
| [快速开始](quickstart.zh-CN.md) | 安装并运行第一条命令 |
| [支持的工作流](first-usable.zh-CN.md) | 选择输入、输出和版本范围 |
| [完整游戏移植](migration-playbook.zh-CN.md) | 规划、适配并验证完整范围 |
| [关于项目](project-introduction.zh-CN.md) | 项目目标与选择 Godot 的原因 |

## 工具与资产

| 指南 | 用途 |
|---|---|
| [CLI 参考](cli.zh-CN.md) | 命令、报告与退出码 |
| [Cocos2d-x 源码检查](cocos-source-inspection.zh-CN.md) | 类与方法上下文 |
| [Cocos2d-x 输出模式](cocos2dx-output-modes.zh-CN.md) | 代码与场景组织方式 |
| [Creator 工程检查](creator-inspection.zh-CN.md) | 元数据与资源引用 |
| [LayaAir 检查与草稿](laya-inspection.zh-CN.md) | 3.x 工程与静态场景工作流 |
| [旧版 LayaAir UI](laya-legacy-ui.zh-CN.md) | 限定版本的 .ui 转换 |
| [Egret 资源](egret-workflow.zh-CN.md) | 5.x 检查、图片和图集 |
| [EUI／EXML 资产](egret-exml.zh-CN.md) | 静态皮肤与状态场景 |
| [粒子资产与 SDK 辅助工具](standalone-tools.zh-CN.md) | 可编辑粒子转换与服务接入 |
| [Unity 与 Unreal 资产导入](external-engine-assets.zh-CN.md) | 外部转换器配置与使用 |

<a id="reuse-migration-rules"></a>

## API 对照与运行时模块

| 指南 | 用途 |
|---|---|
| [API 与行为对照](migration/README.zh-CN.md) | 按引擎、版本和子系统查找规则 |
| [游戏子系统基础](migration/foundations.zh-CN.md) | 入口、时序、坐标、输入与所有权 |
| [应用图标](migration/application-icons.zh-CN.md) | 源图标与平台配置 |
| [平台服务](platform-services.zh-CN.md) | 服务接口、模拟与真实 SDK 边界 |

对照条目说明版本、适用条件和证据。文档中的方案不等于已自动实现或已验证等价。

## Agent 工作流

| 指南 | 用途 |
|---|---|
| [Agent 安装与使用](agent-skill.zh-CN.md) | 安装、调用和更新共享 skill |
| [Agent 任务导航](agents.zh-CN.md) | 按任务选择权威资料 |

可安装执行入口为 [SKILL.md（英文）](../skills/anything-to-godot/SKILL.md)，详细步骤位于同目录 references/。宿主安装说明与执行指引分开维护。

<a id="reference-workflows"></a>

## 验证与参考案例

| 指南 | 用途 |
|---|---|
| [测试与验收](testing.zh-CN.md) | 选择原版与目标检查 |
| [玩法轨迹对照](gameplay-traces.zh-CN.md) | 比较有序行为观察 |
| [离屏渲染](offscreen-validation.zh-CN.md) | 不显示窗口地采集图像 |
| [角色资产验证](character-validation.zh-CN.md) | 检查保存后的动画与蒙皮绑定 |
| [可重复验证](validation-workflows.zh-CN.md) | 通过内容校验检查点运行检查 |
| [参考工程](examples.zh-CN.md) | 查找维护中的案例及范围 |
| [外部验证输入](validation-inputs.zh-CN.md) | 准备源码版本与依赖 |
| [参考流水线](sample-pipeline.zh-CN.md) | 准备、检查和导出固定配置 |

可直接[在线试玩](https://shaobin1991.github.io/anything-to-godot-examples/)，Godot 移植工程在[案例仓库](https://github.com/shaobin1991/anything-to-godot-examples)维护。历史原版对照所需的源码和采集输入仍按各案例说明准备。具名案例的验证范围见 [LayaAir Snake](validation/laya-snake.zh-CN.md)、[LayaAir 多场景](validation/laya-hitmole.zh-CN.md)和 [BlockGame](validation/cocos2dx-blockgame.zh-CN.md)。

<a id="develop-and-contribute"></a>

## 开发与贡献

| 指南 | 用途 |
|---|---|
| [贡献指南](../CONTRIBUTING.zh-CN.md) | 开发环境与审查 |
| [迁移贡献](migration-contributions.zh-CN.md) | 规则、问题记录与引擎接入 |
| [架构](architecture.zh-CN.md) | 模块、接口和实现边界 |
| [功能规范](../specs/README.zh-CN.md) | 输入、输出与失败合约 |
| [文档维护](documentation-maintenance.zh-CN.md) | 职责、结构与同步 |
| [语言约定](language-policy.zh-CN.md) | 维护翻译与共享标识 |
| [PR 要求](pull-requests.zh-CN.md) | 准备可审查的改动 |
| [发布准备](releasing.zh-CN.md) | 构建并验证发行包 |
| [草稿清理](workspace-cleanup.zh-CN.md) | 验证后删除已被替代的草稿 |

发行内容见[版本范围与安装](preview-release.zh-CN.md)；方向见[路线图](../ROADMAP.zh-CN.md)，已发布改动见[变更记录](../CHANGELOG.zh-CN.md)。许可与外部依赖见[第三方使用](third-party.zh-CN.md)。
