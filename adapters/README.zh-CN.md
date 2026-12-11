<a id="source-engine-integration"></a>

# 源引擎接入

[English](README.md) | 简体中文

源读取器与生成器位于 `src/anything_to_godot/`；本目录没有独立适配器框架。当前能力见[支持的工作流](../docs/first-usable.zh-CN.md)，源语义见 [API 对照](../docs/migration/README.zh-CN.md)。Cocos 的局部支持不等于通用整工程转换。

<a id="adding-support"></a>

## 增加支持

在[规范](../specs/README.zh-CN.md)中定义源引擎/版本和输入子集。检查、确定性生成、运行时适配与验证各自独立；保留源引用、用户编辑、署名和未覆盖行为的明确诊断。

先查官方定义，再复用[基础规则](../docs/migration/foundations.zh-CN.md)和[贡献合约](../docs/migration-contributions.zh-CN.md)。新增引擎标识本身不能声明具备转换能力。源游戏、下载的引擎和生成工程留在产品目录外。
