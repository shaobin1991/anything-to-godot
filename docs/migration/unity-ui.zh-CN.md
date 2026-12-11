# Unity 2021.3：参考 UI 布局

[English](unity-ui.md) | 简体中文

范围：可选 UGUI Overlay 布局、普通旧版 Text 及测量的 Image 网格在明确参考尺寸下的快照。见[合约 0032](../../specs/0032-unity-ui-reference.zh-CN.md)。运行时 UI 及渲染外观仍未验证。

<a id="canvas-and-canvasscaler"></a>

## Canvas 与 CanvasScaler

<a id="screenspaceoverlay-scalefactor-and-referenceresolution"></a>

### ScreenSpaceOverlay、scaleFactor 与 referenceResolution

规则：`unity.ui.reference-canvas`。依据：official-definition、document-derived 缩放公式及有界原生布局观察。这是受控布局证据，不是运行中的玩家画面。

[CanvasScaler](https://docs.unity3d.com/2021.3/Documentation/Manual/script-CanvasScaler.html) 区分固定像素、参考分辨率和物理尺寸缩放。固定像素使用配置的 scale factor。参考尺寸为 `(Rw,Rh)`、目标尺寸为 `(W,H)`、宽高匹配系数为 `m` 时，快照使用 `(W/Rw)^(1-m)*(H/Rh)^m`。Expand 取较小比例，Shrink 取较大比例。物理尺寸需要设备 DPI，尚未覆盖。

检查支持显示器 0、默认排序层上无父节点、无旋转的根 ScreenSpaceOverlay Canvas。只在临时副本中禁用自动缩放，建立大小、缩放及位置对应请求像素画布的 WorldSpace 布局。由 Unity 重建锚点及布局后读取实际角点。恢复原始设置，不保存源场景。嵌套 Canvas 及其他渲染模式列为缺口。此过程不观察运行时显示器选择、安全区域、动画或脚本驱动布局。

## RectTransform

<a id="anchors-pivot-and-getworldcorners"></a>

### 锚点、轴心与 GetWorldCorners

规则：`unity.ui.rect-snapshot`。依据：原生属性/角点观察及有界 Godot 对照。保留锚点、轴心和尺寸元数据作为证据；草稿扁平化测量结果，不重建响应式锚点。

原生角点按左下、左上、右上、右下记录，参考像素 Y 改为 `H-y`。目标 Node2D 保留测量的平面仿射基，子 Control 保留原生局部矩形尺寸。旋转、缩放和剪切留在仿射基中。CanvasLayer 将这些像素坐标与世界 Camera2D 分开。非平面框架会被遗漏。改变参考尺寸需要重新检查，不宣称运行时缩放等价。

## CanvasRenderer

### GetInheritedAlpha

转移文本 alpha 时使用原生 [GetInheritedAlpha](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/CanvasRenderer.GetInheritedAlpha.html)，不假定所有父 CanvasGroup 都参与。继承 alpha 与 Text 颜色 alpha 相乘。只转移检查时的状态，不转换组交互、射线或动画行为。

## UI.Text

<a id="text-alignment-font-and-overflow"></a>

### text、对齐、字体与溢出

规则：`unity.ui.plain-text`。依据：原生属性传递。几何已检查；字形、字体回退、换行及裁剪尚无运行时等价验证。

普通换行/截断旧版 Text 转为测量框架内的 [Label](https://docs.godotengine.org/en/4.6/classes/class_label.html)。转移内容、激活状态、颜色、整数字号及 TextAnchor 的水平/垂直部分。通过 SystemFont 请求原生字体族，并提供粗细/斜体提示。报告保留源字体资产路径，不复制字体文件。缺少字体族可能发生回退，源端模拟粗体及字体度量需要视觉验收。

Best-fit、富文本标记、遮罩、非平面框架及未处理的溢出组合会明确遗漏。阴影/描边、非默认行距和字体效果仍需后续处理。即使目标字体最小尺寸不同，Control 包装框架仍保留并裁剪参考区域；不证明截断整行或字形位置等价。TextMeshPro、按钮事件、射线与动态 UI 行为未转换，原生组件类型继续列出供 agent 处理。

## UI.Image

<a id="onpopulatemesh-and-static-geometry"></a>

### OnPopulateMesh 与静态几何

规则：`unity.ui.image-mesh-snapshot`。依据：版本限定的原生几何观察及有界目标网格检查。完整 shader/光栅化等价仍未验证。

Unity 2021.3 导出器调用受保护的 `Image.OnPopulateMesh(VertexHelper)` 签名并复制网格数据，不依赖更新版本的 CanvasRenderer.GetMesh，也不重新实现 Image 算法。缺少签名时检查失败。[Image 模式](https://docs.unity3d.com/2021.3/Documentation/Manual/script-Image.html)及当前属性决定采样几何。原生夹具覆盖无 Sprite 的纯色四边形、保留宽高比的 Simple、不填中心的 Sliced、径向 Filled 及显式四边形 Tiled。只保留当前形状，不复现未来填充/尺寸变化。

局部顶点移到框架左上角原点并翻转 Y，纹理 UV 的 Y 变为 `1-v`。保留三角形、顶点颜色、原生渲染器 RGB 和继承 alpha。使用 [MeshInstance2D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance2d.html) 与 [ArrayMesh](https://docs.godotengine.org/en/4.6/classes/class_arraymesh.html) 显示。附带的 `unity_ui_image.gd` 在编辑器及运行时由导出数组生成网格；编辑数组而非派生网格资源。相同源纹理只复制一次并复用。

只覆盖默认 UI 材质、存在的原生网格及有界 UV。带纹理图像需要工程 Assets 内的 PNG/JPEG、依赖哈希及 Sprite 资产/local ID 匹配。保留原始字节；即使原生导入尺寸不同，归一化 UV 仍引用完整源图。shader 效果、遮罩、网格/材质修改器、自定义 Image 子类、打包 Sprite 及重复/越界 UV 明确遗漏。受控 WorldSpace 布局不验证 pixel-perfect 像素对齐。

不将内置/编辑器或包纹理资源复制到目标。即使几何可观察，它们仍明确列为图像遗漏。工程提供的源图/替换资源，或另行编写的 Godot 样式是替代路径；不能将近似称为等价。文件位置不证明权利归属，原始资产仍适用各自条款。这些遗漏不代表 Godot 缺少 Image 能力。

<a id="tools-and-validation"></a>

## 工具与验证

UI 检查需要源工程已有 UGUI 包，仅在指定 `--ui` 时注入，避免给非 UGUI 工程增加依赖。不安装包，不将包实现复制进目标。

```sh
python -B scripts/inspect_unity_context.py --source /source/project --unity /tools/Unity --scene Assets/Main.unity --output /ports/context --workspace /work/context --width 1280 --height 720 --ui
python -B scripts/draft_unity_sprites.py --source /source/project --context /ports/context/unity-context.json --scene Assets/Main.unity --output /ports/reference --workspace /work/draft --ui
```

添加 `--camera` 可同时生成受覆盖的源相机。有覆盖文本的纯 UI 场景不要求 Sprite。相机/UI 参考尺寸必须一致。输出增加 `UI.tscn` 及 `ui` 报告段，包含框架/文本对应关系、遗漏、字体请求及明确的字体/运行时验证标志。源清单、许可、独立发布和清理规则见 [Sprite 工作流](unity-sprites.zh-CN.md)。

```sh
python -B tests/check_unity_sprites.py --ui --unity /tools/Unity --godot /tools/godot --workspace /work/ui-check
```

可选原生夹具检查常量缩放、宽高匹配、拉伸锚点、旋转、继承 alpha、准确文本属性及五种 Image 配置。实际目标 Control 角点与受控原生角点对照，容差 0.002 参考像素。Image 顶点/UV/颜色容差为 0.00001，三角形索引准确匹配。错误文本及移动后的 Image 顶点必须与已有轴心/zoom/Tint 对照一样被检测失败。夹具不包含游戏资产或生成工程。完整图像及普通交互验收仍需另行完成。成功或失败后均保留最新原生日志，同时清理临时内容。

### 按钮绑定证据

UI 报告包含从原生序列化 `UnityEngine.UI.Button` 组件提取的 `button_bindings`。调用保留源顺序、目标身份与层级、可用的脚本路径和哈希、方法名、原始模式与调用状态值以及序列化参数。字段缺失或目标无法解析时明确记录缺口。枚举值属于原生证据，不代表已转换的行为。

此步骤不连接 Godot 信号，也不执行回调。运行时添加的监听器不在序列化证据中。名为 `Load` 的回调不能确定目标场景：转换前必须检查方法体及源工程的构建场景列表。`runtime_verified` 保持 false。

### 激活与场景路由规则

`unity.ui.activation-ancestors`：依据为 [Unity 2021.3 SetActive](https://docs.unity.cn/2021.3/Documentation/ScriptReference/GameObject.SetActive.html)，并有有限范围的源端与目标端运行观察。分别保留 `activeSelf` 和祖先影响下的有效激活状态。完整场景上下文中的普通 Transform 容器也必须参与；仅有 RectTransform 的布局列表可能遗漏回调目标。绘制节点扁平化后，必须显式向所有受影响后代传播有效激活状态。仅设置可见性不能复现 Unity 的组件运行、物理或生命周期回调。

`unity.scene.build-index`：依据为 [Unity 2021.3 LoadScene](https://docs.unity.cn/2021.3/Documentation/ScriptReference/SceneManagement.SceneManager.LoadScene.html)。整数目标按构建列表中启用场景的顺序解析，再映射到明确的目标场景资源。比较前等待场景加载完成；源端加载并非立即完成。不能从方法名或按钮名推断目标。

有限范围的 Unity 2021.3.45f2 编辑器 Play Mode 与 Godot 4.6.3、由 agent 编写的菜单适配器对照了九个检查点：初始状态、菜单进入和返回、父节点关闭、父节点关闭时直接派发、父节点恢复，以及三个场景目标。102 组自身/有效激活状态均一致，三个场景目标也一致。去掉祖先传播的负向对照在六个检查点失败；错误场景索引的对照在一个检查点失败。这验证的是所测适配配方，不是自动回调转换。目标场景使用标记场景，未验证其游戏内容。

探针直接派发源端 `onClick.Invoke()` 和已连接的 Godot `pressed` 信号，用于检查持久回调的效果，包括父节点关闭时的直接派发；没有验证玩家鼠标命中区域、可交互状态、导航或事件系统路由。运行时监听器、退出行为和激活生命周期副作用仍未验证。生成的静态草稿保持 `runtime_verified: false`。

### 按身份关联的激活上下文

原生节点记录增加 `parent_id`，使用父 GameObject 的 GlobalObjectId 字符串；根节点为空字符串。应按 ID 关联，不要拆分显示层级路径，因为源节点名称可以包含分隔符。UI 报告的 `activation_graph` 保留所有已保存场景节点的自身激活状态和父 ID，包括普通 Transform 容器。旧上下文缺少父 ID 时明确要求重新检查；重复 ID、缺失父节点或环会使草稿生成失败。这是适配输入，不是已安装的激活运行时。

原生报告同时包含按 EditorBuildSettings 顺序排列的 `build_scenes`，保留资产路径、GUID 和启用状态。启用场景按顺序获得从零开始的连续 `build_index`；禁用场景使用 -1，不占用玩家构建索引。`build_settings_sha256` 记录存在的被检查设置文件的哈希。`build_settings_in_source` 区分源工程中保存的设置与原生初始化默认值；默认值不能证明已导出玩家应用的路由。复用路由前核对源清单，不能仅按本次选中的场景子集解释回调中的整数。这些记录不会创建目标场景或连接场景切换。

### 指针路由验收

`unity.ui.pointer-routing` — 依据：[uGUI 1.0 inputOverride](https://docs.unity3d.com/Packages/com.unity.ugui@1.0/api/UnityEngine.EventSystems.BaseInputModule.html) 与 [Godot 4.6 Viewport.push_input](https://docs.godotengine.org/en/4.6/classes/class_viewport.html#class-viewport-method-push-input)。直接调用回调只能证明回调效果。先射线命中、再手工派发处理函数，仍会绕过输入模块对按下归属和释放行为的判断。

原版受控验证可通过 `inputOverride` 挂载 BaseInput 子类，让原有 StandaloneInputModule 处理输入。提供鼠标位置、持续按住状态以及仅保持一次更新的按下、释放边沿；步骤之间保留持续状态。记录焦点及实际使用的模块。这验证脚本输入经过 UI 模块的行为，不能证明操作系统设备、失焦行为或游戏中通过 `Input.GetAxis` 轮询的输入。

可复用的[指针驱动](../../tests/engine/pointer_input.gd) 通过 `push_input` 派发视口局部坐标中的移动和左键边沿，帧时序由调用方控制。每个视口使用独立驱动，并在派发前转换源坐标。[合成回归](../../tests/check_pointer_input.py) 覆盖仅按下、外部释放、从外部移入再释放、移出后移回、禁用控件、按住时禁用以及正常释放。故意改成按下触发的负对照，必须在第一个检查点失败。范围仅含单指针及默认 Button 释放行为，不包含导航、多点触控、全局输入轮询或任意控件行为。

```sh
python tests/check_pointer_input.py --godot /path/to/godot-editor --workspace /work/pointer-input
```

初始化后检查逻辑视口矩形。只设置窗口大小不能证明输入坐标空间一致，尤其是启用内容缩放的无窗口验证。脚本输入、相同分辨率下的命中区域、渲染外观和硬件输入须分别验收。
