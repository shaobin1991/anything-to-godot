# 0047：Egret EUI／EXML 资产

[English](0047-egret-exml-assets.md) | 简体中文

<a id="interface"></a>

## 接口

`convert-egret-exml --source SOURCE --exml resource/skins/View.exml --output NEW [--width N --height N]` 读取常规 Egret 5.x 工程及一份源目录内的 UTF-8 EXML。根未声明尺寸时，width／height 指定参考宿主尺寸。源只读；拒绝已有输出、链接、越界路径、DTD／实体及超限／过深 XML。不执行 EXML 或 TypeScript。

按规格 0045 复用具名 PNG／JPEG 和图集资源。生成可编辑 Control／TextureRect／Label 层级、源 ID 路径、原始 EXML、原生资源、Main.tscn、project.godot 及 schema_version 1 的 exml-report.json。Skin 是可复用静态场景资产，不是 Godot 脚本或 EUI 运行时。保留源顺序、参考几何、透明度／可见性和已知属性，明确报告未知属性及组件。

<a id="bounded-semantics"></a>

## 限定语义

支持 EUI Skin／Group／Component 容器、Image、Label，以及 Button／ToggleButton／CheckBox 静态占位容器。图片解析清单资源键，不猜测资源路径或主题。保留原图集裁剪信息。已知尺寸的未裁剪图片可将整数 scale9Grid 矩形转成可编辑 NinePatchRect 边距；裁剪／未知尺寸图片及小于固定边距的目标仍明确诊断。BasicLayout 在固定参考尺寸支持数值 x/y／尺寸、边缘／居中约束及百分比尺寸。带变换的约束子节点、非 Basic 布局、文本／容器自动测量及不支持缩放模式明确诊断，不声称响应式布局或字体／像素一致。

根据根 states、状态后缀属性及 includeIn／excludeFrom 导出具名静态状态，每个状态有独立场景。状态行为、过渡、绑定、自定义组件、外部／嵌套 skinName 和主题默认值需适配。保留未知输入和诊断，不编造表现或行为。状态包含／排除会省略节点，原始文档保留其源元数据；不生成按钮状态控制器。

<a id="acceptance"></a>

## 验收

合成测试覆盖层级／ID、资源复用、图集留白、文本转义、BasicLayout 几何、状态／包含关系、不支持项诊断、缺失尺寸／资源、重复 ID、非法 XML、边界及输出／源保护。固定原版 EUI 运行时独立解析可信 EXML 夹具，比较原版／Godot 实际参考几何及状态结果，加入真实错误资产对照。Godot 导入及原生资源／节点观察，与完整渲染或玩法验收分开。引擎和原始运行证据外置。
