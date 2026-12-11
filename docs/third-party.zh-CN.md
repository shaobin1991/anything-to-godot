<a id="third-party-code-and-external-assets"></a>

# 第三方代码与外部资产

[English](third-party.md) | 简体中文

Anything to Godot 采用 [MIT 许可证](../LICENSE)，覆盖项目自身工作。第三方组件和源游戏内容保留其适用条款与声明。

复用代码时记录来源 URL、固定版本、文件、集成方式及声明。复制和分发时保留版权与许可。代码、纹理、模型、音频、字体和 SDK 可能有不同条款；项目级声明不能证明所有资产均获得相同授权。

<a id="included-godot-helper"></a>

## 已包含的 Godot 辅助代码

版本化颜色适配器复用了 Godot 4.6.3 [GLES tonemap helper](https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/shaders/tonemap_inc.glsl) 的近似系数，反向查找独立实现。Godot 版权和 MIT 声明保存在 [GODOT_LICENSE.txt](../src/anything_to_godot/runtime/GODOT_LICENSE.txt)，并复制进生成工程。该声明覆盖所复用的辅助代码。补偿范围限于 Godot 4.6.3 Compatibility 下已测试的 unshaded/default-tonemap 设置。

<a id="external-reference-projects"></a>

## 外部参考工程

[Unity/Unreal 资产辅助工具](external-engine-assets.zh-CN.md)使用调用者提供或托管下载的 Unidot/UnrealToGodot 副本，产品不内嵌其代码。[第三方清单](../THIRD_PARTY_NOTICES.zh-CN.md)保留原始许可文本，区分已分发辅助代码与可选工具。目标保留声明、依赖哈希和中转兼容补丁；源工程及资产权利独立于工具许可。

游戏源码、资产和预备玩法模板不随产品附带。固定版本与目录要求见[外部验证输入](validation-inputs.zh-CN.md)。外部模板与生成工程保留源声明。准备工具核对哈希并复制声明，不授予额外再分发权。

Creator 编辑器/运行时条款独立于教程游戏许可。调用者提供兼容工具和源工程。产品不打包 SDK、编辑器、采集字体或源游戏资产集合。
