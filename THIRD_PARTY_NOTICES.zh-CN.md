<a id="third-party-notices"></a>

# 第三方声明

[English](THIRD_PARTY_NOTICES.md) | 简体中文

Anything to Godot 自有代码采用 [MIT 许可](LICENSE)。第三方内容保留其版权、许可和必要声明；列入本清单不代表转换器、编辑器或 SDK 随产品捆绑。工具许可不授予源游戏、资产或外部编辑器的权利。项目名称仅标识兼容目标，不代表背书。

<a id="distributed-material"></a>

## 已分发内容

可选场景轨迹采集器从调用方提供的 Godot Agent Engine 源码目录加载场景会话 API；本接入不捆绑或下载其引擎／API 代码及二进制。Godot 与 Agent 层保留各自上游 MIT 许可和版权声明，分发这些组件时需保留原声明。

| 组件 | 用途与保留声明 |
|---|---|
| Godot 4.6.3 辅助代码 | 限定版本的渲染系数；原 MIT 声明位于 src/anything_to_godot/runtime/GODOT_LICENSE.txt |
| Cocos2d-x 3.13.1 粒子适配 | 粒子语义与随机生成器；原始声明位于 src/anything_to_godot/runtime/cocos_particles/PARTICLE-NOTICE.txt |
| Cocos2d-x 3.16 尾迹适配 | fast-mode 采样点衰减和带状网格；原始声明位于 src/anything_to_godot/runtime/cocos_particles/MOTION-STREAK-NOTICE.txt |
| Cocos2d-x 3.17.2 区间时钟适配 | 有限动作计时语义；原始 MIT 声明见 src/anything_to_godot/runtime/COCOS_ACTION_NOTICE.txt |
| 外部转换器许可文本 | 下列未经改写的 MIT 文本伴随依赖元数据及本地兼容补丁引用；转换器实现另行获取 |

<a id="optional-external-converters"></a>

## 可选外部转换器

| 工具 | 固定来源 | 许可与处理 |
|---|---|---|
| Unidot Importer | [V-Sekai/unidot_importer，9719eaa2c5ac10c6444800913a06f28934f4dc34](https://github.com/V-Sekai/unidot_importer/tree/9719eaa2c5ac10c6444800913a06f28934f4dc34) | [原 MIT 声明](licenses/unidot-MIT.txt)；保留的版权署名包括 Lyuma 及贡献者、lox9973、Hector Martin 和 Godot 贡献者 |
| UnrealToGodot | [vortechU/UnrealToGodot，fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b](https://github.com/vortechU/UnrealToGodot/tree/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b) | [原 MIT 声明](licenses/unreal-to-godot-MIT.txt)；Copyright 2026 Yazan Albeetar |

托管获取将准确版本的归档下载至外部缓存，检查归档、解包文件树和许可哈希。保留完整上游归档，不用这份摘要替代原始声明。源码辅助工具把后端代码及原许可复制到目标工程，同时生成 EXTERNAL_TOOL_NOTICE.txt 和报告。

Unidot 正交相机兼容修改只应用于工作副本。报告记录原依赖哈希、规则 ID 和修改后的文件哈希，不宣称上游项目已包含我们的修改。调用者有意提供的工具变体按其随附条款处理，不能因目录同名就视为已验证的托管固定版本。

Unity、Unreal Engine、Godot 可执行程序、FBX 转换器、原生 SDK 和源游戏资产均独立提供，适用各自条款。列出或下载转换器，不会为这些独立组件授予许可，也不意味着它们被包含在本发行包内。

Unidot 嵌套序列解析补丁同样只应用于工作副本，记录原始依赖和修改文件哈希；不代表上游已包含修复。Unity 包检查只输出标识和哈希，不分发或转换包源码；编辑器及各包仍适用各自条款。
