<a id="legacy-cocos-creator-mappings"></a>

# 旧版 Cocos Creator 映射

[English](cocos-creator-legacy.md) | 简体中文

范围：Creator 1.0.1 应用直接管理的 Chipmunk 行为与 Godot 4.6.3。这些配方独立于 Creator 2.4/3.x 资产转换。

<a id="physics--directly-managed-chipmunk-space"></a>

## 物理 — 直接管理 Chipmunk 空间

<a id="spacestep--force-and-position-phases"></a>

### Space.step — 力与位置阶段

规则 ID：`cocos-creator.legacy.cp.free-flight-phase`。

规范 0025 自由飞行夹具为 `verified-in-scope`。

观察源先用输入速度推进位置，再用重力更新速度。比较前先对齐单位、Y 方向、阻尼及步长。

无接触用例中，原生 RigidBody2D 设置 custom_integrator=true，在 _integrate_forces 中更新重力可复现力阶段。RigidBody2D 合约定义覆盖机制，夹具证明已检查阶段。接触及变 dt 另验。

参考：[无接触 Chipmunk 运动阶段](../../specs/0025-chipmunk-motion-phase.zh-CN.md)、[RigidBody2D contract](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#class-rigidbody2d-property-custom-integrator)。

<a id="collision-callbacks--event-and-removal-phases"></a>

### 碰撞回调 — 事件与移除阶段

规则 ID：`cocos-creator.legacy.cp.contact-phase`。

证据为 runtime-observed 源行为；产品未实现目标接触适配。

保留回调阶段、显示状态依赖和步后修改。物理已推进时，源回调可能仍从节点前一显示位置生成效果。视觉旋转和刚体旋转分开。

使用原生接触信号替换前先验证时间。Shape2D 查询可支持显式协调事件阶段，但顺序和成员须独立检查。

单独对齐材质组合：Godot PhysicsMaterial 按标志加减 bounce、选择 friction，系数相同不代表响应相同。规范 0026 要求接触响应、同时事件及移除验收。

参考：[Shape2D queries](https://docs.godotengine.org/en/4.6/classes/class_shape2d.html#class-shape2d-method-collide)、[PhysicsMaterial](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html)、[旧版 Creator 接触、输入与所有权探针](../../specs/0026-creator-legacy-contact-lifecycle.zh-CN.md)。

<a id="input--keyboard-listeners"></a>

## 输入 — 键盘监听

<a id="pressrelease--source-state-overrides"></a>

### 按下/释放 — 源状态覆盖

规则 ID：`cocos-creator.legacy.input.key-overrides`。

证据为源夹具 runtime-observed；目标实现未验证。

每次按下设角速度的控制器使用最后按键语义。若任一方向释放都清零，原生轴轮询会在另一键仍按住时改变行为，须显式保留转换。

角度限制、速率、炮管尺寸和发射变换来自源配置。精灵视觉角与物理角分开。源探针见规范 0026。

参考：[旧版 Creator 接触、输入与所有权探针](../../specs/0026-creator-legacy-contact-lifecycle.zh-CN.md)。

<a id="ownership--node-and-independent-body"></a>

## 所有权 — 节点与独立刚体

<a id="nodedestroy--external-physics-lifetime"></a>

### Node.destroy — 外部物理生命周期

规则 ID：`cocos-creator.legacy.node.destroy-physics-owner`。

证据为源夹具 runtime-observed；目标实现未验证。

节点退场和独立物理刚体退场是不同操作。保留源销毁边界和延迟失效。将目标刚体生命周期绑定到视觉节点前检查后续碰撞。

本结论仅适用夹具的应用直接管理空间，不是所有 Creator 物理组件。刻意修复源所有权行为须记录为行为变更。
