# Egret 5 移植方法

[English](egret.md) | 简体中文

先执行[工程检查与图片资产转换](../egret-workflow.zh-CN.md)。元数据入口接受常规 Egret 5.x 布局，参考证据来自 5.0.13 和 5.0.15。其他版本、动态资源根目录或自定义分析器需独立检查。

<a id="source-to-target-procedure"></a>

## 源到目标流程

| 源关注点 | 方法 | 边界 |
|---|---|---|
| 入口与配置 | 检查 index.html 的 entry-class、frame-rate、舞台大小及缩放模式，再核对原版启动代码的覆盖设置 | HTML 属性是文本线索，不是实际运行值 |
| 资源 | 检查 RES 资源名／分组，转换支持的图片／图集，处理未转换项 | 动态资源键、音效和字体仍需人工适配 |
| 显示树 | 声明式 UI 使用限定 [EXML 资产](../egret-exml.zh-CN.md)；代码构建的 DisplayObjectContainer／Bitmap 树由 agent 保留父子顺序、变换和锚点 | EXML 为限定静态支持，代码显示树仍需 agent 适配 |
| 输入 | 连接 Godot 信号／输入前，核对事件目标、注册／移除、命中区域及启用状态 | 注册监听器不能证明控件实际接受输入 |
| 更新与计时 | 区分 ENTER_FRAME 增量与按时间计时器，匹配实际源频率和回调顺序 | 不静默将按帧规则改成按时间运动，也不修改游戏常数 |
| 验证 | 独立采集原版与目标转移，覆盖启动、输入、结果及原版存在的重开流程 | 资源转换不等于玩法或像素一致 |

<a id="eui-reference-layout-and-skins"></a>

## EUI 参考布局与皮肤

ID: `egret.eui.static-skin`。源：Egret EUI 5.0.13 EXML／BasicLayout，接受其他 5.x 元数据不扩大原生验证范围。目标：Godot 4.7.2 Control／TextureRect／NinePatchRect／Label。关系：组合。实现：[EXML 转换器](../../src/anything_to_godot/egret_exml.py)。验证：`partial`，覆盖限定静态几何、状态包含、资源选择和边距，不覆盖字体、像素或运行时过渡。

官方源码替代：[EXMLParser](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/extension/eui/exml/EXMLParser.ts)及 [BasicLayout](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/extension/eui/layouts/BasicLayout.ts)。目标：[NinePatchRect](https://github.com/godotengine/godot/blob/4.7-stable/scene/gui/nine_patch_rect.cpp)，参考矩形使用原生 Control。转换是依据定义的推导，不是 EUI 运行时移植。

按声明的宿主尺寸解析约束，百分比尺寸和居中位置使用 JavaScript 取整语义时需保留。保留 XML ID 和静态状态包含关系，每个状态生成独立可编辑场景。已知尺寸、未裁剪的 scale9Grid 中心矩形映射为固定左／上／右／下边距，不静默混合图集裁剪与九宫格假设。缺少宿主尺寸、主题默认值或运行时绑定，不构成编造几何的理由。

[合成检查](../../tests/test_egret_exml.py)覆盖限定合约。原生验收比较原版 EXML 解析与实际加载的 Godot 变体，包含真实偏移资产的错误对照。字体、响应式重排、自定义布局、主题、绑定和组件输入分别处理。源布局／属性语义、图集裁剪或目标 Control／NinePatchRect 行为改变时，重验受影响的声明。见[用法](../egret-exml.zh-CN.md)及[规格 0047](../../specs/0047-egret-exml-assets.zh-CN.md)。

<a id="sheet-frames"></a>

## 图集帧

ID: `egret.resource.sheet-frame`。源：Egret 5 SpriteSheet.createTexture 及 RES 图集帧元数据。目标：Godot 4 AtlasTexture／Sprite2D，原生验收注明实际 Godot 版本。关系：配置。实现：[资源转换器](../../src/anything_to_godot/egret.py)，仅支持使用 PNG、未旋转且整数像素的帧。验证：`partial`，离线几何／隔离测试与原版引擎／渲染证据分开。

官方源码替代：[Egret v5.0.13 SpriteSheet.createTexture](https://github.com/egret-labs/egret-core/blob/v5.0.13/src/egret/display/SpriteSheet.ts)，保存打包区域、裁剪偏移和逻辑尺寸；逻辑宽／高缺省为偏移加打包尺寸。目标官方源码：[Godot 4.7 AtlasTexture](https://github.com/godotengine/godot/blob/4.7-stable/scene/resources/atlas_texture.cpp)。区分双方定义与跨引擎推导。

推导（`document-derived`）：复制原图集字节，将 AtlasTexture.region 设为 x/y/w/h，margin 设为 offX/offY/(sourceW-w)/(sourceH-h)。使用左上原点的 Sprite2D 保留打包图片周边的逻辑透明区域。源 Bitmap 锚点、世界变换、自定义过滤、九宫格和遮罩需分别适配；图片字节相同不能证明渲染一致。

最小检查：非零偏移及逻辑画布、可选尺寸缺省、无效／越界区域、重名、缺失文件、不支持旋转帧及已有输出保护。[合成测试](../../tests/test_egret.py)实现这些限定条件。原生验证应加载生成场景，依据独立原版观察比较逻辑尺寸及解码后的布局，并拒绝故意偏移 margin 的错误对照。具体运行和引擎摘要外置。图集格式、像素缩放、旋转或 Godot margin 语义改变时，对应声明需重验。
