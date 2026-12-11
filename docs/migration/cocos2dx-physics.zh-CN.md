<a id="cocos2d-anything-to-godot-2d-physics"></a>

# Cocos2d-x 到 Godot：2D 物理

[English](cocos2dx-physics.md) | 简体中文

范围：Cocos2d-x 3.17.2 / Chipmunk 7.0.1 到 Godot 4.6.3 / GodotPhysics2D。以下是限定配方，不是自动 API 替换。优先原生 Godot，先查单位、几何、设置和求解。证据来自[官方场景参考](../validation-inputs.zh-CN.md#official-physics)。

<a id="selecting-the-implementation"></a>

## 选择实现

先找对应原生刚体、形状、查询或关节。对齐轴与单位、缩放几何、质量/惯性、重力、阻尼、材质组合、过滤、固定步及求解设置。使用相同初态/输入，找首个不同 tick；分开观察事件、刚体和显示位置。

先匹配配置，再做原生求解器上的限定适配；有真实能力缺口才评估匹配库，再考虑源码库移植。记录已查设置和剩余差异，同名类或画面不同不足以证明必须换库。

<a id="world--physicsworld"></a>

## 世界 — PhysicsWorld

### setGravity / step

ID: `cocos2dx.physics.world-step`。关系：配置和积分配方。验证：`partial`。

[Cocos](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsWorld.cpp) 默认重力 `(0,-98)`，[Godot](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-physics-2d-default-gravity) 默认向下980。若源单位对应目标像素，设98并反转Y，不假设通用米/像素。源无阻尼时关闭目标默认阻尼，步长相同。

Chipmunk先位置后速度；Godot普通积分使用更新速度，恒重力每步差 `gravity * dt²`。[限定适配器](../validation-inputs.zh-CN.md#official-physics) 在[积分回调](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#class-rigidbody2d-private-method-integrate-forces)且无接触时修正位移。启用接触报告，支撑面上强行修正会抖动。新反弹接触按受测配对系数补偿先施加的重力。仅适用恒重力、统一材质，不保证任意力/阻尼/约束。

<a id="bodies--physicsbody"></a>

## 刚体 — PhysicsBody

### createCircle / createBox / createEdgeSegment

ID: `cocos2dx.physics.shapes`。关系：原生形状和刚体配置。验证：`partial`。

使用 [RigidBody2D](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html)、静态体和形状。检查缩放后的尺寸、偏移、边框/半径和类型。例如半径8、节点缩放2.6，实际半径20.8；视觉大小不是碰撞大小证据。

### setMass / material

ID: `cocos2dx.physics.material`。关系：参数转换并保留派生状态。验证：`partial`。

[Cocos](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsBody.cpp) 显式质量可不重算已有转动惯量；不能被 Godot 自动惯性静默替换。均匀圆形检查 `I = density * PI * radius⁴ / 2`，源单独改质量时保留实际 moment。

Chipmunk摩擦/弹性两值相乘；[Godot](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html) 组合不同。受测源双方0.5时，目标双方摩擦0.25、非absorbent bounce0.125可匹配配对系数；不是任意材料的通用映射。撞击和静止接触都要查，系数相同不等于时序相同。

<a id="contacts--eventlistenerphysicscontactwithbodies"></a>

## 接触 — EventListenerPhysicsContactWithBodies

### onContactBegin

ID: `cocos2dx.physics.one-way`。关系：部分原生替代。验证：`partial`。

若源平台回调仅接受向下接触法线，可用[单向形状](https://docs.godotengine.org/en/4.6/classes/class_collisionpolygon2d.html#class-collisionpolygon2d-property-one-way-collision)实现上穿下落。先明确方向和所有权；不翻译任意接触回调。生命周期、保留、穿透偏置和冲量阶段仍不同，保留量化差异，落地成功不能证明等价。

<a id="joints--physicsjointpin"></a>

## 关节 — PhysicsJointPin

### construct / setMaxForce

ID: `cocos2dx.physics.drag`。关系：组合配方。验证：`partial`。

源关节为 Chipmunk pivot，[PinJoint2D](https://docs.godotengine.org/en/4.6/classes/class_pinjoint2d.html) 拓扑近似，但 [PhysicsServer2D](https://docs.godotengine.org/en/4.6/classes/class_physicsserver2d.html#enum-physicsserver2d-jointparam) 明确 GodotPhysics 忽略 pin 的 `JOINT_PARAM_MAX_FORCE`。设置参数不证明约束生效。

[当前适配](../validation-inputs.zh-CN.md#official-physics)保留原生点约束，用拾取点有效质量矩阵、角惯量与 `max_force * dt` 最大冲量限制锚点需求。60Hz bias为0.15，依据[Cocos包装](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/physics/CCPhysicsJoint.cpp)，不假定底层默认。它是局部控制器，不是新物理引擎。保留指针 ID，在释放/取消/失焦销毁锚点与约束。中心拖拽已比较，偏心、多约束及持续碰撞施力需另验。

<a id="validation-method"></a>

## 验证方法

按真实物理 tick 比较，不按渲染帧或墙钟。追赶时一显示帧可多物理步；60Hz轨迹用 `--fixed-fps 60` 并断言 `Engine.get_physics_frames()` 连续。截图读取前不能推进源模拟，采图与模拟分开。

[比较器](../../scripts/compare_physics_traces.py)拒绝缺失/非有限/错位帧，并按明确容差报告位置和速度。撞击差一帧可能位置小、瞬时速度大，仍须显式保留。来源、复现及体验验收见[验证输入](../validation-inputs.zh-CN.md#official-physics)。
