<a id="cocos-creator-34-adaptations"></a>

# Cocos Creator 3.4 适配

[English](cocos-creator-34.md) | 简体中文

先将[家族规则](cocos-creator-family.zh-CN.md)和 [3.3 参考](cocos-creator.zh-CN.md)作为候选，再验证实际的 3.4 配置。工程检查支持限定的 3.x 元数据，导入后场景准备工具仍限定为 3.3。这些配方不代表通用 3.4 转换器。

<a id="particles--shapemodule"></a>

## 粒子 — ShapeModule

<a id="sphere-volume-and-local-transforms"></a>

### 球体内部发射与局部变换

ID: `cocos-creator.v3-4.particle.shape-birth`。源：Creator 3.4.2 CPU 粒子；目标：Godot 4.6.3 Compatibility。实现：[运行时适配器](../../src/anything_to_godot/runtime/creator_particles.gd)。验证：对[参考验收记录](../validation/creator-projectile.zh-CN.md)中受控出生字段为 `verified-in-scope`，更广的效果保真仍为 `unverified`。

官方定义：[ShapeModule](https://docs.cocos.com/creator/3.4/manual/en/particle-system/emitter.html)、[固定版本形状枚举](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/enum.ts)及 Godot [Basis.from_euler](https://docs.godotengine.org/en/4.6/classes/class_basis.html#class-basis-method-from-euler)。枚举链接是序列化形状 ID 的官方源码补充依据。

球体与半球是不同的形状。在已检查的 CPU 出生路径中，球体内部使用覆盖正负两侧的球面方向，保留源的线性半径厚度采样及随机取值顺序／种子生成。替换成一般的均匀体积采样会改变源分布。此配方依据运行观察，不能只从几何直觉推断。

形状旋转／位置独立于发射器节点变换。将角度转弧度后，以 YZX 基变换采样后的局部位置和方向，再仅对位置平移。保留已有盒体尺寸处理，不二次乘形状缩放。单轴例子不能确定欧拉角顺序；受控检查包含非零三轴旋转与局部平移。继承的非均匀缩放、沿方向对齐和随机方向／位置修饰仍需补充证据。

共享源探针支持 3.3.2 和 3.4.2。设置 `window.portBirthShapeTransforms = true` 可加入变换反例。原生出生检查器接受 `--particle-scene res://effect.tscn`，用于单独实例化目标效果。原版 Web 初始化、可信源码和目标导入由调用方负责。原有固定 3.3 对照包装器继续保留源／版本校验。

<a id="builtin-material-technique-4"></a>

### 内置材质 technique 4

ID: `cocos-creator.v3-4.particle.premultiply`。实现：运行时／shader 分支。依据：`official-definition`、`runtime-observed`；渲染验证：`verified-in-scope`，限下述 3.4.2／4.6.3 受控 RGB 材质夹具。

读取[固定版本内置 effect](https://github.com/cocos/cocos-engine/blob/v3.4.2/editor/assets/effects/builtin-particle.effect) 的 technique 与混合状态，不能仅凭粒子材质名称选择。已检查源使用 technique 4，即预乘颜色配合 alpha 混合。粒子的 alpha 在输出转换前影响采样后的 RGBA，包括 alpha 通道自身；此技术不使用 tint 属性，与普通叠加、alpha 技术分别处理。Godot [空间 shader 混合模式](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html#render-modes)描述目标混合阶段。局部参数和出生检查不能验证最终像素合成。

该技术仍使用源 alpha／一减源 alpha 混合；不能仅凭名称改用目标引擎的预乘 alpha 混合模式。黑底、白色不透明纹理、白色粒子 RGB、粒子 alpha 为 128/255 时，源端实测 RGB 为 `(32,32,32)`；漏乘额外粒子 alpha 会变成 `(128,128,128)`，被负控拒绝。

[材质夹具合约](../../specs/0010-creator-native-particles.zh-CN.md#creator-342-technique-4-材质夹具)覆盖六组合成 RGBA 和两组参考工程真实纹理。原生离屏合成用例中心 RGB MAE 为 0，真实纹理低于 0.34/255。另一次普通 Godot 4.6.3 Web Release 的八例均低于 0.67/255，两者阈值均为 2/255。这只证明不透明黑底下单个朝向相机粒子的 RGB 合成；发射时序、生命周期运动、完整效果、帧缓冲 alpha、其他背景与 HDR 仍未验证。

## 粒子 — ParticleSystem 与 Burst

### 发射阶段、计数器与容量

ID：`cocos-creator.v3-4.particle.emission-phase`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，Godot 4.6.3 上的 42 组条件、1,080 个观测、8,440 项检查通过；数量和实际接受的出生数严格一致，标量容差 `1e-6`，最大误差低于 `5.8e-8`。另有三组条件在显式播放后的 144 个真实 Director／Godot process 帧上对齐。

[ParticleSystem 更新／发射路径](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/particle-system.ts)先发射，再更新和移除粒子。容量使用更新前的批次判断，即将过期的粒子在发射阶段仍占用名额。新生粒子只推进一次，扩展寿命已耗尽时应在同次更新内移除。非循环发射在新的经过时间超过 duration 时停止，包括一次跨过边界的更新。

发射率曲线使用不取模的经过时间／duration，以及系数 1。只有累积余量严格大于 1 才发射其向下取整数量。出生寿命、速度、尺寸和旋转使用周期取模后的阶段，两者在循环时分别处理。

[Burst.update](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/burst.ts)使用周期时钟产生的半开区间，每组每次更新最多触发一次重复，并在计划时刻用系数 1 计算数量。正的非整数请求产生向上取整数量的尝试，容量可以丢弃尝试。保留源寿命扩展与漏过重复的行为，不补发所有过期事件。

[源探针](../../tests/engine/creator_particle_emission_probe.js)、[直接检查器](../../tests/engine/compare_creator_particle_emission.gd)及[帧检查器](../../tests/engine/compare_creator_particle_emission_frames.gd)使用共享[合成输入](../../tests/fixtures/creator-particle-emission/cases.json)。按年龄／寿命及已测出生参数的多重集合比较批次；池内与绘制顺序单独验证。沿用 [3.3 burst 合约](../../specs/0022-creator-particle-bursts.zh-CN.md)中的小端 float64 字节保存 delta，JSON 十进制解析可能改变严格计数边界。

范围包括非负发射率曲线、正寿命／duration、整数重复次数、非循环 burst、仅发射率循环、零／饱和容量、清除／重启，以及出生寿命／速度／尺寸 X／旋转 Z 曲线。负控覆盖阈值、非整数数量、发射率／出生阶段、发射顺序、跨时长边界及错误帧率。激活、暂停／停止标志和时钟重置、循环 burst、非常量随机流、预热、绘制顺序与完整效果像素不在本次结论内。

## 粒子 — VelocityOvertimeModule

### 局部重力、速度与销毁顺序

ID：`cocos-creator.v3-4.particle.motion-order`。源为 Creator 3.4.2 CPU 粒子，目标为 Godot 4.6.3 有界位置适配器。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，68 组条件、3,040 个观测、21,726 项检查，容差 `2e-5`，最大误差低于 `5.4e-6`。

[CPU 更新](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/renderer/particle-system-renderer-cpu.ts)先扣减剩余寿命，变为负值才销毁，恰好为零仍可观测。重力先累计到基础速度，[速度模块](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/animator/velocity-overtime.ts)再叠加局部模块速度，将修正系数应用于总和，最后积分位置。曲线使用更新后的年龄，并遵循[共享关键帧规则](cocos-creator.zh-CN.md#realcurve--关键帧查找与阶梯边界)。粒子加速度与物理世界重力分别读取。

随寿命变化的速度轴曲线在零重力时也走位置适配路径；加速度为零不代表生命周期曲线恒定。此路径禁用原生 CPU 粒子的重力和初速度，让积分只发生一次。零重力且速度轴恒定时，保留原生路径及其速度倍率曲线。[源探针](../../tests/engine/creator_particle_motion_probe.js)和[目标检查器](../../tests/engine/compare_creator_particle_motion.gd)从声明的条件和原始出生随机取值开始，不复制源端位置。覆盖零／正／负重力、单位／三轴旋转、30／60 Hz、可变步长、精确寿命边界、随机范围速度／倍率及线性／阶梯／三次曲线。错误倍率顺序、零重力时冻结曲线和提前销毁均被负控检出。正式维护的[合成参考](../../tests/fixtures/creator-particle-motion/reference.json)可在没有源游戏时运行回归；配置见 [spec 0010](../../specs/0010-creator-native-particles.zh-CN.md#controlled-motion-and-scalar-curves)。

范围限单粒子、局部模拟／速度、单位缩放、单位祖先变换，以及关闭预热后的显式更新。纯原生运动、其他祖先变换、时变重力、burst 调度、对象池、自动播放及运动图像一致仍未验证。

<a id="input--eventmouse"></a>

## 输入 — EventMouse

<a id="eventmouse-wheel-values"></a>

### EventMouse 滚轮数值

ID: `cocos-creator.v3-4.web.wheel`。范围：Creator 3.4.2 Web 与 Godot 4.6.3 Web。实现：[显式可选运行时辅助类](../../src/anything_to_godot/runtime/creator_web_wheel.gd)、[合约](../../specs/0040-creator-web-wheel.zh-CN.md)。验证仅覆盖参考中记录的浏览器输入；原生系统／设备输入仍未验证。

官方 [Creator Web 源码](https://github.com/cocos/cocos-engine/blob/v3.4.2/pal/input/web/mouse-input.ts)报告 `scrollY = -5 * deltaY`，不转换 delta mode；[Godot Web 源码](https://github.com/godotengine/godot/blob/4.6.3-stable/platform/web/display_server_web.cpp)对像素、行、页输入采用不同归一化。这些官方源码补充了普通滚轮 API 描述没有说明的单位。只复制玩法敏感度会改变行为，所有目标 factor 统一乘固定倍率也无法兼容 delta mode 变化。

先保留与目标事件对应的原始 DOM 增量，再应用源玩法敏感度／限制。在 `_input` 中消费记录，包括水平事件与被 UI 消费的事件；在合适的玩法路径应用结果。不要在 DOM 回调中直接触发玩法。辅助类随所属场景附加／移除，检查队列失败，并测试连续／混合模式事件。安装和未支持路径见合约。

单独检查 UI 的事件消费。Godot 的 [Control.mouse_force_pass_scroll_events](https://docs.godotengine.org/en/4.6/classes/class_control.html#class-control-property-mouse-force-pass-scroll-events) 默认为 true，仅设置 `MOUSE_FILTER_STOP` 不会阻止滚轮传播。原版面板会拦截滚轮时，应在对应拦截控件上关闭此标志，并保留 `_unhandled_input` 玩法路径。参考检查了打开选项后面板上的滚轮，以及随后移回游戏的滚轮；被 UI 消费的事件不能留下过期 DOM 记录。

<a id="physics--materials-and-body-configuration"></a>

## 物理 — 材质与刚体配置

<a id="fixed-dynamic-material-family"></a>

### 固定动态材质族

ID: `cocos-creator.v3-4.cannon.material-family`。源：已检查的 Creator 3.4.2 Cannon.js 配置；目标：Godot 4.6.3 的 GodotPhysics3D。依据：`document-derived` 及局部运行观察。验证：`partial`，尚未证明碰撞轨迹等价。

先核对[源刚体合约](https://docs.cocos.com/creator/3.4/manual/en/physics/physics-rigidbody.html)、所选后端的材质合并规则及 [Godot PhysicsMaterial](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html)。Creator 3.4.2 [固定 @cocos/cannon 1.2.8](https://github.com/cocos/cocos-engine/blob/v3.4.2/package.json)，其[固定修订 narrowphase](https://github.com/cocos/cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/world/Narrowphase.js)定义乘积系数路径。须识别实际后端与各形状／默认材质；其他 Creator 物理后端需要自己的规则。

场景只有一种动态材质族、其余碰撞体均静态时，可用 GodotPhysics 材质标记表示源的乘积系数。令源动态摩擦／弹性为 `mu`／`e`，各静态材质为 `mu_s`／`e_s`：

| 目标材质 | 摩擦 | 弹性 | 标记 |
|---|---|---|---|
| 动态材质族 | `mu * mu` | `e * e / 2` | `rough=false`、`absorbent=false` |
| 静态表面 | `mu * mu_s` | `abs(e * e_s - e * e / 2)` | `rough=true`；弹性差为负时 `absorbent=true` |

此参数配方要求系数在 `[0,1]`，没有源配对覆盖，每个目标刚体只有一种材质，接触仅发生在动态同族之间或动态／静态之间。它不是多个动态材质族的通用编码，也不适用于 Jolt。保留所需合并系数不意味着接触求解器相同。

同时对齐形状尺寸／中心、碰撞掩码、重力、步长、线性／角阻尼及质量属性。目标自动质心可能消除源碰撞体偏移造成的力矩；使用自动惯量前须检查实际后端数值。无碰撞飞行、首次接触、回调阶段、反弹和静止运动分别比较。反弹／静止失败与状态发布时序分别保留。

<a id="physics-snapshot-publication"></a>

### 物理快照发布阶段

ID: `cocos-creator.v3-4.physics.snapshot-phase`。依据为官方实现及限定运行检查。范围：GodotPhysics3D 4.6.3、60 Hz，在依次等待 `physics_frame` 与 `process_frame` 后观察；其他采样路径需要自己的阶段定义。

对应版本的 [Godot 主循环](https://github.com/godotengine/godot/blob/4.6.3-stable/main/main.cpp)先同步并发布物理查询，再执行物理处理，随后推进服务器。因此，步进后的服务器快照与节点已发布的变换／速度或接触回调可能属于不同的已完成步骤。比较时须分别记录服务器接触／状态和节点／回调发布，并明确步骤身份。

[独立原生检查](../../tests/engine/validate_physics_snapshot_phase.gd)在新建的 60 Hz GodotPhysics3D 工程中使用两个球。81 项检查覆盖节点变换／速度与前一服务器快照的关系、接触／回调阶段，以及碰撞时会出错的同一行混合阶段对照。它检查采样，不证明 Creator 接触响应等价。

```sh
godot --headless --path /work/physics-fixture --script /work/anything-to-godot/tests/engine/validate_physics_snapshot_phase.gd -- --output /work/evidence/snapshot-phase.json
```

输出父目录须存在，输出文件使用新的绝对路径。四组参考夹具的源／服务器首次接触步一致；源回调及目标发布阶段仍分别记录。反弹／静止差异仍未通过验收。

<a id="contact-compliance-and-penetration-correction"></a>

### 接触软度与穿透修正

ID: `cocos-creator.v3-4.cannon.contact-softness`。源为使用固定 Cannon.js 后端的 Creator 3.4.2，目标为 GodotPhysics3D 4.6.3。依据是官方定义及六组原版正碰条件与原生参数对照。诊断在该范围内已验证，尚未实现兼容接触响应的适配器。

源[接触方程](https://github.com/cocos-creator/cocos-cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/equations/ContactEquation.js)包含带符号穿透、恢复系数及[约束系数](https://github.com/cocos-creator/cocos-cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/equations/Equation.js)，其修正会影响物理速度。Godot 的[刚体接触求解器](https://github.com/godotengine/godot/blob/4.6.3-stable/modules/godot_physics_3d/godot_body_pair_3d.cpp)将位置偏置冲量与反弹分开处理。因此，材质系数相同不保证碰撞后速度相同。

对于独立正碰法向约束，且外力为零、角运动耦合可忽略时，令 `g` 为带符号接触间距、`uA/uB` 为求解前法向速度、`wA/wB` 为质量倒数，`a/b/eps` 为实测源约束系数。法向冲量大小为 `q = (-a*g + b*(1+e)*(uA-uB)) / (wA+wB+eps)`，`uA_after = uA - q*wA`。这个限定诊断解释了六组原版的立即反弹，不是通用求解器、多接触或摩擦映射。

拟合材质前同时改变碰撞速度及初始间距。参考中的固定材质在不同穿透下产生不同的有效反弹比例；将目标 bounce 拟合到单个用例会在其他条件下失败。增加已测迭代次数或降低形状 bias 都不改变原生正碰恢复结果，也不补齐源的这项耦合。须保留失败，不能修改容差或统一乘恢复倍率来声称等价。

维护中的[原生检查](../../tests/engine/validate_physics_contact_response.gd)遵循 [spec 0041](../../specs/0041-native-contact-response.zh-CN.md)，覆盖 18 个用例及位置对照：显式[形状 bias](https://docs.godotengine.org/en/4.6/classes/class_shape3d.html#class-shape3d-property-custom-solver-bias) 0.2 改变位置修正，反弹不变；shape bias 为零选择默认值。在固定版本的刚体路径中，仅改变空间默认 bias 并非有效对照，实现使用 0.8 的回退值。参数读回之外，还须验证实际效果。

```sh
godot --headless --path /work/physics-fixture --script /work/anything-to-godot/tests/engine/validate_physics_contact_response.gd -- --output /work/evidence/contact-response.json
```

夹具工程须显式选择 GodotPhysics3D 及 60 Hz。原生检查通过只确认目标的受测行为，不证明源一致。依赖源接触响应的游戏，在独立验证的实现补齐前仍属未解决。
