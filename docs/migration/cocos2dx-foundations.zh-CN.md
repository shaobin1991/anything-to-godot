<a id="cocos2d-x-foundation-mappings"></a>

# Cocos2d-x 基础映射

[English](cocos2dx-foundations.md) | 简体中文

范围：Cocos2d-x **3.17.2** → Godot **4.6/GDScript**；平台和后端由项目指定。固定版本头文件是官方声明依据，`v3x` 文档只描述 3.x 系列。`cocos2dx.foundations-*` 条目的依据为 **official-definition + document-derived**，实现为 **proposed**，运行验证为 **unverified**。既有 API 条目保持各自较窄的验证范围。检查项指向[共用最小验证合约](foundations.zh-CN.md#minimum-validation-contracts)，这些配方尚未通过运行验证。

<a id="runtime"></a>

## 运行时

<a id="application-and-director"></a>

### Application 与 Director

ID: `cocos2dx.foundations.entry`. 定义： [ApplicationProtocol declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/CCApplicationProtocol.h), [Director declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCDirector.h), [Godot SceneTree](https://docs.godotengine.org/en/4.6/classes/class_scenetree.html).

应用启动、后台和前台回调与 Director 场景管理承担不同职责。初始场景映射到 `application/run/main_scene`，场景初始化放入明确的根脚本，共享服务按需使用 Autoload。Godot 自己驱动 SceneTree 循环；不要在 `_process` 中调用旧 `mainLoop`。仅当原工程使用场景栈时才实现保留状态的 push/pop，单纯切换场景不能复现它。执行 ENTRY，检查一次性初始化和后台处理。

<a id="scheduler-and-updates"></a>

### Scheduler 与更新

ID: `cocos2dx.foundations.loop`. 定义： [Scheduler declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCScheduler.h), [Godot processing](https://docs.godotengine.org/en/4.6/classes/class_node.html).

源调度更新有优先级，回调 `repeat` 表示调用 `repeat + 1` 次。识别原执行阶段后，再选择帧驱动的 `_process(delta)` 或固定步长的 `_physics_process(delta)`。Timer 或累加器必须明确首次延迟、次数、暂停和清理策略。名称相似不代表顺序和补帧行为相同。除非要求改变行为，按帧计算的源公式应保持按帧。执行 LOOP，并检查离开场景后的回调取消。

<a id="scene-and-display"></a>

## 场景与显示

<a id="node-and-view-coordinates"></a>

### Node 与 View 坐标

ID: `cocos2dx.foundations.space`. 定义： [Node transform/anchor declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCNode.h), [Godot Node2D](https://docs.godotengine.org/en/4.6/classes/class_node2d.html), [Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html), [Godot 3D coordinates and metric scale](https://docs.godotengine.org/en/4.6/tutorials/3d/introduction_to_3d.html).

源位置相对父节点；锚点坐标、内容尺寸、设计分辨率和物理像素彼此不同。先为每个空间确定基、长度比例和原点，再转换位置、尺寸、速度和重力。只有明确对齐左下角到左上角的二维根空间，才可用 `(x,H-y)`；它不适用于嵌套矩形或 3D。记录源 3D 约定，不从目标反推。Godot 的米制约定不能确定源点到米的比例。既有 `cocos2dx.node.position` 仍未验证。执行 SPACE，覆盖非零锚点及父级缩放、旋转。

<a id="node-hierarchy"></a>

### Node 层级

ID: `cocos2dx.foundations.tree`. 定义： [source scene graph and z-order](https://docs.cocos2d-x.org/cocos2d-x/v3/en/basic_concepts/scene.html), [Godot CanvasItem](https://docs.godotengine.org/en/4.6/classes/class_canvasitem.html).

分别保留父变换和源局部/全局绘制顺序。UI 使用 Control，二维/三维世界对象使用 Node2D/Node3D，显式选择画布层和 z 顺序。Godot 的序列化所有权与运行时父子关系不同。分离、对象池回收和销毁是不同操作；参见 [Node 条目](cocos2dx.zh-CN.md#node)。执行 TREE，覆盖正负顺序及重设父节点时世界姿态不跳变。

<a id="sprite-display"></a>

### Sprite 显示

ID: `cocos2dx.foundations.display`. 定义： [Sprite declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCSprite.h), [Godot Sprite2D](https://docs.godotengine.org/en/4.6/classes/class_sprite2d.html), [AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html).

源帧应映射为纹理区域及裁剪、原始尺寸、轴心和旋转元数据。Sprite2D 的居中/偏移或组合 UI 矩形必须复现源锚点。保留过滤、透明度、染色和裁剪。仅纹理矩形不足以还原裁剪或旋转帧。执行 DISPLAY，使用非对称图像及边框标记，并覆盖视口边缘。

### Label

ID: `cocos2dx.foundations.text`. 定义： [Label declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCLabel.h), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html).

区分 TTF、系统字体和位图字体。字符串和对齐映射到 Label，富文本经显式转换后使用 RichTextLabel，字体资产导入为目标字体。保留包围框、行距、描边、回退字体及溢出策略；相同字号不能证明度量相同。沿用[既有 Label 条目](cocos2dx.zh-CN.md#label)，其视觉等价性尚未验证。执行 TEXT，并检查字体再分发许可。

<a id="widgets-and-layout"></a>

### 控件与布局

ID: `cocos2dx.foundations.ui`. 定义： [Button state textures](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/ui/UIButton.h), [Godot Control layout/input](https://docs.godotengine.org/en/4.6/classes/class_control.html).

按行为映射控件：Button/TextureButton 表达状态交互，容器负责适用的自动布局，NinePatchRect 负责九宫格面板，裁剪控件负责滚动和遮罩。根据源矩形推导锚点与偏移。按下/释放时机和事件拦截须独立于外观保留。容器可能覆盖子节点手动矩形。执行 UI、INPUT，不要将所有源 Node 全局替换为 Control。

### Sprite3D

ID: `cocos2dx.foundations.model`. 定义： [Sprite3D model declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/3d/CCSprite3D.h), [Godot MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html).

源模型容器可能包含网格、材质和蒙皮。使用可导入的交换资产或单独验证的解码器，再构建 Node3D/MeshInstance3D 及需要的骨骼、动画组件。把 `.c3b` 改扩展名不是转换。保留单位、绕序、法线、材质槽及绑定/静止姿态。不支持的特性需要专用适配器或明确缺口。先执行 MODEL，再评估光照差异。

### Camera

ID: `cocos2dx.foundations.camera`. 定义： [Cocos 3.x Camera API](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d6/d2b/classcocos2d_1_1_camera.html), [Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html).

源支持正交/透视投影和相机掩码。适用的二维相机运动使用 Camera2D，三维视图使用 Camera3D。推导 FOV 轴、宽高比策略及正交范围，保留近远裁剪和层含义，不直接复制掩码位。Godot 每个视口只选一个当前 3D 相机；多个同时视图可能需要独立视口组合。执行 CAMERA，比较投影标记点，不只比较截图。

<a id="animation"></a>

## 动画

<a id="actions-and-animation"></a>

### Action 与动画

ID: `cocos2dx.foundations.animation`. 定义： [Cocos Actions](https://docs.cocos2d-x.org/cocos2d-x/v3/en/actions/), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html), [AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html).

程序属性变化使用脚本 Tween，适用的预制轨道/帧动画使用 AnimationPlayer/AnimatedSprite2D。`MoveTo` 是绝对移动，`MoveBy` 是相对移动。顺序/并行组合应明确步骤、时长、缓动和回调顺序。源 action 模板/克隆不等于可重复使用的已完成 Godot Tween：每次运行创建新的、绑定所有者的 tween。验证重复、中断、移除；同名缓动需采样比较曲线。执行 ANIMATION，覆盖颜色/透明度归一化和旋转单位。

<a id="files-and-communication"></a>

## 文件与通信

<a id="fileutils-and-userdefault"></a>

### FileUtils 与 UserDefault

ID: `cocos2dx.foundations.save`. 定义： [FileUtils writable-path and file APIs](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/CCFileUtils.h), [Godot file paths](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html), [FileAccess](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html).

区分包内读取 `res://` 和存档 `user://`。小型配置沿用 [UserDefault 配方](cocos2dx.zh-CN.md#userdefault)，结构化存档采用明确的 JSON/二进制序列化。保留键默认值、编码、数值类型、刷新时机及错误。搜索路径和源存档格式需要显式路径/模式映射或导入器。Godot 序列化不会自动兼容源文件。执行 SAVE，覆盖新进程与旧版本存档。

<a id="httpclient-and-websocket"></a>

### HttpClient 与 WebSocket

ID: `cocos2dx.foundations.network`. 定义： [HttpClient declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/network/HttpClient.h), [WebSocket delegate](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/network/WebSocket.h), [Godot HTTPRequest](https://docs.godotengine.org/en/4.6/classes/class_httprequest.html), [WebSocketPeer](https://docs.godotengine.org/en/4.6/classes/class_websocketpeer.html).

为 HTTP 方法、头、正文和完成回调指定请求所有者；区分传输结果与 HTTP 状态。单个 HTTPRequest 不是并发请求池。WebSocketPeer 需轮询，须保留文本/二进制、关闭/错误及服务器协议。所有者销毁时取消或忽略回调。按实际平台匹配超时单位、TLS、认证和导出权限；不要用 Godot 多人 RPC 替换原线协议。使用可控端点执行 NETWORK。

<a id="ownership-and-assets"></a>

## 所有权与资产

<a id="ref-and-cpp-ownership"></a>

### Ref 与 C++ 所有权

ID: `cocos2dx.foundations.memory`. 定义： [Ref retain/release/autorelease](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCRef.h), [Godot node deletion](https://docs.godotengine.org/en/4.6/tutorials/scripting/nodes_and_scene_instances.html), [RefCounted](https://docs.godotengine.org/en/4.6/classes/class_refcounted.html).

源 Ref 使用引用计数和自动释放池边界，其他 C++ 值可能采用 RAII 或显式所有权。场景对象映射到 Node 并显式 `queue_free`，共享数据按需使用 Resource/RefCounted。`remove_child` 不销毁对象。引用计数循环需显式打破或使用弱引用。转换所有权意图，不对所有目标对象机械保留 `release`。执行 MEMORY，并单独检查池化回调和非 Ref 依赖。

共享所有权还保留可变对象的身份关系。两个复制的 `std::shared_ptr` 可以指向同一对象；将它们替换为独立的坐标或值记录，会丢失别名关系。应保留共享的 Resource/RefCounted 对象，或在判断回调、终局条件前显式同步所有依赖记录。最小验证：通过一个持有者修改，再从另一个持有者观察；随后移除、复用对象并重复检查。这是文档推导的所有权配方，不表示已有自动别名分析转换器。参见 [shared_ptr 定义](https://learn.microsoft.com/en-us/cpp/standard-library/shared-ptr-class?view=msvc-170)。

### TextureCache

ID: `cocos2dx.foundations.asset`. 定义： [TextureCache declarations](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/renderer/CCTextureCache.h), [Godot ResourceLoader](https://docs.godotengine.org/en/4.6/classes/class_resourceloader.html), [Resource](https://docs.godotengine.org/en/4.6/classes/class_resource.html).

源加载/缓存移除与目标资源所有权不同。导入资源使用 load/ResourceLoader；异步合约使用 `load_threaded_request`、状态检查和完成后取回。释放缓存项不等于释放所有使用者。卸载时移除长期持有者，保留仍在使用的共享资源。预加载、已加载资源和实例节点是不同阶段。执行 ASSET；用清单映射路径与子资源身份。

<a id="rendering-and-simulation"></a>

## 渲染与模拟

<a id="spritebatchnode-and-performance"></a>

### SpriteBatchNode 与性能

ID: `cocos2dx.foundations.render`. 定义： [SpriteBatchNode 3.x](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/dd/d2f/classcocos2d_1_1_sprite_batch_node.html), [Godot AtlasTexture](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html), [MultiMesh](https://docs.godotengine.org/en/4.6/classes/class_multimesh.html), [GPU optimization](https://docs.godotengine.org/en/4.6/tutorials/performance/gpu_optimization.html).

源批节点对共享纹理且兼容的精灵分组。先保留图像、顺序、混合/材质和裁剪，再评估选定渲染器的共享纹理/材质及合批。共享图集不保证一次 draw call。MultiMesh 适用于重复几何实例，但有整体剔除和行为约束，不能直接替代精灵父节点。在固定设置下记录帧时间、draw call 和内存，不声明未经测量的提速。执行 RENDER 后再考虑对象池、LOD 或实例化。

<a id="particles"></a>

### 粒子

ID: `cocos2dx.foundations.particle`. 定义： [ParticleSystem modes and position types](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCParticleSystem.h), [Godot CPUParticles2D](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles2d.html), [ParticleProcessMaterial](https://docs.godotengine.org/en/4.6/classes/class_particleprocessmaterial.html).

区分源重力/半径模式和 free/relative/grouped 位置行为。推导原生 CPU/GPU 粒子的容量、发射率、持续时间、角度单位、曲线和空间映射。半径/轨道行为可能需要有界适配器；材质支持不能证明积分相同。不要把 Creator 的随机种子或预热结论套用到 Cocos2d-x。执行 PARTICLE，使用非对称纹理和移动/缩放父节点。

<a id="physics"></a>

### 物理

ID: `cocos2dx.foundations.physics`。采用[规范物理映射](cocos2dx-physics.zh-CN.md)及其源/目标参考。PhysicsWorld/PhysicsBody 映射到 Godot 原生刚体/形状与实测配置差异；API 匹配不代表求解器等价。先对齐单位、缩放几何、质量/惯量、阻尼、材质组合、掩码、固定步长和回调阶段。证明原生能力缺口前，不翻译物理库。执行 PHYSICS；既有平台/拖拽结果仍为部分验证。

<a id="input"></a>

### 输入

ID: `cocos2dx.foundations.input`. 定义与既有范围： [EventListenerTouchOneByOne / Touch](cocos2dx.zh-CN.md#eventlistenertouchonebyone-and-touch), [Godot Input](https://docs.godotengine.org/en/4.6/classes/class_input.html).

按事件消费和所有权选择 `_input`、`_unhandled_input` 或 GUI 处理。明确指针 ID、取消与坐标转换。轮询全局 Input 状态不等价于控件消费事件。执行 INPUT，修改分发行为前检查源监听优先级。
