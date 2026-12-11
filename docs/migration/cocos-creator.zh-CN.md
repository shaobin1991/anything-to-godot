<a id="cocos-creator-to-godot-api-and-data-mappings"></a>

# Cocos Creator 到 Godot API 与数据映射

[English](cocos-creator.md) | 简体中文

范围：Creator 3.3.2 序列化数据 → Godot 4.6.3。这些是分别标注验证状态的有界配方，不代表整个引擎自动转换。输入包含导入元数据，不是成品游戏提取流程。

[Creator 基础映射](cocos-creator-foundations.zh-CN.md)提供子系统级文档推导。尚未实测的基础提案不会提升下列实现证据。

<a id="scene-graph--node-and-prefab"></a>

## 场景图 — Node 与 Prefab

<a id="local-transforms-and-instantiated-property-overrides"></a>

### 局部变换与实例属性覆盖

规则 ID：`cocos-creator.v3.node.prefab`。

实现为预制体展开；验证 `partial`。

用源局部位置、四元数和缩放构建 Node3D 层级。读取编写组件值前先解析 PrefabInfo/PrefabInstance 继承。标量属性覆盖与节点/组件目标覆盖不同；目标缺失或歧义须失败，不能保留默认值。已测子集不含 mounted/removed 成员。

参考：[prefab expansion](../../src/anything_to_godot/creator_prefabs.py)、[Creator 3.3 prefab guide](https://docs.cocos.com/creator/3.3/manual/en/asset/prefab.html)、[Godot PackedScene](https://docs.godotengine.org/en/4.6/classes/class_packedscene.html)。

<a id="nodeposition--repeated-numeric-accumulation"></a>

### Node.position — 重复数值累加

规则 ID：`cocos-creator.v3.node.position-accumulation`。

验证 `verified-in-scope`：开场、480 帧战斗、1500 帧推进中的角色/背景轨迹及背景回绕。任意变换和更长会话未检查。

观察到源 JavaScript 背景坐标按双精度累加。默认 Godot Vector3 分量为 32 位，GDScript 标量 float 为 64 位；逐次修改 position.z 会逐步舍入。依赖重复累加时，以独立 float 为权威，每帧只写一次向量，保留回绕条件与顺序。双精度 Godot 构建另验。限定轨迹最大背景误差由约 0.00012207 降至 0.00000254 世界单位，未放宽容差。

参考：[Vector3](https://docs.godotengine.org/en/4.6/classes/class_vector3.html)。

<a id="rendering--mesh-and-material"></a>

## 渲染 — 网格与材质

<a id="vertex-bundles-and-triangle-primitives"></a>

### 顶点 bundle 与三角形图元

规则 ID：`cocos-creator.v3.mesh.arrays`。

实现为网格解码器及场景构建器；验证 `partial`。

导入元数据定义交错顶点 view、格式及索引 view。按明确 stride/offset/count 解码并校验每个索引。保留导入坐标及节点缩放，不猜 FBX 单位。Godot ArrayMesh 正面为顺时针，须反转三角形绕序。当前只支持未压缩 float 静态几何；蒙皮、形变、压缩/归一化和多流布局另需规则。

参考：[mesh decoder](../../src/anything_to_godot/creator_mesh.py)、[scene builder](../../scripts/build_creator_scene.gd)、[Godot ArrayMesh](https://docs.godotengine.org/en/4.6/classes/class_arraymesh.html)、[Creator 3.3.2 GFX definitions](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/gfx/base/define.ts)。

### builtin-unlit

规则 ID：`cocos-creator.v3.material.unlit`。

验证 `partial`。默认使用源纹理的无光照 StandardMaterial3D，alpha blend 按源技术关闭背面剔除。Godot 4.6.3 Compatibility 中已测白色染色/不透明纹理采用下述限定颜色适配。每种技术仍需比较透明、深度、色彩空间及混合，材质名称不证明等价。其他效果和自定义源 shader 尚未解决。官方 effect 源码作为手册页面无法获取时的参考后备。

参考：[Creator 3.3.2 unlit effect source](https://github.com/cocos/cocos-engine/blob/v3.3.2/editor/assets/effects/builtin-unlit.effect)、[Godot BaseMaterial3D](https://docs.godotengine.org/en/4.6/classes/class_basematerial3d.html)。

<a id="opaque-unlit-color--compatibility-round-trip"></a>

### 不透明无光照颜色 — Compatibility 往返

规则 ID：`cocos-creator.v3.material.opaque-compat-color`。

验证 `verified-in-scope`：固定教程八个白色染色不透明材质和四张受控图，其他技术/管线为部分验证。

默认路径采样背景红通道有约 2–7/255 系统误差。仅 Godot 4.6.3 Compatibility 使用小型原生 unshaded spatial shader 和既有粒子颜色 roundtrip LUT，保留源纹理/UV、原生几何、剔除和不透明深度。八个 alpha 材质仍用 StandardMaterial3D；非白染色、其他版本/渲染器保留默认路径。两路径都保留原材质 UUID 供检查。复用系数保留 Godot MIT 声明。假定默认曝光/tonemapping，不是任意 HDR 或颜色管理适配。

参考：[a small native unshaded spatial shader](../../src/anything_to_godot/runtime/creator_unlit.gdshader)、[their Godot MIT notice](../../src/anything_to_godot/runtime/GODOT_LICENSE.txt)、[Godot spatial shaders](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html)。

<a id="antialiasing--align-source-samples-before-diagnosing-edge-geometry"></a>

### 抗锯齿 — 先对齐源采样数再诊断边缘几何

规则 ID：`cocos-creator.v3.render.msaa`。

验证 `verified-in-scope`：固定 WebGL 基线及配置的原生 4× 3D MSAA。

读取源 context 属性与实际采样数；原 Web 构建 antialias=true、四采样。可玩配置持久化 Viewport.MSAA_4X，其枚举索引 2 不是采样数。原生配置数与源 GPU 实测数分别记录。MSAA 处理几何边缘，3D/2D 设置独立。不能因边缘像素不同就偏移 UI 或改碰撞体/模型。原生 4× MSAA 解决结算边缘门槛，独立不透明颜色修正解决数字区域受背景主导的颜色误差。菜单/开场/数字夹具/结算共十六个区域以原阈值通过，不证明自然粒子/动画时钟、任意设备或完整游戏等价。

参考：[Godot MSAA](https://docs.godotengine.org/en/4.6/tutorials/3d/3d_antialiasing.html)、[Creator 渲染基线设置](../../specs/0014-creator-render-baseline.zh-CN.md)。

<a id="camera--orthographic-projection"></a>

## 相机 — 正交投影

### orthoHeight

规则 ID：`cocos-creator.v3.camera.ortho`。

验证 `partial`。Creator 3.3 正交半高度映射为 Godot Camera3D 完整竖直 size 的两倍，保留宽高比约定、旋转和近远裁剪。源半高 45 → 目标 90；720×1280 时已测玩家 (0,0,15) 投影为 (360,853.3333)。其他宽高比策略及透视未检查。固定版相机源码是版本 API 页面无法获取时的官方后备。

参考：[Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html)、[Creator 3.3.2 camera component](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/components/camera-component.ts)。

<a id="animation--scalar-curve-channels"></a>

## 动画 — 标量曲线通道

### VectorTrack / ColorTrack

规则 ID：`cocos-creator.v3.animation.curve`。

实现为曲线准备及原生轨道构建。显式片段时刻采样 `verified-in-scope`，完整播放仍 `partial`。

线性及无权重三次 Hermite 标量通道转为 Godot Animation Bezier 轨道。段长 dt 的 X 手柄偏移为 ±dt/3，Y 偏移为源导数乘相应 X；线性段用割线斜率。值与导数同时应用单位、UI 轴及颜色归一化。片段速度/循环独立于 key 时间。含 constant 段通道仍回退 60 Hz value track，间断为近似。加权切线、easing、不支持 binding/片段模式失败。

欧拉动画 Node3D 在赋源四元数前设置 `rotation_order = EULER_ORDER_YZX`。静态四元数不依赖欧拉顺序，但之后写 rotation_degrees 依赖。源公共 Quat.fromEuler(20,30,40) 探针和动画四元数采样符合 YZX；目标默认 YXZ 不同，其他源版本须复查。

比较器对固定原运行时检查 20 个显式时间/200 个局部姿态。位置最大误差 7.463e-5、缩放 2.065e-7、符号不变四元数分量距离 2.594e-7、颜色约一个 8 位单位；容差分别 2e-4、2e-4、1e-5、1/255+1e-6。教程场景/预制体共有 162 个原生 Bezier 通道，无采样回退。不证明所有时刻、完整世界变换、自动帧顺序、截图或粒子。

参考：[curve preparation](../../src/anything_to_godot/creator_animation.py)、[scene builder](../../scripts/build_creator_scene.gd)、[Godot Animation Bezier tracks](https://docs.godotengine.org/en/4.6/classes/class_animation.html#class-animation-method-bezier-track-insert-key)、[Creator 3.3.2 curve parameters](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/curves/real-curve-param.ts)、[animation guide](https://docs.cocos.com/creator/3.3/manual/en/animation/)、[Node3D.rotation_order](https://docs.godotengine.org/en/4.6/classes/class_node3d.html#class-node3d-property-rotation-order)、[animation comparator](../../tests/engine/compare_creator_animation.gd)。

<a id="animationplay--first-update-and-initial-pose"></a>

### Animation.play — 首次更新与初始姿态

规则 ID：`cocos-creator.v3.animation.start-clock`。

实现为原生 AnimationPlayer 适配器；三段固定片段、13 个活跃时钟检查和五张自动动画图/20 区域为 `verified-in-scope`；任意 API 及完整游戏仍 `partial`。

观察到 Creator 3.3.2 首次更新先采样 time=0，再累计 delta。只在经哈希 package.json 确认精确该版本时启用；缺版本/其他版本维持默认原生时钟待比较。在原生 AnimationPlayer 附小脚本，手动回调模式，开始 advance(0)、首 process 更新保持、之后用 delta 推进。保留原生轨道/插值，避免首帧结算条和遮罩不符。Godot play 通常在处理时应用变化，手动模式允许显式推进。其他版本、混合/队列、倒放、暂停/恢复及变帧率另验。

场景比较器 `--mode animation` 在视觉重启后禁粒子检查自然片段推进；`--mode live` 用于全粒子诊断。循环时间按 duration 取模。默认 controlled seek 指定姿态，不能证明时序。动画通过与未控制粒子图失败分别报告。

参考：[native player adapter](../../src/anything_to_godot/runtime/creator_animation_player.gd)、[Godot play()](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html#class-animationplayer-method-play)、[manual callback mode](https://docs.godotengine.org/en/4.6/classes/class_animationmixer.html#enum-animationmixer-animationcallbackmodeprocess)、[Creator 动画起始时钟与场景播放检查](../../specs/0016-creator-animation-clock.zh-CN.md)。

<a id="effects--particlesystem"></a>

## 效果 — ParticleSystem

<a id="material-and-texture-dependencies"></a>

### 材质与纹理依赖

规则 ID：`cocos-creator.v3.particle.dependencies`。

依赖收集夹具和固定教程为 `verified-in-scope`，目标效果保真 `partial`。

收集每个 ParticleSystem 的 _materials、renderer._mainTexture 及材质属性纹理。粒子配置与网格 unlit 收集分开，共享纹理不代表相同 shader。展开组件已保留发射器/模块设置。当前准备器复制依赖并哈希材质，不翻译 shader 或创建目标发射器。教程找到 11 个粒子材质，共享纹理由 22 增至 33，限定范围无缺引用。

<a id="texture-import--png-pixels"></a>

### 纹理导入 — PNG 像素

规则 ID：`cocos-creator.v3.particle.texture-import`。

实现在场景准备器。固定教程 11 张粒子 PNG 的解码 RGBA8 相等为 `verified-in-scope`，完整渲染 `partial`。

粒子材质或 renderer._mainTexture 引用的 PNG 声明无损导入，禁用自动 3D 压缩、process/fix_alpha_border 和 process/premult_alpha。默认透明边缘修复会改变边缘 RGB，含部分非零 alpha 像素，所以文件相同不等于运行像素相同。其他材质引用时保持共享，不复制/重绘掩盖问题。

同时校验声明及导入纹理 RGBA8 回读；图像比较器检查实际发射器纹理哈希和图像阈值。这保留 PNG 像素，不证明任意预处理、压缩、mipmap 或采样器行为。运行使用正常导入纹理，导出不依赖原始图像文件。

参考：[scene preparation](../../src/anything_to_godot/creator_scene.py)、[Godot 4.6 texture import parameters](https://docs.godotengine.org/en/4.6/classes/class_resourceimportertexture.html#class-resourceimportertexture-property-process-fix-alpha-border)、[Creator 粒子纹理像素](../../specs/0015-creator-texture-pixels.zh-CN.md)。

<a id="mainmodule--shapemodule--birth-random-parameters"></a>

### MainModule / ShapeModule — 出生随机参数

规则 ID：`cocos-creator.v3.particle.birth-parameters`。

原生粒子适配器实现。12 个固定发射器的 82 个即时出生用例/1584 检查为 `verified-in-scope`，生命周期随机和完整效果 `partial`。

仅 Creator 3.3.2 使用观察到的整数种子选择器：floor(U*2147483647)，之后 `(seed*9301+49297)%233280 / 233280`。起始 min/max 颜色按字节插值并截断；后续粒子 seed 与出生选择器分开。共享 seed 或单标量曲线正确不能证明每模块随机绑定正确。未经校准或缺少源版本元数据时使用原生采样，尚未声明源一致性。

该版本圆/圆锥底面和半球半径在线性上下界插值，改为平方/立方根会改变分布。保留 box 轴抽样顺序，不额外抽角度；半球先 Z 后方位角、半径。适用形状覆盖厚度 0/0.35/1；其他形状变换、对齐/随机方向和 arc 另验。精确数值由固定源运行检查，不从其他版本推断。

compare_creator_particle_births.py 无界面检查参数/抽样顺序，随后 `compare_creator_scene_render.py --mode live --particle-random 0.5` 做可重复整场诊断。固定 uniform 是诊断输入，不是可移植 RNG seed。两次源图像像素相同但跨引擎完整图仍失败，不提升为生命周期、运动或图像等价。

参考：[native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd)、[Creator 3.3 ShapeModule](https://docs.cocos.com/creator/3.3/manual/en/particle-system/emitter.html)、[Creator 固定输入粒子出生](../../specs/0017-creator-particle-births.zh-CN.md)。

### RealCurve — 关键帧查找与阶梯边界

ID：`cocos-creator.v3.particle.curve-keys`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，共享粒子采样器与 Creator 3.3.2、3.4.2 对照，限夹取外推及无权重的线性、常量、三次标量曲线。

[RealCurve.evaluate](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/curves/curve.ts)先查找关键帧，再做区间插值。[固定版本查找](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/algorithm/binary-search.ts)使用 `1e-6` 时间匹配范围。相邻关键帧很近时，保留二分查找选中的关键帧，它不一定是最近的关键帧。超出曲线区间时，先应用外推；本次适配器验收范围为夹取。源查找范围与轨迹比较容差是不同的约束。

阶梯曲线在切换点使用匹配关键帧的值；使用前一段会改变速度及后续位置。[源探针](../../tests/engine/creator_particle_curve_probe.js)和[原生检查器](../../tests/engine/compare_creator_particle_curves.gd)在每个版本覆盖九种配置、108 个时刻，包含精确、邻近和密集关键帧；最大标量误差低于 `3e-16`。原生烘焙曲线、加权／缓动插值及其他外推方式仍需单独验收。

<a id="emission-simulation-and-drawing-scale"></a>

### 发射、模拟与绘制缩放

规则 ID：`cocos-creator.v3.particle.native-cpu`。

实现为运行适配器和独立 billboard shader；验证 `partial`，详见规范 0010。

源发射调度器每次出生用一个原生 CPUParticles3D，独立保留发射率与随机 lifetime，避免 amount/lifetime 舍入改变发射率。普通模拟/生命周期资源由 Godot 负责，shader 映射 billboard/帧 UV。有界适配包含循环预热、重复 burst、容量、可见性重启及池分离。物理重力单独记录：源 world 为 (0,-10,0)，局部转世界后的连续粒子速度显示加速度 (0,-9.8,0)。物理设置读取并哈希，但不覆盖固定粒子加速度；其他版本复查。

原生绝对 speed 曲线不能直接表达累计重力后乘源 lifetime speed modifier。仅此组合用小型位置适配器：逐 tick 累加重力、叠加 lifetime 模块速度、乘倍率、推进位置。原生节点速度/重力设零避免二次积分；其他粒子保持原生运动。两份不同随机出生源轨迹各通过 226 断言，含 59 次连续条件运动；最大位置误差 <1e-6、基础速度 <2.9e-6，容差 2e-5。重放从源首次观察位置/速度/lifetime 开始，不证明随机生成或任意帧率一致。

实际 OpenGL 捕获可见火焰、portal/背景及爆炸，stderr 为空。形状分布、拉伸尺寸、其他颜色/材质、帧动画及预热/角阶段仍需源比较。生命周期曲线 129 点、原生 bake 分辨率 1000；限制写入报告，可见不代表图像等价。

参考：[native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd)、[independent billboard shader](../../src/anything_to_godot/runtime/creator_particle.gdshader)、[Creator 原生粒子适配器](../../specs/0010-creator-native-particles.zh-CN.md)。

<a id="startrotation3d-and-renderer-mode"></a>

### startRotation3D 与渲染模式

规则 ID：`cocos-creator.v3.particle.start-rotation`。

模式 0/2 的 16 个受控初始渲染为 `verified-in-scope`，自动角阶段 `unverified`。

固定源朝向相机 billboard（0）应用 X/Y/Z 初旋转，水平 billboard（2）即使 startRotation3D 开启仍忽略 X/Y。模式 0 在相机空间使用每粒子 YZX 初始基，之后组合原生 Z 旋转。共享发射器材质不能保存每出生随机基，仅需要这些 uniform 的粒子复制材质。

孤立比较器保留非对称原火焰纹理，对两模式测零、单轴、混合、负及 >180°。16 例均通过，最小前景 IoU≈0.9884，最大 RGB MAE≈1.099/255，阈值 0.97、2/255。任一通道 >8 为前景。空白/错误分辨率失败，错误旋转、颜色和缺粒子负控拒绝。不能据此证明完整效果或游戏图像相同。

参考：[Basis.from_euler](https://docs.godotengine.org/en/4.6/classes/class_basis.html#class-basis-method-from-euler)、[isolated image comparator](../../scripts/compare_creator_particle_render.py)、[Creator 原生粒子适配器](../../specs/0010-creator-native-particles.zh-CN.md)。

<a id="particle-material-depth-testing"></a>

### 粒子材质深度测试

规则 ID：`cocos-creator.v3.particle.strict-depth`。

前/相等/后方不透明 quad 控制及固定教程共面 portal 诊断为 `verified-in-scope`，完整图 `partial`。

源粒子 pass 为严格 LESS，Godot 4.6.3 Compatibility 默认接受相等深度，背景和 portal 可共面。采用规范 0019 的限定不透明深度 shader 比较，保留坐标及普通原生测试。原生夹具含禁用比较的相等深度控制。其他渲染器、写深度透明、投影及亚像素精度另验。

参考：[Creator 粒子深度比较](../../specs/0019-creator-particle-depth.zh-CN.md)、[Creator pass parameters](https://docs.cocos.com/creator/3.3/manual/en/material-system/pass-parameter-list.html)、[Godot spatial shaders](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html)。

<a id="shader-billboard-bounds"></a>

### Shader billboard 边界

规则 ID：`cocos-creator.v3.particle.billboard-bounds`。

实现为粒子适配器 update_billboard_bounds。依据：official-definition、document-derived 保守半径、runtime-observed 孤立剔除控制。验证 `partial`：Godot 4.6.3 Compatibility 四个边缘控制和固定输入菜单/开场图通过；三张结算快照仍失败玩家区域，其他回归独立处理。

shader billboard 顶点可超出原生未旋转 QuadMesh AABB。模式 0/2 保留原边界，加 extra_cull_margin：半网格对角线 × 最大绝对 size 曲线范围 × 局部绘制/继承缩放补偿。出生初始化并随父缩放刷新。检查中心在相机外但几何相交，配零边距负控。拉伸 billboard、剪切及任意投影/缩放另验。

维护的边界检查及规范 0020 验证水平 billboard：相交/内部可见，零边距/完全外部为空，不代表完整粒子保真。

参考：[native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd)、[GeometryInstance3D.extra_cull_margin](https://docs.godotengine.org/en/4.6/classes/class_geometryinstance3d.html#class-geometryinstance3d-property-extra-cull-margin)、[bounds check](../../tests/engine/validate_creator_particle_bounds.gd)、[Creator 粒子 billboard 边界](../../specs/0020-creator-particle-bounds.zh-CN.md)。

<a id="lifetime-module-random-selectors"></a>

### 生命周期模块随机选择器

规则 ID：`cocos-creator.v3.particle.lifetime-selectors`。

另见下方 `cocos-creator.v3.particle.burst-boundaries`、`cocos-creator.v3.particle.activation-phase`、`cocos-creator.v3.particle.batch-sorting`：初始选择器匹配不验证事件时间或透明顺序。

原生粒子适配器实现。孤立 rotation-Z、统一 size、frame-over-time、velocity XYZ/speed 单位范围的全部 233280 个整数 seed 和 644 个原生参数绑定为 `verified-in-scope`，完整随机效果 `partial`。

使用独立粒子 seed，不用出生 ratio。各模块在源伪随机函数前采用不同加法/XOR 混合，精确表及命令见规范 0018。结果绑定原生 CPU 参数/曲线及组合运动适配，保留 uniform 抽样顺序。选择器域匹配不验证随机起始帧、任意模块组合、轨迹或像素。

参考：[native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd)、[Creator 粒子生命周期选择器](../../specs/0018-creator-particle-lifetime-selectors.zh-CN.md)。

<a id="textureanimationmodulecyclecount-and-lifetime-curves"></a>

### TextureAnimationModule.cycleCount 与生命周期曲线

规则 ID：`cocos-creator.v3.particle.lifetime-render`。

12 张指定年龄 alpha、sheet、size/角度快照为 `verified-in-scope`，自动时钟对齐 `unverified`。

cycleCount 直接映射原生 CPU 动画速度，表示归一化 lifetime 内循环数，不能当每秒速率再除 lifetime。当前支持教程线性 0→1 frame-over-time 和随机静态帧；非线性动画曲线未实现。图像 helper 的 --suite lifetime 对源显式推进 60 Hz，冻结原生粒子并预处理重启到相同观察年龄。必须重启前设 preprocessing，发射器推进后赋值不是 seek。

火焰 alpha、闪电 sheet、portal 尺寸/角度在 6/18/39/54 步通过，最小 IoU≈0.9935、最大 MAE≈0.831/255。Godot 4.6.3 Compatibility 原生 unshaded 近似 sRGB 往返，版本/渲染器门控逆 LUT 在默认 tonemapping 保留暗部。原生系数源为 MIT，声明复制到生成工程。其他管线、曝光、HDR、材质另验。指定年龄吻合不证明自动出生/预热/运行阶段或完整效果。

参考：[native coefficient reference](https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/shaders/tonemap_inc.glsl)、[their Godot MIT notice](../../src/anything_to_godot/runtime/GODOT_LICENSE.txt)。

<a id="particlesystembursts--event-boundary-and-birth-lifetime"></a>

### ParticleSystem.bursts — 事件边界与出生 lifetime

规则 ID：`cocos-creator.v3.particle.burst-boundaries`。

依据官方主模块定义和 runtime-observed 离散边界。Creator 3.3.2 七个全新单组用例与 Godot 4.6.3 Windows 的 1698 目标检查为 `verified-in-scope`；oracle 及精确输入传输见规范 0022。

事件时间判定 `[previous_time,current_time)`，初始 lifetime 扩展 event_time-previous_time，年龄/运动仍推进完整 delta。不能用完整出生 delta 作扩展、把末端事件移到前帧或补发大步长跳过的重复。直接 emit/连续发射各有合约。循环 burst 仍拒绝，其他组、延迟、count 曲线和容量另验。

参考：[Creator 粒子 burst 帧边界](../../specs/0022-creator-particle-bursts.zh-CN.md)。

<a id="particlesystemplay--hidden-activation-phase"></a>

### ParticleSystem.play — 隐藏后激活阶段

规则 ID：`cocos-creator.v3.particle.activation-phase`。

依据 runtime-observed。固定教程战斗激活和三张结算快照为 `partial`。观察到播放激活先于下次粒子更新：新可见激活时初始化自动播放、刷新绘制设置，下 process 帧推进；显式手动重启/推进仍显式。15 个爆炸发射器快照组的数量、经过时间、年龄和 lifetime 全匹配，其他启动/激活组合未检查。

参考：[粒子激活阶段](../../specs/0022-creator-particle-bursts.zh-CN.md#activation-phase)。

<a id="particlesystemrenderer--transparent-batch-sorting"></a>

### ParticleSystemRenderer — 透明批次排序

规则 ID：`cocos-creator.v3.particle.batch-sorting`。

依据官方定义、文档推导批次映射和运行控制；验证 `partial`。限定 Creator 3.3.2 alpha 技术禁用每个原生节点 AABB 中心排序，以免移动边界覆盖批次偏移；保留深度及几何。原生红蓝控制区分轴心顺序与包围中心深度顺序，孤立爆炸图通过。任意轴心深度、死亡后重排及跨批次排序不在范围。

Creator 3.4.2 的官方源码[裁剪定义](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/pipeline/scene-culling.ts)按 model 节点轴心确定批次深度，[透明队列](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/pipeline/render-queue.ts)还比较优先级和 shader 标识。目标关闭 AABB 排序后，仍会使用各原生节点移动后的轴心。spec 0023 的显式选项补偿此位移，并允许独立验证后的优先级策略。35 项原生控制覆盖正／反／斜向相机、平移原点、同／不同批次深度及错误强制优先级。这只验证限定的目标排序，不代表自动转换源 shader ID、同时多视图或完整粒子图像一致。

参考：[Creator 粒子批次排序](../../specs/0023-creator-particle-sorting.zh-CN.md)、[Godot sorting definition](https://docs.godotengine.org/en/4.6/classes/class_visualinstance3d.html)。

<a id="particlesystemrendererstretchedbillboard--geometry-and-world-velocity"></a>

### ParticleSystemRenderer.StretchedBillboard — 几何与世界速度

规则 ID：`cocos-creator.v3.particle.stretched-geometry`。

依据官方渲染定义和受控几何观察。Creator 3.3.2/Godot 4.6.3 Compatibility 八个静态、朝相机平面白 quad 为 `verified-in-scope`，真实纹理效果 `partial`。

手册区分 lengthScale/velocityScale。宽为 size X × drawing scale X；长为 size Y × drawing scale Y × lengthScale + world speed 模长 × velocityScale。U=1 前锚点在粒子位置，U=0 沿投影世界速度反向延伸。用含已测节点缩放的 emitter basis 转局部速度，不乘原生实例尺寸曲线。逐粒子绑定 lifetime 修饰后的速度，几何/运动证据分开。平行相机速度、剪切、负缩放、重力和更广组合另验。

参考：[renderer reference](https://docs.cocos.com/creator/3.3/manual/en/particle-system/renderer.html)、[Creator 拉伸粒子几何](../../specs/0024-creator-stretched-particles.zh-CN.md)。

<a id="particlesystemprewarm-duration-and-simulationspeed"></a>

### ParticleSystem.prewarm、duration 与 simulationSpeed

规则 ID：`cocos-creator.v3.particle.prewarm`。

静止恒定发射批次及 18 张受控 alpha/sheet/size/角度图为 `verified-in-scope`；移动/随机预热和恢复播放 `unverified`。

主模块手册定义完成一循环后开始的 prewarm，要求 looping。源观察额外确定：一秒更新，向上取整到 duration，与播放速度无关；不能替换 60 Hz。每出生 lifetime 含更新 delta，年龄已推进该 delta。累计发射余数严格 >1 才发整数部分，剩余 lifetime <0 才退场。短 lifetime/分数发射率控制用于识别边界。

原生 preprocessing 去掉既有出生相位偏移后映射视觉状态。Godot 4.6.3 原生预处理独立于速度，之后还普通更新，restart 可能立即执行；重启时冻结速度再恢复，避免额外角步骤。用 --suite prewarm 和规范 0010 批次检查，不证明移动预热或完整效果。

参考：[main-module documentation](https://docs.cocos.com/creator/3.3/manual/en/particle-system/main-module.html)、[Godot 4.6.3 native update path](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/3d/cpu_particles_3d.cpp)、[Creator 原生粒子适配器](../../specs/0010-creator-native-particles.zh-CN.md)。

<a id="particlesystemgravitymodifier--loop-prewarm"></a>

### ParticleSystem.gravityModifier — 循环预热

规则 ID：`cocos-creator.v3.particle.prewarm-gravity`。

36 张正面相机恒重力/起速图为 `verified-in-scope`，包含三种速度、恢复 0/18 帧。源一秒预热与原生 60 Hz 重放速度相同、位置不同。普通原生重放前加 `gravity * replay_age * (birth_delta - 1/60) / 2`；组合重力/速度位置适配已用源步长，不可重复。改相机使世界 Y 加速度可见，不改重力/材质。任意力、时变重力、随机出生、完整物理等价未验。

<a id="particlesystemplay--resumed-motion-and-draw-order"></a>

### ParticleSystem.play — 恢复运动与绘制顺序

比较器提供 prewarm-clock 和 prewarm-motion。固定 60 Hz 恒速控制中原生出生已计一步，仅加 `birth_velocity * (source_birth_delta - native_step)`，重放另修正自身单位速度步。直接偏移完整源 delta 会过度移动。alpha 粒子保留反向批次顺序；独立节点即使年龄/轮廓相同也可能重叠顺序不同。运行时 live-index 排序偏移保持有界。不证明任意力/随机运动或全场相同。

规则 ID：`cocos-creator.v3.particle.prewarm-motion`。时长 0.5/2.5、速度 0.5/1/2、即时/18 帧共 36 张恒速图为 `verified-in-scope`。独立静止恢复时钟矩阵为 `partial`：保留 PNG 像素后 53/54 张以原阈值通过；火焰 duration=2.5、speed=2、step=18 的 IoU≈0.962107（要求 0.97），MAE≈0.342815/255（上限 2/255）。数量/年龄/lifetime/像素断言通过。保留此暗边失败，不宣称矩阵或全部粒子验证通过。

<a id="colorovertimemodulecolor--byte-operations"></a>

### ColorOvertimeModule.color — 字节操作

Creator 3.3.2 实例乘法是字节操作（255*255→254），不同于归一化浮点乘法和静态 Color。源渐变用 HDR GradientTexture1D，按原生 lifetime 阶段采样，通道先按源量化/插值再与逐出生起色相乘。从组合原生颜色反推渐变不能显式保留独立操作；仅输出像素不能定位量化阶段。4096 点仍是已检查近似，不是所有渐变精确表示。

参考：[GradientTexture1D](https://docs.godotengine.org/en/4.6/classes/class_gradienttexture1d.html#class-gradienttexture1d-property-use-hdr)。

<a id="birth-tick-and-native-particle-age"></a>

### 出生 tick 与原生粒子年龄

规则 ID：`cocos-creator.v3.particle.birth-clock`。

两张即时出生图及十二张固定 60 Hz 原生时钟图为 `verified-in-scope`；预热/变帧率时钟 `unverified`。

源在出生 tick 推进新粒子，原生 CPU 曲线起始 age=0。曲线/渐变、初角和动画帧加 birth_delta/lifetime，调度状态/过期保留出生年龄。普通运动初速度含该 tick 重力/速度倍率；组合适配已积分出生 tick。激活可能立刻推进，因此不要激活后再加 preprocessing。

birth 套件发射后立即冻结；clock 通过真实固定 60 Hz 引擎帧推进且不 seek 重启，两者均以既有图像阈值通过。lifetime 是独立指定年龄检查，seek 前减出生偏移。不验证随机出生流、变帧率或预热。

选定渲染器/行为匹配时使用 CPUParticles3D/GPUParticles3D，分别保留发射率、lifetime、burst、空间和绘制缩放。源 local scale 不能未经检查换成继承 world scale：受控源探针中缩放父节点下 emitter 绘制缩放 (1,1,1)，tail 自身为 (6,6,6)。这些观察限定版本/示例，不建立目标粒子整体等价。源 oracle 在禁预热、未控制随机下显式步进，轨迹仅作诊断，不是确定性跨引擎比较。

参考：[CPUParticles3D](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles3d.html)、[GPUParticles3D](https://docs.godotengine.org/en/4.6/classes/class_gpuparticles3d.html)。

<a id="runtime--director-and-frame-scheduling"></a>

## 运行时 — Director 与帧调度

<a id="directortick-and-cached-game-delta"></a>

### Director.tick 与缓存游戏 delta

规则 ID：`cocos-creator.v3.director.initial-frames`。

随机敌人遭遇前的 48 个原 Director tick 和自动 Godot process 帧为 `verified-in-scope`；后续另有战斗/推进证据，设备输入及图像等价未验证。

帧循环比较器/规范 0011 独立于单方法 oracle。源在全新浏览器页重复运行，比较有序快照并核对真实更新次数。固定运行时中，显式 director.tick(1/60) 推组件计时器 1/60，但 director.getDeltaTime() 保持缓存游戏时间。保留该诊断值，不把它当手动模拟步长比较，也不静默替换实际组件轨迹。目标用普通自动 _process，不直接逐个调用 update。限定开场 2197 个字段/结构检查（含 HUD）通过；损坏位置、布尔类型、子弹数量参考均失败。

参考：[frame-loop comparator](../../scripts/compare_creator_frame_loop.py)、[Creator 帧循环对照](../../specs/0011-creator-frame-loop.zh-CN.md)。

<a id="gamemanager-random-decisions--controlled-verification"></a>

### GameManager 随机决策 — 受控验证

规则 ID：`cocos-creator.v3.gameplay.random-replay`。

480 帧中路战斗及 1500 帧编队/道具场景为 `verified-in-scope`，任意玩法 seed 未覆盖。

--scenario combat 在新页重复源轨迹，向目标喂 14 个 uniform ratio，并要求恰好消费完整 tape。此构建 math 命名空间只读；引擎加载前包装器只控制 GameManager.createEnemyPlane 内直接 randomRangeInt，粒子/其他随机不变。观察到的调用栈及每 spawn 恰好两次调用是固定构建保护，不是通用 API；意外模式必须失败，不能静默转为未控制玩法。480 帧覆盖真实接触得分、五次命中、结算、重启、HUD、血量/爆炸状态；25747 字段/结构检查以 2e-5 数值容差通过。

<a id="componentscheduleonce--pooled-owner-lifecycle"></a>

### Component.scheduleOnce — 池化所有者生命周期

规则 ID：`cocos-creator.v3.schedule.pool-delay`。

受控战斗轨迹中教程一秒爆炸清理为 `verified-in-scope`。

新回调在首次 scheduler tick 初始化，所有者离树时未完成计时器暂停。源重启用时调度相同回调，中断延迟可能接着旧 elapsed。初始化/待处理状态与 elapsed 分开，自然完成的一次性任务入池前标为完成，下次激活重新开始。每次复用都重置一秒或把首初始化 tick 记为 elapsed，会改变清理帧。这是版本/配置限定适配，不是通用 scheduler。

<a id="componentschedule--recurring-callback-phase"></a>

### Component.schedule — 重复回调阶段

规则 ID：`cocos-creator.v3.schedule.recurring-phase`。

1500 帧固定 60 Hz 推进中两个十秒模式回调为 `verified-in-scope`。

源首 tick 初始化计时器，组件更新后执行模式回调。初始化与 elapsed 分离，每次回调减间隔，新一轮重置初始化。已测回调在零基帧 600、1200，生成的道具下一帧才首次移动。初始化 tick 提前累加会改变敌人模式，在预期 spawn 前消耗错误随机决策。官方 scheduler 指南定义调度，精确阶段/边界来自固定运行轨迹；任意间隔、时间倍率及变帧率另需证据。

参考：[Creator scheduler guide](https://docs.cocos.com/creator/3.3/manual/en/scripting/scheduler.html)。

<a id="input--touch-and-viewport-events"></a>

## 输入 — Touch 与视口事件

<a id="getdelta--touch-start-and-end"></a>

### getDelta / 触摸开始与结束

规则 ID：`cocos-creator.v3.input.touch`。

验证 `partial`。保留源增益：已测视口中 0.01*5 将设计空间 100 水平 delta 转为 5 世界单位。应用设计分辨率换算前区分 getDelta/getUIDelta。此三维俯视相机屏幕向下增加世界 Z，而源触摸 Y 向上。首次按下启动与后续射击分开。Godot 同时处理鼠标/触摸时排除 InputEvent.DEVICE_ID_EMULATION，避免手势重复；原生 GUI 仍接收模拟鼠标。固定 Touch 源码作为事件指南不可获取时的官方后备。合成视口输入和方法级源输出已检查，其他视口缩放及真机触摸未验。

参考：[InputEvent.DEVICE_ID_EMULATION](https://docs.godotengine.org/en/4.6/classes/class_inputevent.html#class-inputevent-constant-device-id-emulation)、[Creator 3.3.2 Touch source](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/platform/event-manager/touch.ts)。

<a id="physics--collider-and-trigger-events"></a>

## 物理 — Collider 与触发事件

### BoxCollider / onTriggerEnter

规则 ID：`cocos-creator.v3.physics.trigger`。

验证 `partial`。只需重叠通知的源运动学角色使用原生 Area3D 和基本形状，优先于翻译 PhysX。保留尺寸、局部偏移、缩放和组/掩码。两边三维世界 Y 均向上，不能因 UI 换算而反转物理坐标。

逐字复制碰撞体前先读源后端规避方案：教程注释用重复 trigger/non-trigger 和摩擦 100 规避 PhysX 重复回调，实际验证 Web 构建报告 BuiltInWorld，不能据此证明 PhysX 等价。目标每角色一个 Area3D 表示意图逻辑接触，各角色结果只处理一次。不能把 100 当 Godot 摩擦映射或推广任意多碰撞体。一般刚体及高速碰撞未验。

参考：[Godot Area3D](https://docs.godotengine.org/en/4.6/classes/class_area3d.html)、[Creator collider guide](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-collider.html)、[Creator 3.3 physics choices](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-item.html)。

<a id="trigger-phase--native-shape-queries-after-movement"></a>

### 触发阶段 — 移动后的原生形状查询

规则 ID：`cocos-creator.v3.physics.contact-phase`。

固定 60 Hz 的 480 帧 BuiltInWorld 战斗轨迹为 `verified-in-scope`。

延迟处理 Area3D 接触会在伤害/移除前多更新角色，改变得分、死亡及爆炸位置。移动后强制更新原生 area 变换，使用既有原生形状、全局变换、掩码及自身排除调用 intersect_shape。保留 active/代次保护，拒绝重复/过期通知。重叠由原生物理判断，不注入碰撞结果，也不为阶段差翻译求解器。配置要求主线程 3D 物理和 60 Hz，启动时强制校验；独立线程物理限制直接 API 只能在 physics process 访问。报告保留源后端/目标后端设置，DEFAULT 只表示配置选择，不是解析后的求解器名。

参考：[PhysicsDirectSpaceState3D.intersect_shape](https://docs.godotengine.org/en/4.6/classes/class_physicsdirectspacestate3d.html#class-physicsdirectspacestate3d-method-intersect-shape)、[separate-thread physics](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-physics-3d-run-on-separate-thread)。

<a id="boxcollider--coordinate-rounding-at-a-touching-boundary"></a>

### BoxCollider — 接触边界坐标舍入

规则 ID：`cocos-creator.v3.physics.box-candidate-precision`。

受控推进轨迹中单位基、单位父级盒体及八个原生边界检查为 `verified-in-scope`。

源道具 Z=8.49999999999988，玩家 Z=15、半长 1.5/5 时仍分离，原生 Vector3 舍入为 8.5，提前一帧产生接触候选。保留原生枚举/过滤，仅当原标量及序列化盒中心/尺寸仍轴向分离时拒绝候选。检查作用于原生 query/signal 候选，不用于合成单回调比较。精确接触/真正重叠保留。适配拒绝有变换盒体；不证明原生漏检、旋转/缩放、任意精度或其他后端。不能缩小全部形状、放宽容差或翻译求解器掩盖精度差。

推进比较 1500 源/目标帧、五/七敌编队、796 帧 H 拾取和 1396 帧 M 拾取，保留源重复 H 分支，不宣称随机 S 掉落。源输入及 27 个玩法决策在新页重复，粒子随机未控制。仅限定玩法证据，不证明完整视觉或任意随机等价。

参考：[Vector3](https://docs.godotengine.org/en/4.6/classes/class_vector3.html)。

## UI — Label

<a id="system-font-line-box-and-glyph-rasterization"></a>

### 系统字体、行框与字形栅格化

规则 ID：`cocos-creator.v3.label.system-linebox`。

验证 `partial`；已测 Windows 字体环境的菜单文字未通过受控图门槛。

保留 FontFamily、FontSize、对齐、UITransform 尺寸和锚点。同名 SystemFont 不证明布局相同，浏览器/原生 fallback 度量可能不同。源 40px Arial 中文使用 240×50 raster canvas、240×50.4 内容框、alphabetic baseline=40；原生 Label 最小行高 54，亮字形约低三像素。只改行框后仍有栅格差，不加无解释逐文字偏移，也不因同字体族就标为通过。

优先原工程许可允许的字体资产，否则明确系统字体并验证平台实际回退、基线、行框和换行。仅改原生度量/variation 尚未解决默认路径。下方可选捕获字形/静态 raster 有独立证据；静态文字资产需说明来源/权利和动态文本方案。多行、溢出、样式、其他平台及精确像素未验。

参考：[Creator Label reference](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/label.html)、[Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html)、[FontFile metrics](https://docs.godotengine.org/en/4.6/classes/class_fontfile.html)。

<a id="browser-host-and-controlled-scene-images"></a>

### 浏览器宿主与受控场景图像

规则 ID：`cocos-creator.v3.render.host-baseline`。

固定桌面 HTML 归一化为 `verified-in-scope`，场景视觉验收 `partial`。

源宿主在引擎初始化前归一到 720×1280，保留输入文件并记录实际 HTML。暂停后才 resize 曾造成 UI 缺失/错位。先比较状态再比像素，禁粒子及动画 time=0 仅作为声明的隔离控制。规范 0012 开场帧 47 四区均通过（MAE <=2/255、任一通道差 >16 像素比例 <=1%），默认系统字体菜单区域失败。捕获 label 加匹配 MSAA/颜色后四张受控图通过。独立浏览器重复源 PNG 字节相同。不证明自然粒子/动画时钟、后续玩法图或完整视觉等价。

参考：[Creator 场景图像对照](../../specs/0012-creator-scene-images.zh-CN.md)。

<a id="optional-captured-glyphs-and-static-label-rasters"></a>

### 可选捕获字形与静态 label 栅格

规则 ID：`cocos-creator.v3.label.captured-glyphs`。

验证 `partial`：可选 bundle 配合渲染基线四张受控图均通过，任意排版未验。

capture_creator_label_fonts.py 通过原运行时及标准 Canvas2D 记录六个固定 label；哈希校验 bundle 传给 prepare_creator_airplane.py --label-fonts BUNDLE，不传则保留 SystemFont。保留原字符和十进制数字、分数 advance、baseline、raster/content 高比。四个常量字符串用整段 raster TextureRect，编辑后回到原生捕获字形，恢复文本则恢复 raster。这是限定源保真选项，不是通用迁移模式。不复制字体二进制或 SDK；字形/字体再分发权仍须审查。

原生位图舍入需固定点：1024 单位度量配 TextServer fractional fixed-size scaling，字体缓存缩放前保留纹理矩形。归一化 FontFile 独立保存，避免运行重载未归一 .fnt；区分源行高与 raster canvas 高，此选项禁控件顶点像素吸附。检查运行缓存度量/字形 atlas 矩形，并要求可见白字墨迹，防止字符串/度量正确而字形空白。

CLAMP+换行用子 Label 先居中完整文本块，再由父级裁剪源边界；只居中完整可见行会改变部分行。匹配 MSAA/不透明颜色后十位数字夹具及结算区域通过，见规范 0014、0013。未捕获字符、通用 shaping/kerning、样式、任意比例/平台不支持或未验；需另捕获或选择系统字体，不能宣称排版等价。

参考：[capture helper](../../scripts/capture_creator_label_fonts.py)、[FontFile metrics](https://docs.godotengine.org/en/4.6/classes/class_fontfile.html)、[control vertex snapping](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-gui-common-snap-controls-to-pixels)、[可选文本字形与静态文字采集](../../specs/0013-creator-label-fonts.zh-CN.md)。

<a id="utilities--nodepool"></a>

## 工具 — NodePool

<a id="put--get-and-lifecycle"></a>

### put / get 与生命周期

规则 ID：`cocos-creator.v3.pool.lifecycle`。

验证 `partial`。源池化指南描述分离节点存储，迁移前核对实际版本/自定义回调。remove_child 离树，按预制体池持有，复用 add_child；场景退出显式释放离树节点。Godot 可能重命名保证同级唯一，另存源身份。

保留源未重置字段，已测敌人 firing timer 跨 show/复用持续。延迟接触检查激活代次和 active。已测 Godot 中分离时切换 monitoring/layer 曾使复用缺通知，分离/插入时保留原生 area 配置通过重复接触；这是限定配方，不代表所有 monitoring 修改都错。待处理/重复事件留在回归范围。

参考：[pooling guide](https://docs.cocos.com/creator/3.3/manual/en/scripting/pooling.html)。

<a id="validation-evidence"></a>

## 验证证据

[官方教程记录](../validation-inputs.zh-CN.md#creator-airplane)提供固定源、命令、原生场景/玩法检查和剩余验收。准备、生成、渲染及完整行为比较是不同里程碑。[规范 0008](../../specs/0008-creator-scene-draft.zh-CN.md)定义确定性子集，[规范 0009](../../specs/0009-creator-tutorial-gameplay.zh-CN.md)定义 agent 编写的可玩配置。
