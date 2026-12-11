<a id="basic-game-migration-coverage"></a>

# 基础游戏迁移覆盖范围

[English](foundations.md) | 简体中文

先选择源引擎家族和版本，再查子系统及成员。文档基线为 Cocos2d-x 3.17.2、Cocos Creator 3.3.2 和 Godot 4.6/GDScript，既有引擎检查使用 Godot 4.6.3。主/次版本手册不保证所有补丁版行为；平台、渲染器、物理后端和工程设置仍是规则范围的一部分。

以下基础条目属于**文档推导提案，运行验证状态为 `unverified`**，并未增加可执行转换器。已有较窄的实现和验证结论保留在规范 API 条目中，通过链接引用，不提升其状态。最小检查是待执行测试，不是已执行结果。

<a id="source-navigation"></a>

## 源引擎导航

| 能力 | Cocos2d-x | Cocos Creator | 最小检查 |
|---|---|---|---|
| 入口与场景切换 | [Application / Director](cocos2dx-foundations.zh-CN.md#application-and-director) | [Director 与组件启动](cocos-creator-foundations.zh-CN.md#director-and-component-startup) | ENTRY |
| 游戏循环与调度 | [Scheduler](cocos2dx-foundations.zh-CN.md#scheduler-and-updates) | [组件更新与调度](cocos-creator-foundations.zh-CN.md#component-update-and-schedule) | LOOP |
| 坐标与单位 | [Node / View](cocos2dx-foundations.zh-CN.md#node-and-view-coordinates) | [Node / UITransform](cocos-creator-foundations.zh-CN.md#node-and-uitransform-coordinates) | SPACE |
| 层级 | [Node 所有权与顺序](cocos2dx-foundations.zh-CN.md#node-hierarchy) | [Node 与 Prefab](cocos-creator-foundations.zh-CN.md#node-and-prefab-hierarchy) | TREE |
| 二维显示 | [Sprite / 纹理区域](cocos2dx-foundations.zh-CN.md#sprite-display) | [Sprite / SpriteFrame](cocos-creator-foundations.zh-CN.md#sprite-and-spriteframe) | DISPLAY |
| 文本 | [Label](cocos2dx-foundations.zh-CN.md#label) | [Label 与 RichText](cocos-creator-foundations.zh-CN.md#label-and-richtext) | TEXT |
| UI | [控件与布局](cocos2dx-foundations.zh-CN.md#widgets-and-layout) | [Canvas / Widget / Layout](cocos-creator-foundations.zh-CN.md#canvas-widget-and-layout) | UI |
| 三维 | [Sprite3D](cocos2dx-foundations.zh-CN.md#sprite3d) | [MeshRenderer](cocos-creator-foundations.zh-CN.md#meshrenderer) | MODEL |
| 相机 | [相机](cocos2dx-foundations.zh-CN.md#camera) | [相机](cocos-creator-foundations.zh-CN.md#camera) | CAMERA |
| 缓动与动画 | [Action / Animate](cocos2dx-foundations.zh-CN.md#actions-and-animation) | [Tween / Animation](cocos-creator-foundations.zh-CN.md#tween-and-animation) | ANIMATION |
| 文件与存档 | [FileUtils / UserDefault](cocos2dx-foundations.zh-CN.md#fileutils-and-userdefault) | [sys.localStorage](cocos-creator-foundations.zh-CN.md#syslocalstorage-and-files) | SAVE |
| 网络 | [HttpClient / WebSocket](cocos2dx-foundations.zh-CN.md#httpclient-and-websocket) | [平台网络 API](cocos-creator-foundations.zh-CN.md#platform-network-apis) | NETWORK |
| 内存 | [Ref / C++ 所有权](cocos2dx-foundations.zh-CN.md#ref-and-cpp-ownership) | [Node / 组件销毁](cocos-creator-foundations.zh-CN.md#node-and-component-destruction) | MEMORY |
| 资产加载与卸载 | [TextureCache](cocos2dx-foundations.zh-CN.md#texturecache) | [资产管理器](cocos-creator-foundations.zh-CN.md#asset-manager) | ASSET |
| 合批与基础性能 | [SpriteBatchNode](cocos2dx-foundations.zh-CN.md#spritebatchnode-and-performance) | [UI 合批 / 实例化](cocos-creator-foundations.zh-CN.md#batching-and-performance) | RENDER |
| 粒子 | [ParticleSystem](cocos2dx-foundations.zh-CN.md#particles) | [ParticleSystem 模块](cocos-creator-foundations.zh-CN.md#particles) | PARTICLE |
| 物理 | [PhysicsWorld / PhysicsBody](cocos2dx-foundations.zh-CN.md#physics) | [PhysicsSystem / 碰撞体](cocos-creator-foundations.zh-CN.md#physics) | PHYSICS |
| 输入 | [EventDispatcher / Touch](cocos2dx-foundations.zh-CN.md#input) | [输入事件](cocos-creator-foundations.zh-CN.md#input) | INPUT |

物理比较需要对齐采样发生在模拟之前还是之后。分别比较事件顺序、计分、速度和位置，并覆盖移动刚体撞击及同时接触。短轨迹在后续分叉之前通过，只能证明该时间范围；声明玩法等价前应扩展到多次反弹，并保留长测失败。库名称相同不代表碰撞检测模式或求解参数一致。

<a id="evidence-and-implementation"></a>

## 证据与实现

采用[规则模板](RULE_TEMPLATE.zh-CN.md)，分别记录以下字段。

| 字段 | 含义 |
|---|---|
| Basis | `official-definition`、`document-derived`、`runtime-observed`；列出所有适用依据及其支持的结论 |
| Definition | 版本化源和目标参考实际定义的内容；注明歧义及缺失定义 |
| Mapping | 转换推理及前提；区分直接、配置、组合和自定义适配关系 |
| Implementation | `proposed`、实际实现链接及其子集，或明确不支持 |
| Verification | `unverified`、`partial`、`verified-in-scope`、`stale`；附精确结论和证据 |
| Dependencies | 本映射依赖的坐标、时间、生命周期、导入或渲染规则 |

一条规则可同时有官方定义与实测推理。没有官方解释的运行观察仍只是观察。依赖、后端或版本变化可能使下游结果失效。既有范围内出现错误时，先检查配置、实现和测试，再用最小反例决定是否修改规则。历史结果始终限定在实际版本内。

<a id="minimum-validation-contracts"></a>

## 最小验证合约

源与目标使用相同输入并明确预期观察。临时工程、探针和输出保存在外部；小型正式合成回归夹具可维护在 `tests/fixtures/`。

| 检查 | 最少用例及观察 |
|---|---|
| ENTRY | 冷启动、场景 A→B→A、常驻服务、后台/前台；记录初始化及清理次数 |
| LOOP | 两个依赖更新、延迟与重复回调、暂停/恢复、两种帧率；记录顺序及模拟时间 |
| SPACE | 原点、正负单位轴、非正方形矩形及锚点、变换父级、局部/世界往返、视口角；用非对称标记 |
| TREE | 添加/重设父级/分离/释放、同级绘制、保存/重新实例化；分别检查生命周期与序列化所有权 |
| DISPLAY | 裁剪图集区域、轴心、翻转、缩放、透明、裁剪、相同分辨率屏幕边缘 |
| TEXT | 数字、多行、换行、所需中日韩/从右向左文字、回退和描边；分别比较字符串、边界、基线、像素 |
| UI | 两种宽高比、锚点/尺寸变化、按钮按下/释放、裁剪、焦点、触摸；检查视觉和命中矩形 |
| MODEL | 非对称网格、材质槽、法线/绕序、缩放、父旋转；用到时增加骨骼/形变 |
| CAMERA | 正交/透视标记、宽高比、近远裁剪、层掩码、双相机；比较投影点 |
| ANIMATION | 绝对/相对变化、顺序/并行、重复 1/2 次、缓动端点/中点、回调次数、所有者移除 |
| SAVE | 文件/键缺失、Unicode/数值往返、重启、旧格式、损坏数据、写失败；指定持久性要求 |
| NETWORK | 受控本地端点：成功、HTTP/传输错误、超时、取消、场景退出、文本/二进制消息 |
| MEMORY | 重复创建/移除/销毁、池化、过期回调、共享资源、循环引用；检查持有者，不只看 RSS |
| ASSET | 共享资产、所有者退出后异步完成、资源缺失、重载、移除最后持有者；区分 CPU/GPU 释放时机 |
| RENDER | 先比较图像，再固定设置比较共享/分离材质、裁剪、透明重叠的 draw call/帧时间 |
| PARTICLE | 出生、模块曲线及空间、预热/恢复、固定随机输入、过期、不同背景、视锥边缘 |
| PHYSICS | 单位、缩放形状、重力、静止接触、反弹/摩擦、过滤、连续/离散检测、接触皮肤/边距、求解位置修正、触发器/关节及多次碰撞的固定 tick 轨迹 |
| INPUT | 指针 ID、按下/移动/释放/取消、失焦、GUI 消费、视口/相机转换 |

这些合约不是新的自动测试执行器。只执行相关检查，记录实际命令，明确未经验证组合。先正确再优化；draw call 更少不能证明输出等价或更快。

孤立稀疏效果除场景区域测量外，还应比较前景重叠及前景颜色误差。大片空背景可能稀释缺失、偏移或方向错误，使宽区域检查误通过。区分孤立与合成场景结论。

<a id="transparent-sprite-ordering"></a>

## 透明精灵排序

`unity.sprite.mesh` — 依据：[Unity 2021.3 Sprite.vertices](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-vertices.html) 与 [Sprite.triangles](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-triangles.html)；映射：文档推导，通用转换尚未经运行验证。即使源 PNG 的每个像素都不透明，Sprite 的显示轮廓仍可能来自导入器网格。应同时保留原生顶点、索引、UV、轴心、pixels-per-unit、材质与变换；只转换图片矩形和轴心不能复现自定义轮廓。凸的纯色轮廓可在限定验证后使用 Polygon2D；任意纹理网格、孔洞及三角划分需要实际拓扑。除包围盒外还应比较逐对象的轮廓重叠率，因为圆与方块可以拥有相同包围盒。当前静态 Sprite 草稿输出矩形，并将网格拓扑列为缺口。

`unity.2d.transparent-order` — 依据：[Unity 2021.3 二维排序](https://docs.unity3d.com/2021.3/Documentation/Manual/2DSorting.html)；映射：文档推导，通用转换尚未经运行验证。先保留 Sorting Layer 的排序值及层内顺序，再处理透明对象的相机距离；同时保留渲染队列、SortingGroup、排序点及相机/工程透明排序模式。正交模式沿相机观察方向比较距离，不能用层级顺序替代同层同序但深度不同的对象。固定 +Z 相机的静态快照，可在排除自定义轴、分组及 shader/深度覆盖后，按 Z 值从远到近分配绘制等级。等距离的最终顺序未经独立验证时仍须标记未解决。扁平化或重新设父节点时应保留绘制顺序。验证重叠的前景/背景及故意颠倒顺序的负对照；几何与物理检查通过，不代表游戏对象仍然可见。

<a id="physics-backend-semantics"></a>

## 物理后端语义

`PHYSICS-SHAPE-FRAME` — 依据：[Unity 2021.3 Collider2D.GetShapes](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Collider2D.GetShapes.html) 与 [GetShapeVertices](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/PhysicsShapeGroup2D.GetShapeVertices.html)；映射：提议，作为通用转换器尚未运行验证。应一起导出物理形状的顶点、类型和半径、挂载刚体标识以及 `PhysicsShapeGroup2D.localToWorldMatrix`。顶点属于挂载 Rigidbody2D 的局部坐标；没有挂载刚体的碰撞体使用世界坐标，矩阵为单位矩阵。不要再次对这些静态顶点应用 GameObject 变换。遍历所有返回形状，不能假设一个碰撞体只有一个形状。仅从世界 AABB 或尺寸重建，可能丢失坐标空间、偏移和形状分解。目标基本形状、多边形及碰撞边距仍需独立接触验证；导出的半径不能证明后端的皮肤宽度和容许穿透量一致。

`PHYSICS-BOUNDS-FLOAT32` — 依据：[Unity 2021.3 Collider2D.bounds](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Collider2D-bounds.html) 定义世界包围盒，[Bounds.size](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Bounds-size.html) 定义完整尺寸。明确的运算映射来自运行观测，验证范围为 [spec 0034](../../specs/0034-float32-bounds.zh-CN.md) 的十二项轴对齐矩形用例，状态为 `verified-in-scope`。世界坐标中的 float32 上下界相减，可能得到与几何尺寸相差一个可表示数值步长的结果。包围盒参与玩法计算时，应保留这种运算；数学等价的矩形变换不保证舍入一致。安装包中的 `Float32Geometry.axis_aligned_bounds_size` 逐步执行源坐标单位下的 float32 舍入，不支持的数值输入返回非有限结果。它需要主动接入，仅覆盖活动、无旋转、已烘焙尺寸且单位一致的矩形。禁用或未激活的碰撞体、旋转、剪切及碰撞边距需要单独映射。Unity 2021.3.45f2 / Godot 4.6.3 的原生夹具和直接替换为几何尺寸的负对照已通过，不代表整个物理后端已验证。

`PHYSICS-DAMPING-INITIALIZATION` — 依据：[Unity 2021.3 angularDrag](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Rigidbody2D-angularDrag.html)、[Godot 4.6 阻尼模式](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#enum-rigidbody2d-dampmode)与[固定版本后端实现](https://github.com/appsinacup/godot-box2d/blob/f717f7534da19fa2618b82fbcdafc040093aaafe/src/bodies/box2d_body_2d.cpp)；验证：初始化行为在限定范围内 `verified-in-scope`，不代表通用阻力系数转换。应比较实际线速度与角速度衰减，包括碰撞产生的微小自转。属性读取一致不代表后端已经应用配置。此后端进入物理空间时只在 COMBINE 模式下应用缓存的阻尼；提前配置 REPLACE 可能使求解器阻尼仍为零，其直接阻尼设置还可能叠加空间默认值。如果世界明确不需要环境阻尼，将两项工程默认阻尼设为零，并在刚体进入空间后设置 REPLACE 模式与系数。已提前配置的刚体可在进入空间后切换至 COMBINE 再切回 REPLACE。其他世界、Area、后端及空间重建需要单独检查，不应为修复一个刚体而全局删除有意设置的环境阻尼。

维护的四组轨迹比较提前配置、进入空间后配置、显式重新应用及无阻尼负对照。在 Godot 4.6.3 与 godot-box2d f717f753 下，提前配置没有产生衰减，后配置与重新应用结果一致。检查使用外部提供的原版插件，记录摘要并清理临时工程：

```sh
python tests/check_damping_initialization.py --godot /path/to/godot-editor --box2d-addon /work/addons/godot-box2d --workspace /work/damping-initialization
```

`PHYSICS-STATIC-ISOLATION` — 依据：固定版本的后端实现与合成运行回归；验证：共享墙体的隔离行为为 `verified-in-scope`，不代表完整玩法等价。除 Godot 暴露的模式外，还应检查后端实际使用的刚体类型。Box2D 不会通过静态体传播求解岛，但运动学体可以连接岛。因此，两只动态刚体接触同一面看似不动的墙时，如果墙是运动学体，可能共同决定位置求解何时结束。见 [Box2D 岛屿构建实现](https://github.com/erincatto/box2d/blob/v2.4.1/src/dynamics/b2_world.cpp)。

[godot-box2d 的 f717f753 版本](https://github.com/appsinacup/godot-box2d/blob/f717f7534da19fa2618b82fbcdafc040093aaafe/src/bodies/box2d_collision_object_2d.cpp) 在初次创建静态模式的对象时使用运动学体。对于确实静止、没有恒定速度的墙体，可在进入物理空间后，通过 PhysicsServer2D 将模式先设为 KINEMATIC、再设为 STATIC，触发后端的静态体转换。六组共享墙体验证可检出默认耦合，并验证转换后的隔离；显式运动学墙体作为负对照，仍须产生差异。后端升级或刚体、空间重建后应重新验证。这是限定版本的适配方法，不能无条件应用于所有 StaticBody2D；移动表面和其他后端需要单独检查。

使用可信、外部安装的插件运行合成回归。报告包含引擎信息、插件与检查脚本摘要以及六条轨迹；临时工程会自动清理：

```sh
python tests/check_static_body_isolation.py --godot /path/to/godot-editor --box2d-addon /work/addons/godot-box2d --workspace /work/static-isolation
```

<a id="missing-coverage-and-contributions"></a>

## 覆盖缺口与贡献

另见[跨领域检查](cross-cutting.zh-CN.md)：音频、应用/设备生命周期、异步事件、数据/引用语义、可复现验证、导入/导出及外部服务。这些扩展审查范围，不表示已有源专属实现或验证。

工程使用未覆盖成员或组合时，新建限定条目或收窄既有条目。从官方参考开始，推导并做最小验证，不把示例规则静默推广到整个引擎。

可通过[迁移问题模板（英文提交模板）](../../.github/ISSUE_TEMPLATE/migration_problem.md)提交可复现缺口，通过[规则模板（英文提交模板）](../../.github/ISSUE_TEMPLATE/migration_rule.md)提交可复用发现。[贡献指南](../migration-contributions.zh-CN.md)说明 agent 摘要和维护者检查。纯文档贡献有效，但运行验证须保留 `unverified`。
