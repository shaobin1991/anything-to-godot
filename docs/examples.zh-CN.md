<a id="validation-project-requirements"></a>

# 验证工程要求

[English](examples.md) | 简体中文

验证游戏与参考移植属于外部输入。清单应固定来源 URL/版本、文件与哈希、引擎版本、许可、配置和预期行为，见[外部验证输入](validation-inputs.zh-CN.md)。

在新的外部目录生成目标，保留源输入与署名。日志、截图、原生构建和比较报告都位于仓库外；临时探针和一次性实验同样外置。

可复用测试进入 `tests/`，小型合成解析/协议夹具进入 `tests/fixtures/`。测试注明条件、断言与未覆盖范围。依赖安装、资产导入、场景启动和玩家可观察行为一致分别证明不同事项。

对齐设置和记录的输入后比较源与目标，加入边界及负对照。明确报告不支持项、有意差异和失败门槛。可运行参考配置不等于通用引擎转换或完整视觉等价。

<a id="public-showcase-requirements"></a>

## 公开案例要求

展示案例应有公开源码、明确许可和可核实的迁移范围。

公开案例集只接纳具有明确开源许可证的游戏。仓库公开可见并不足够。固定上游版本并链接该版本的许可证；再分发源码和构建时保留原版权及许可全文。参见 [GitHub 许可说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)及[第三方声明](third-party.zh-CN.md)。

发布案例前，清点实际分发的文件，包括字体、图片、模型、音频、着色器和原生插件。逐项记录来源、适用许可、必须保留的声明及修改情况。单独核查资产和依赖的条款，不能默认根目录许可证涵盖所有文件。权限不明确的组件应排除、替换为来源和许可明确的内容，或取得授权。截图和视频也需要核查其中展示的内容。

案例页注明原项目及作者、固定版本、目标引擎、工具生成与 agent 编写的部分、完成的检查和剩余差异。说明这是独立移植案例，不暗示上游背书。技术验收与发布权限分别记录。

Web 演示和可下载构建提供可访问的署名／许可页面，并随分发产物提供适用许可全文。按实际许可证履行源码提供等义务。工具自身的 MIT 许可不替代上游条款。发布前核查最终导出文件，包括打包进入的引擎和运行时组件。游戏、导出产物与核查证据保留在产品目录外。

可直接打开[在线试玩合集](https://shaobin1991.github.io/anything-to-godot-examples/)，或从[案例仓库](https://github.com/shaobin1991/anything-to-godot-examples)获取可编辑 Godot 移植工程。原作固定版本及验证范围见[案例集](validation/showcase-expansion.zh-CN.md)。安装包不包含这些游戏的完整目标工程；案例不代表对应引擎已有通用玩法转换器。
