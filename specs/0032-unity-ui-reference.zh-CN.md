# 0032：Unity 参考 Overlay 布局与文本

[English](0032-unity-ui-reference.md) | 简体中文

状态：实验性可选源码工具。见[规则与使用方式](../docs/migration/unity-ui.zh-CN.md)。

<a id="contract"></a>

## 合约

`inspect_unity_context.py --ui` 只在自有临时副本中注入可选 UGUI 导出器。源工程需已有 UGUI。默认非 UGUI 检查不依赖此包，不安装或分发包源码。

在明确参考尺寸下，按文档定义的固定/参考分辨率缩放，将显示器 0、默认排序层上无父节点、无旋转的根 ScreenSpaceOverlay Canvas 调整为对应像素布局的 WorldSpace 几何。重建原生布局，记录实际 RectTransform 角点、仿射基、锚点/轴心、激活状态及有界 Text 属性。恢复副本设置，不保存/修改源场景，不进入 play mode。记录为受控参考证据，不当作原版玩家观察。物理 DPI、其他渲染模式及嵌套 Canvas 仍为缺口。

`draft_unity_sprites.py --ui` 消费新的原生 UI 数据和已有源清单。组合 CanvasLayer 场景，生成扁平 Control 框架及有界普通换行/截断旧版 Text Label。有覆盖文本的纯 UI 场景不要求 Sprite。保留准确文本、参考几何和属性对应。SystemFont 字体族/样式请求不复制字体文件，不证明字体可用。字体及运行时验证保持 false；响应式布局、交互、事件、Image 及其他 UI 行为未转换。明确遗漏未覆盖文本/遮罩/效果。相机/UI 参考尺寸必须一致。

保留 Sprite 工作流的验证、独立新输出、必要声明及清理规则。空或失败草稿不得发布。UI 对应关系及遗漏记录在报告 `ui` 段，保留后续 agent 所需的原生组件类型。

Image 快照调用受签名检查约束的 Unity 2021.3 Image.OnPopulateMesh(VertexHelper)，在派生 ArrayMesh/MeshInstance2D 中保留测量的顶点、UV、颜色、索引及渲染器 Tint/alpha。不依赖新版本 CanvasRenderer.GetMesh。覆盖默认 UI 材质、有界 UV 及存在的网格；源 PNG/JPEG 必须是匹配依赖哈希和 Sprite 标识的工程 Assets 文件。相同纹理文件复用。内置/包纹理、打包 Sprite、自定义子类/材质/修改器、遮罩及重复 UV 明确遗漏。不复制 SDK 纹理或 shader 代码。无 Sprite 的纯色几何不需要纹理。运行时尺寸/填充/交互及完整渲染外观仍未验证。

<a id="acceptance"></a>

## 验收

Unity 2021.3.45f2 / Godot 4.6.3 原生检查覆盖固定缩放、参考分辨率匹配、拉伸锚点、旋转、CanvasGroup alpha 和准确普通 Text 属性。目标 Control 角点与受控原生角点对照，容差 0.002 参考像素；另核对独立定义的固定布局点。错误文本必须失败，已有 Sprite/轴心/zoom/Tint 检查继续有效。验证默认检查仍可在没有 UGUI 时执行。离线测试覆盖纯 UI 发布、带引号文本、未覆盖输入、缺少元数据、无效几何、空内联文本记录、输出保护及可选导出器注入。字形/渲染图像等价及运行时行为需另行验收。

要求五种原生 Image 配置：纯色、保留宽高比的 Simple、空心 Sliced、径向 Filled 及显式四边形 Tiled。顶点/UV/颜色数组容差 0.00001，索引准确匹配；移动顶点必须失败。检查缺少/过期纹理及无效网格索引时不发布。成功和失败后都保留最新原生日志。源码包及 wheel 必须保留网格快照运行脚本。

原生场景节点按身份保留父子关联，不依赖 RectTransform 布局覆盖。UI 报告激活图包含普通容器和自身激活状态；旧上下文缺失信息时明确标记，重复、缺失或成环的身份使生成失败。原生构建设置保留所有条目，仅为启用场景分配玩家索引。激活图与路由仍为 agent 输入，不代表运行时行为支持。
