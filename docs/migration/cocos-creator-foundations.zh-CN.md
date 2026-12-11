<a id="cocos-creator-foundation-mappings"></a>

# Cocos Creator 基础映射

[English](cocos-creator-foundations.md) | 简体中文

范围：Creator **3.3.2** → Godot **4.6/GDScript**；每个项目明确平台、渲染器和物理后端。3.3 手册描述小版本系列，补丁版声明优先。`cocos-creator.v3.foundations.*` 条目的依据为 **official-definition + document-derived**，实现 **proposed**，验证 **unverified**。[既有规范映射](cocos-creator.zh-CN.md)保留其限定证据。检查名称指向[计划的最小合约](foundations.zh-CN.md#minimum-validation-contracts)，不是已执行结果。

<a id="runtime"></a>

## 运行时

<a id="director-and-component-startup"></a>

### Director 与组件启动

ID: `cocos-creator.v3.foundations.entry`. 定义： [component lifecycle](https://docs.cocos.com/creator/3.3/manual/en/scripting/life-cycle-callbacks.html), [scene loading](https://docs.cocos.com/creator/3.3/manual/en/scripting/scene-managing.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html) 和 [SceneTree](https://docs.godotengine.org/en/4.6/classes/class_scenetree.html).

通过 `application/run/main_scene` 指定初始 PackedScene，用明确的引导建立引用并启动。`onLoad`、`onEnable`、`start` 和 `_ready` 的激活及树顺序合约不同，替换名称不能保留顺序。常驻根按需使用 Autoload 或常驻父节点，并明确场景所有权。执行 ENTRY，记录回调顺序和初始化次数。

<a id="component-update-and-schedule"></a>

### 组件更新与调度

ID: `cocos-creator.v3.foundations.loop`. 定义： [lifecycle](https://docs.cocos.com/creator/3.3/manual/en/scripting/life-cycle-callbacks.html), [component execution order](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html), [Godot processing](https://docs.godotengine.org/en/4.6/classes/class_node.html).

识别源执行阶段后，将逐帧更新映射到 `_process(delta)`、固定模拟映射到 `_physics_process(delta)`。Godot 没有通用等价的 Creator `lateUpdate`；需要第二阶段时使用明确优先级或协调器。调度任务分别指定延迟、重复、暂停及所有者取消。用相互依赖的组件执行 LOOP，不从节点名称推断顺序。

<a id="scene-and-display"></a>

## 场景与显示

<a id="node-and-uitransform-coordinates"></a>

### Node 与 UITransform 坐标

ID: `cocos-creator.v3.foundations.space`. 定义： [source coordinates](https://docs.cocos.com/creator/3.3/manual/en/concepts/scene/coord.html), [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [Godot 3D](https://docs.godotengine.org/en/4.6/tutorials/3d/introduction_to_3d.html), [Control](https://docs.godotengine.org/en/4.6/classes/class_control.html).

两边 3D 都是右手系、Y 向上，但这不能证明长度单位或网格导入变换相同。明确推导基、原点和长度比例。区分 UI 锚点/内容坐标、3D 变换和物理视口像素。按量纲转换矩形、旋转、方向和物理量；根节点 Y 翻转不足以转换嵌套 UI。先执行 SPACE，再比较显示、相机或物理。

<a id="node-and-prefab-hierarchy"></a>

### Node 与预制体层级

ID: `cocos-creator.v3.foundations.tree`. 定义： [components](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html), [creation and destruction](https://docs.cocos.com/creator/3.3/manual/en/scripting/create-destroy.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html).

分别保留局部变换、同级顺序和组件执行顺序。Creator 节点可有多个组件；使用根脚本、子节点/资源或组合辅助对象，不能假定每个源组件直接对应一个脚本。PackedScene 的序列化所有权与父子关系不同。预制体覆盖和实例引用采用既有有界规则。执行 TREE，覆盖多实例及分离的池化节点。

<a id="sprite-and-spriteframe"></a>

### Sprite 与 SpriteFrame

ID: `cocos-creator.v3.foundations.display`. 定义： [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [asset loading and SpriteFrame subassets](https://docs.cocos.com/creator/3.3/manual/en/asset/dynamic-load-resources.html), [Godot Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html), [AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html).

世界内容使用 Sprite2D，布局型 UI 使用 TextureRect/NinePatchRect。保留原始尺寸、裁剪偏移、旋转区域、轴心、染色和过滤。SpriteFrame 是区域及元数据关系，不只是图像路径。九宫格、平铺、填充和自定义材质需独立配方，不支持模式必须明确。执行 DISPLAY、SPACE，覆盖半透明边缘和非中心锚点。

<a id="label-and-richtext"></a>

### Label 与 RichText

ID: `cocos-creator.v3.foundations.text`. 定义： [Creator Label](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/label.html), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html).

普通文字使用 Label；支持的标记经转换后使用 RichTextLabel。比较像素前先匹配字体、行高、对齐、溢出、换行、描边和回退。SHRINK/RESIZE_HEIGHT 需要明确布局行为。Creator 缓存模式是源渲染选择，不能复制为目标枚举；目标合批需单独测量。用许可合规字体及所需文字执行 TEXT/UI。布局相同不代表字形栅格化相同。

<a id="canvas-widget-and-layout"></a>

### Canvas、Widget 与 Layout

ID: `cocos-creator.v3.foundations.ui`. 定义： [multi-resolution adaptation](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/engine/multi-resolution.html), [UITransform](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/ui-transform.html), [Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html).

Canvas 分辨率策略映射到视口/拉伸设置，Widget 约束映射到锚点/偏移，适用的自动布局使用 Containers。容器可能覆盖子位置，避免同时应用源绝对坐标与目标布局控制。分别定义裁剪、按钮状态、命中区域、焦点和事件消费。保持用户选择的贴近源或 Godot 原生组织方式，同时确保显示及交互等价。执行 UI，覆盖源分辨率和另一宽高比。

### MeshRenderer

ID: `cocos-creator.v3.foundations.model`. 定义： [model components](https://docs.cocos.com/creator/3.3/manual/en/engine/renderable/model-component.html), [Godot MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html).

使用 Node3D/MeshInstance3D 及导入网格、材质。优先选受支持的交换资产；Creator 导入二进制需要版本限定解码器，不能改扩展名。既有规范解码仅覆盖子集。蒙皮、绑定姿态、形变、切线约定、材质 pass 和阴影在用到时补充限定条目。用非对称网格及多材质执行 MODEL；网格数相同不能证明外观相同。

### Camera

ID: `cocos-creator.v3.foundations.camera`. 定义： [Creator Camera](https://docs.cocos.com/creator/3.3/manual/en/editor/components/camera-component.html), [Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html).

明确映射投影、FOV 轴/宽高比策略、裁剪、可见掩码和视口组合。正交半高度转换采用规范条目的实测规则，手册的 height 标签不足以单独推导倍率，不将其用于透视 FOV。多个源相机可能需要 SubViewport 组合，因为每视口只选一个当前 Camera3D。执行 CAMERA，比较投影标记点，而非只看检查器数值。

<a id="animation"></a>

## 动画

<a id="tween-and-animation"></a>

### Tween 与 Animation

ID: `cocos-creator.v3.foundations.animation`. 定义： [Creator Tween](https://docs.cocos.com/creator/3.3/manual/en/tween/index.html), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html), [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html).

明确转换绝对 `to`、相对 `by`、顺序/并行、重复次数、回调时机及缓动参数。通过 Node/SceneTree 创建新的有效 Tween，绑定生命周期并选择执行/暂停策略。普通对象 tween 也需明确所有者。动画片段转换属性路径、单位和插值后使用 AnimationPlayer。既有烘焙是有界实现，不支持任意片段。执行 ANIMATION，覆盖停止/重启和节点销毁。

<a id="persistence-and-network"></a>

## 持久化与网络

<a id="syslocalstorage-and-files"></a>

### sys.localStorage 与文件

ID: `cocos-creator.v3.foundations.save`. 定义： [3.3.2 sys declaration](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/platform/sys.ts), [Godot data paths](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html), [FileAccess](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html).

源 `sys.localStorage` 提供字符串键存储，浏览器构建使用浏览器存储。用 `user://` 下 ConfigFile/JSON 或指定二进制格式保留序列化、键默认值和模式。包内内容通过 `res://` 及适当的导入资源 API 读取。原浏览器存储或存档不能因此直接被原生目标读取；需保留玩家存档时指定迁移/导出方式。执行 SAVE，覆盖损坏数据与写失败。

<a id="platform-network-apis"></a>

### 平台网络 API

ID: `cocos-creator.v3.foundations.network`. 仅针对**浏览器源平台**的定义： [XMLHttpRequest standard](https://xhr.spec.whatwg.org/) and [WebSocket standard](https://websockets.spec.whatwg.org/) （持续更新的标准，不保证对应 Creator 补丁版）. 目标： [HTTPRequest](https://docs.godotengine.org/en/4.6/classes/class_httprequest.html), [WebSocketPeer](https://docs.godotengine.org/en/4.6/classes/class_websocketpeer.html).

先识别实际源平台 API、封装和协议。下列浏览器定义**不能证明原生或小游戏平台可用性**。明确转换请求头/正文、传输与 HTTP 错误、超时和所有者取消。轮询 WebSocketPeer，保留文本/二进制帧。考虑目标权限、TLS、浏览器限制，验证不用真实凭证。用受控端点执行 NETWORK；平台 SDK 保留为独立适配器或带日志的桩。

<a id="ownership-and-resources"></a>

## 所有权与资源

<a id="node-and-component-destruction"></a>

### 节点与组件销毁

ID: `cocos-creator.v3.foundations.memory`. 定义： [source destruction](https://docs.cocos.com/creator/3.3/manual/en/scripting/create-destroy.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html), [RefCounted](https://docs.godotengine.org/en/4.6/classes/class_refcounted.html).

区分 JavaScript 垃圾回收、引擎节点销毁与资产所有权。`queue_free()` 延迟销毁节点，移除子节点不销毁。按所有权解绑外部监听、调度和网络回调。GDScript RefCounted 与 Node 生命周期不同，循环引用会保留对象。C# GC 需独立限定结论。执行 MEMORY，覆盖反复切场景和池化复用；RSS 稳定不足以证明无泄漏。

<a id="asset-manager"></a>

### 资产管理器

ID: `cocos-creator.v3.foundations.asset`. 定义： [loading](https://docs.cocos.com/creator/3.3/manual/en/asset/dynamic-load-resources.html), [release management](https://docs.cocos.com/creator/3.3/manual/en/asset/release-manager.html), [download cache](https://docs.cocos.com/creator/3.3/manual/en/asset/cache-manager.html), [Godot ResourceLoader](https://docs.godotengine.org/en/4.6/classes/class_resourceloader.html) 和 [Resource](https://docs.godotengine.org/en/4.6/classes/class_resource.html).

建立资产 ID/路径/类型/子资产映射。Creator preload 可能只下载而不完成反序列化，不等于已加载的 PackedScene 实例。Godot 中区分加载、线程就绪、实例化和所有权；未完成时 threaded get 可能阻塞。把 addRef/decRef 意图转为明确资源持有者，不对共享资源调用 free。下载缓存与已加载 CPU/GPU 资源不同。执行 ASSET，覆盖共享依赖及场景退出后的迟到完成。

<a id="rendering-and-simulation"></a>

## 渲染与模拟

<a id="batching-and-performance"></a>

### 合批与性能

ID: `cocos-creator.v3.foundations.render`. 定义： [Creator UI batching](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/engine/ui-batch.html), [Godot AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html), [MultiMesh](https://docs.godotengine.org/en/4.6/classes/class_multimesh.html), [GPU optimization](https://docs.godotengine.org/en/4.6/tutorials/performance/gpu_optimization.html).

共享纹理不保证合批：源状态还包括材质、采样器、层和裁剪。先保持视觉顺序，再尝试目标图集/材质共享。MultiMesh 仅用于适合的重复几何，并检查整体剔除和实例限制。自定义 shader/pass 需单独转换。固定渲染器/设备先比较图像，再比较 draw call 和帧时间。执行 RENDER；文档推理不声明性能相同。

<a id="particles"></a>

### 粒子

ID: `cocos-creator.v3.foundations.particle`. 定义、模块级映射和有限实现证据： [canonical particle entries](cocos-creator.zh-CN.md). 目标 API： [Godot particle overview](https://docs.godotengine.org/en/4.6/tutorials/3d/particles/index.html).

逐模块从定义入手：出生调度、形状、生命周期曲线、局部/世界空间、速度、尺寸、颜色、渲染和预热。语义匹配时优先原生粒子，证明缺口后才做有界适配。随机流、暂停/恢复预热、billboard 边界和混合外观是不同结论。观察结果不能推广到所有模块/后端。用受控随机及相机边缘执行 PARTICLE，保留规范条目中的保真缺口。

<a id="physics"></a>

### 物理

ID: `cocos-creator.v3.foundations.physics`. 定义： [Creator physics systems](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-item.html), [Godot physics overview](https://docs.godotengine.org/en/4.6/tutorials/physics/physics_introduction.html).

先识别二维/三维和源后端；仅触发器与刚体模拟能力不同。优先 Godot 原生刚体、形状、查询和关节。考虑其他库前，先对齐单位、变换、形状缩放、重力、质量/惯量、阻尼、材质组合、过滤、步长和求解器设置。不支持的关节/接触策略需限定适配或库缺口记录。执行 PHYSICS。Cocos2d-x 实验不能验证 Creator 物理。

<a id="input"></a>

### 输入

ID: `cocos-creator.v3.foundations.input`. 源生命周期/所有权参考： [components](https://docs.cocos.com/creator/3.3/manual/en/scripting/component.html)；实际使用的源输入 API 需要补充具体事件成员定义。 目标： [Control](https://docs.godotengine.org/en/4.6/classes/class_control.html), [Input](https://docs.godotengine.org/en/4.6/classes/class_input.html).

区分 UI 传播、全局轮询和世界拾取。明确映射指针 ID、取消/失焦、坐标、监听所有权和事件消费。Godot 全局 Input 状态不受 GUI 消费抑制。按钮使用选定 Control 交互策略，不再用全局轮询重复触发。执行 INPUT。本条是路由配方；选定实际源输入 API 前，具体成员定义仍属文档缺口。
