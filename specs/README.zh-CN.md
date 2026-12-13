# 功能规范

[English](README.md) | 简体中文

规范定义输入、输出、失败行为与验收条件。先按模块查找；稳定编号用于引用，不代表优先级或完成顺序。每份规范分别说明实现和验证边界，目录中的条目不等于完整兼容承诺。

使用方式见[文档入口](../docs/README.zh-CN.md)，可发布范围见[预览版合约](../docs/preview-release.zh-CN.md)。

<a id="core-tools-and-agent-integration"></a>

## 核心工具与 agent 接入

| ID | 合约 |
|---|---|
| 0001 | [离线 CLI 入口](0001-cli-bootstrap.zh-CN.md) |
| 0004 | [迁移 skill](0004-migration-skill.zh-CN.md) |
| 0042 | [Agent 场景轨迹采集](0042-agent-scene-traces.zh-CN.md) |
| 0043 | [可恢复验证工作流](0043-validation-workflows.zh-CN.md) |
| 0044 | [可复用离屏脚手架](0044-offscreen-scaffolding.zh-CN.md) |
| 0007 | [Creator 工程检查](0007-creator-inspection.zh-CN.md) |
| 0036 | [LayaAir 工程检查](0036-laya-inspection.zh-CN.md) |
| 0039 | [Cocos2d-x 源码检查](0039-cocos2dx-source-inspection.zh-CN.md) |
| 0045 | [Egret 资源检查与可编辑图片资产](0045-egret-resource-workflow.zh-CN.md) |
| 0046 | [旧版 LayaAir UI 格式适配层](0046-laya-legacy-ui.zh-CN.md) |
| 0047 | [Egret EUI／EXML 资产](0047-egret-exml-assets.zh-CN.md) |
| 0027 | [Creator 2.4 静态二维场景](0027-creator24-scene-draft.zh-CN.md) |

<a id="scene-animation-and-rendering"></a>

## 场景、动画与渲染

| ID | 合约 |
|---|---|
| 0008 | [Creator 3.3 场景准备](0008-creator-scene-draft.zh-CN.md) |
| 0037 | [LayaAir 静态2D草稿](0037-laya-static-draft.zh-CN.md) |
| 0031 | [Unity 静态 Sprite 草稿](0031-unity-sprite-draft.zh-CN.md) |
| 0032 | [Unity 参考 UI 布局](0032-unity-ui-reference.zh-CN.md) |
| 0033 | [有限 Cocos 区间时钟](0033-cocos-interval-clock.zh-CN.md) |
| 0034 | [float32 轴对齐包围盒](0034-float32-bounds.zh-CN.md) |
| 0012 | [场景图像对照](0012-creator-scene-images.zh-CN.md) |
| 0013 | [文本字体与资源](0013-creator-label-fonts.zh-CN.md) |
| 0014 | [渲染设置与颜色基线](0014-creator-render-baseline.zh-CN.md) |
| 0015 | [纹理导入与解码像素](0015-creator-texture-pixels.zh-CN.md) |
| 0016 | [动画启动与时钟](0016-creator-animation-clock.zh-CN.md) |

<a id="particles"></a>

## 粒子

| ID | 合约 |
|---|---|
| 0010 | [Creator 原生粒子适配](0010-creator-native-particles.zh-CN.md) |
| 0017 | [出生采样与随机消耗](0017-creator-particle-births.zh-CN.md) |
| 0018 | [生命周期选择器绑定](0018-creator-particle-lifetime-selectors.zh-CN.md) |
| 0019 | [不透明深度交互](0019-creator-particle-depth.zh-CN.md) |
| 0020 | [Billboard 边界与剔除](0020-creator-particle-bounds.zh-CN.md) |
| 0022 | [Burst 帧边界](0022-creator-particle-bursts.zh-CN.md) |
| 0023 | [透明粒子排序](0023-creator-particle-sorting.zh-CN.md) |
| 0024 | [拉伸几何](0024-creator-stretched-particles.zh-CN.md) |

<a id="physics-and-lifecycle"></a>

## 物理与生命周期

| ID | 合约 |
|---|---|
| 0025 | [Chipmunk 运动阶段](0025-chipmunk-motion-phase.zh-CN.md) |
| 0026 | [早期 Creator 接触与所有权](0026-creator-legacy-contact-lifecycle.zh-CN.md) |
| 0041 | [原生 3D 接触响应检查](0041-native-contact-response.zh-CN.md) |

<a id="platform-services-and-standalone-helpers"></a>

## 平台服务与独立工具

| ID | 合约 |
|---|---|
| 0021 | [激励视频接口与本地模拟](0021-platform-service-shells.zh-CN.md) |
| 0028 | [Cocos2d-x 粒子资产与可选 SDK 适配器](0028-standalone-particles-and-sdks.zh-CN.md) |
| 0029 | [外部 Unity 与 Unreal 资产导入](0029-external-engine-assets.zh-CN.md) |
| 0035 | [Unity 导入音频 PCM 检查](0035-unity-audio-pcm.zh-CN.md) |
| 0040 | [Creator Web 滚轮输入](0040-creator-web-wheel.zh-CN.md) |

<a id="reference-project-contracts"></a>

## 参考工程合约

| ID | 合约 |
|---|---|
| 0002 | [Cocos2d-x 代码创建棋盘游戏参考](0002-cocos2dx-2048-code-mvp.zh-CN.md) |
| 0006 | [官方刚体物理场景](0006-official-physics.zh-CN.md) |
| 0009 | [Creator 教程玩法配置](0009-creator-tutorial-gameplay.zh-CN.md) |
| 0011 | [Creator 固定帧玩法对照](0011-creator-frame-loop.zh-CN.md) |
| 0030 | [有序玩法轨迹对照](0030-gameplay-traces.zh-CN.md) |
| 0048 | [托管导出与临时文件清理](0048-managed-exports.zh-CN.md) |
| 0038 | [带验证的参考工程流水线](0038-sample-pipeline.zh-CN.md) |

## 新增或修改规范

使用[规范模板](TEMPLATE.zh-CN.md)，同步相关实现、报告、映射与检查。范围变化须明确修订合约；不得通过放宽失败条件掩盖逻辑差异。参考工程的输入与结果留在[独立验证记录](../docs/validation-inputs.zh-CN.md)，不扩大通用转换能力。
