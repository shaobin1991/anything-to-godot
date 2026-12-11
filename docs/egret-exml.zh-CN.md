# 将 EUI／EXML 转为可编辑 Godot 资产

[English](egret-exml.md) | 简体中文

将一份 Egret 5.x EUI Skin／Group／Component 文档转成可编辑原生场景，复用已有 [RES 图片／图集转换器](egret-workflow.zh-CN.md)，不把资源写进玩法代码。源 EXML 放在含 egretProperties.json 和 resource/default.res.json 的原工程中。

```sh
anything-to-godot convert-egret-exml --source /work/original --exml resource/skins/View.exml --output /work/ui-assets
```

根未声明尺寸时，提供预期宿主的参考宽高：

```sh
anything-to-godot convert-egret-exml --source /work/original --exml resource/skins/View.exml --width 400 --height 300 --output /work/ui-assets
```

输出使用源目录外的新路径。用 Godot 4.7.2 打开 project.godot，再打开 Main.tscn。Skin／Group 容器生成 Control，Image 生成 TextureRect 或限定范围的 NinePatchRect，Label 生成原生 Label。源 ID 和路径保存在 exml-report.json 及节点元数据中；图集保留打包区域和逻辑裁剪留白。原图、原始 EXML、可用的源许可／工具许可与场景结构分别保留。

根 states 及状态后缀属性生成 states/ 下的独立场景；Main.tscn 使用首个声明状态。includeIn／excludeFrom 决定各变体包含哪些节点。将这些变体作为可复用场景资产导入，再接行为；工具不生成 EUI 状态机或实时按钮皮肤控制器。BasicLayout 的边缘／居中／百分比约束按声明的参考尺寸解析，不等于重建完整响应式布局系统。

接入前检查诊断。绑定、自定义组件、外部／嵌套 skinName、主题默认值、过渡、非 Basic 布局和文本／容器自动测量需继续适配。按钮类组件是静态容器，不是已连接的控件。字体／度量／换行尚未认证，需提供有许可的字体并单独检查文字渲染。资源键须位于 RES 清单，不猜测字面 URL／路径。没有已知尺寸的 JPEG 自动大小、裁剪图片九宫格和小于固定边距的目标需明确复核。

未裁剪且尺寸已知时，整数 scale9Grid 的 x/y/width/height 转为左=x、上=y、右=图片宽-x-width、下=图片高-y-height。图集裁剪与九宫格是不同操作；原生属性检查不代表过滤效果或像素一致。

准确范围见[规格 0047](../specs/0047-egret-exml-assets.zh-CN.md)、[Egret 方法](migration/egret.zh-CN.md)及[原版一致性检查](migration/cross-cutting.zh-CN.md#apparent-problems-and-source-fidelity)。不支持项应保持可见，场景导入成功不等于完整 EUI 或玩法等价。
