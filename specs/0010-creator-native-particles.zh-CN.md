<a id="creator-native-particle-adapter"></a>

# Creator 原生粒子适配器

[English](0010-creator-native-particles.md) | 简体中文

状态：已实现 Creator 3.3.2 → Godot 4.6.3 Compatibility 的有界适配；完整效果保真仍需源/目标比较。

运行时另有限定范围的 Creator 3.4.2 CPU 出生适配，覆盖圆锥基部／球体内部配置及形状自身的局部旋转、平移。独立夹具检查局部重力／速度组合运动及隔离材质 RGB 合成。这不扩展 3.3 场景准备命令的版本门控。见 [3.4 适配边界](../docs/migration/cocos-creator-34.zh-CN.md)；出生、受控运动和材质检查各自保留验收范围。

<a id="inputs-and-output"></a>

## 输入与输出

Creator 3.3 场景准备器在源发射器下安装运行脚本/shader、源配置及粒子材质/纹理依赖。源只读，目标必须新建。

分别读取并哈希项目物理重力与粒子加速度。固定源默认值分别为 `(0,-10,0)` 和 `(0,-9.8,0)`，二者不是同一合约。

<a id="supported-runtime-behavior"></a>

## 支持的运行行为

发射器级别的可选批次轴心排序和显式渲染优先级覆盖见 [spec 0023](0023-creator-particle-sorting.zh-CN.md#explicit-batch-pivot-and-priority)。它们需要已验证的源排序策略，适配器不会从场景同级节点顺序推断。

适配器调度恒定发射率、重复 burst、容量、非循环时长、可见性重启及循环预热。每次出生创建一个单次原生 CPUParticles3D。

普通运动和渲染由 Godot 负责。开启速度模块时，非零重力或随寿命变化的速度轴曲线使用有界位置适配器累计基础速度、叠加模块速度并应用速度倍率；零重力时也须逐帧求这些轴曲线。零重力且各轴恒定时，保留原生运动及其速度倍率曲线。位置适配路径禁用原生速度／重力，避免重复积分。

配置支持常量/最小最大/无权重标量曲线、常量/最小最大起始颜色、线性生命周期渐变、局部模拟/缩放、盒体积/圆/圆锥底面/半球体积形状及配置中的材质技术。交给原生尺寸／速度参数的曲线采样 129 点，烘焙分辨率 1000；位置适配器直接求标量曲线值。图像验收须考虑原生曲线近似。

启用力、速度限制、拖尾、独立生命周期尺寸/旋转轴、非零发射延迟/距离，以及不支持的材质/插值，均显式失败。

球体内部发射保留固定源带正负方向的完整球面方向和线性半径厚度采样，方向、半径、种子的随机取值独立且顺序保留；半球单独处理。形状局部旋转使用角度制 YZX 基，然后只对位置叠加局部平移；方向只旋转。此变换与发射器继承变换及绘制缩放分别处理。

内置粒子 technique 4 已有采用 alpha 混合的预乘颜色分支。在既有颜色输出转换前，将采样的粒子／纹理颜色乘以粒子 alpha；此技术忽略 tint 属性。技术 0、1 的路径不变。技术 4 已有下述受控材质夹具的限定 RGB 合成检查；完整效果渲染仍未验证。

相关合约：

- [出生采样](0017-creator-particle-births.zh-CN.md)与[生命周期选择器](0018-creator-particle-lifetime-selectors.zh-CN.md)
- [Burst 边界](0022-creator-particle-bursts.zh-CN.md)
- [排序](0023-creator-particle-sorting.zh-CN.md)与[拉伸几何](0024-creator-stretched-particles.zh-CN.md)

<a id="rendering-and-birth-age"></a>

## 渲染与出生年龄

绘制缩放使用发射器自身缩放，与继承的位置变换分开。朝向相机的 billboard 在相机空间使用每次出生的 YZX 基，再叠加原生 Z 角变化；水平 billboard 只保留 Z。

源在出生 tick 内推进粒子。原生曲线、渐变、角度和纹理帧加入出生年龄偏移；用原生 preprocessing 重放观察年龄时减去该偏移。preprocessing 必须在 restart 前设置。

原生 `anim_speed` 表示每生命周期循环次数，直接映射支持的源 cycleCount。支持线性 0→1 动画帧路径；非线性 frame-over-time 另需适配。

<a id="color-and-texture"></a>

## 颜色与纹理

分别保留源字节通道生命周期插值及实例颜色乘法。实例操作包括 `255*255 -> 254`、`1*255 -> 0`、`60*120 -> 28`；静态 Color.multiply 是不同操作。

用 4096 点 HDR GradientTexture1D 表示生命周期渐变，再应用字节操作。采样及渲染量化仍需图像检查。

Godot 4.6.3 Compatibility 颜色修正受版本/渲染器门控，并保留 [Godot MIT 声明](../src/anything_to_godot/runtime/GODOT_LICENSE.txt)。其他渲染器、曝光和 HDR 颜色须独立验证。

<a id="prewarm-and-activation"></a>

## 预热与激活

固定源循环预热使用 `ceil(duration)` 次一秒更新，与 simulationSpeed 无关。出生 lifetime 加入更新 delta，年龄已包含该更新。发射余数恰好等于一时继续保留，直到后续更新严格超过一才发射；仅剩余 lifetime 为负才过期。

普通恒重力运动在原生重放前补偿一次 `gravity * replay_age * (birth_delta - 1/60) / 2`。组合运动路径已按源步长推进，不可重复修正。

预热重启时冻结原生播放，避免额外自动角度更新，再恢复速度。重放出生位移须计入原生启动运动。保留透明重叠粒子的有界活跃批次顺序。

<a id="verification-contract"></a>

## 验证合约

`scripts/compare_creator_particle_render.py` 要求源 Web/源码、调用方浏览器、目标/Godot 路径及新输出；校验源身份并保留状态、图像、哈希及指标。Playwright、Pillow 为可选验证依赖。

| 套件 | 检查 |
|---|---|
| `rotations` | 禁用生命周期模块的朝向相机/水平初始姿态 |
| `birth`、`clock` | 实际出生及自动固定步长曲线/纹理推进 |
| `lifetime` | 通过原生预处理取得指定年龄快照 |
| `prewarm`、`prewarm-clock` | 初始及恢复后的静止批次 |
| `prewarm-motion`、`prewarm-gravity` | 恒速与重力重放 |

要求前景 IoU >=0.97、并集前景 RGB MAE <=2/255。任意 RGB 通道 >8 为前景。空捕获、分辨率不符、错误旋转和颜色必须失败。内部渲染为 720×1280，与小型不可抢焦测试窗口独立。

调度/批次检查与图像测试分开。条件运动只对比相同观察初始状态；未控制随机轨迹不能证明出生一致。验证激活、容量、复用和过期。

可变帧率、更广模块组合、死亡后重排批次、其他纹理/材质及完整游戏图像另需验收。失败项保留在迁移报告。

### Creator 3.4.2 technique 4 材质夹具

[源探针](../tests/engine/creator_particle_blend_probe.js)、[目标夹具](../tests/engine/creator_particle_blend_fixture.gd)及[用例](../tests/fixtures/creator-particle-blend/cases.json)在 400 × 400、不透明黑底下隔离一个朝向相机的粒子。源调用方提供已初始化的 `window.portCC` 和 `window.portBlendSystem`；探针安装异步 `portParticleBlendCase(test)`。合成纹理通过 `test.url` 传入 data URL。目标根节点通过 metadata 的 `particle_scene`、`emitter_path` 选择另行提供的转换后预设；设置 `case_json`，并检查 `case_state` 报告一个粒子和 technique 4。截图前推进两帧。Agent 会话或普通导出夹具都可以驱动这些属性，夹具本身不依赖 Agent。

中心 `(140,140)–(260,260)` RGB 区域使用固定 MAE 阈值 2/255，必须先通过非空的不透明正控。六例改变合成纹理／粒子 RGBA，两例保留预设的真实纹理。仅目标测试使用的 `negative_skip_premultiply` 变异，在粒子半透明时必须超过同一阈值。外部测试保留源／目标图像、纹理／设置身份、运行时版本、错误和负控结果；脚本退出成功本身不是验收依据。

这里只检查采样 RGB 合成，包括混合前着色器 RGB 与 alpha 的粒子 alpha 因子。不验证帧缓冲 alpha、非黑背景、HDR、其他技术、绘制顺序、发射时序、生命周期运动、边缘覆盖或整效果／整游戏保真。源游戏、预备目标、浏览器测试脚本和截图留在外部。

<a id="controlled-motion-and-scalar-curves"></a>

### 受控运动与标量曲线

不依赖源游戏的运动回归使用[合成参考](../tests/fixtures/creator-particle-motion/reference.json)：三组零重力速度轴曲线配置、136 个出生至销毁观测。将发射夹具的 `preset.tscn`、`white.svg`、当前运行时／shader 及声明复制到外部 Compatibility 工程并导入。运动检查器使用 `--particle-scene res://preset.tscn --emitter-path Particles`、此参考及新输出路径。将零重力轴曲线冻结在相位零必须失败。空用例数组属于无效输入。

[运动源探针](../tests/engine/creator_particle_motion_probe.js)需要 `window.portCC` 中已初始化的 Creator 3.4.2、`window.portMotionSystem` 中的发射器及已有出生随机包装器。它记录受控出生至销毁的原始更新，包括随机消费和显式 delta 序列。[原生检查器](../tests/engine/compare_creator_particle_motion.gd)接受 `--reference`、新的 `--output`、`--particle-scene`、`--emitter-path`。它在独立容器中实例化发射器，配置声明的条件，严格比较数量，按 `2e-5` 比较状态分量，不向目标赋源位置／速度快照。组合运动路径禁用原生重力／速度；倍率顺序错误或剩余寿命为零就销毁必须失败。

[标量源探针](../tests/engine/creator_particle_curve_probe.js)接受 Creator 3.3.2／3.4.2 和调用方提供的 `window.portCurveRange`。[标量检查器](../tests/engine/compare_creator_particle_curves.gd)接受 `--reference` 和新的 `--output`，从 `res://creator_particles.gd` 加载运行时。维护中的[合成参考](../tests/fixtures/creator-particle-curves/reference.json)不含游戏资产，两个源版本的观测相同，可在不下载源游戏时做目标回归；修改规则时仍需重新运行源探针。夹取标量曲线先保留原版二分查找匹配范围，再做区间插值，包含常量段切换和密集关键帧。这不是原生烘焙曲线或动画图像验收。

两种检查器均在普通 Godot 的临时工程中以 `--headless` 运行；Agent Engine 为可选项。预备发射器、原始构建、参考轨迹、负控变体及浏览器包装脚本均留在外部。这些检查不证明自动发射、预热、对象池、任意祖先变换、其他生命周期模块或完整效果图像。

### 发射与帧夹具

[源探针](../tests/engine/creator_particle_emission_probe.js)需要 `window.portCC` 中已初始化的 Creator 3.4.2、`window.portEmissionSystem` 中的发射器、出生随机包装器及 `window.portEmissionCases` 中的[用例](../tests/fixtures/creator-particle-emission/cases.json)数组。它记录实际接受的出生数和批次参数。`drive=director` 用例使用真实 Director tick，其他用例调用原始组件 update。固定随机值、显式播放及关闭预热是声明的控制条件。参考结果将每个 delta 保存为小端 float64 字节，原生检查器解码字节，不重新解析十进制时间。

[直接检查器](../tests/engine/compare_creator_particle_emission.gd)接受 `--reference`、新的 `--output`、`--particle-scene` 和 `--emitter-path`，严格比较数量／实际出生数，按 `1e-6` 比较批次多重集合。[帧夹具](../tests/engine/creator_particle_emission_fixture.gd)通过根 metadata 的 `particle_scene`、`emitter_path` 选择预设；设置 `case_json` 显式播放后读取 `case_state`。[帧检查器](../tests/engine/compare_creator_particle_emission_frames.gd)在普通 Godot 的 `--headless --fixed-fps 60` 下加载 `res://emission-fixture.tscn`，通过实际 `_process` 回调比较 Director 用例，拒绝不含帧用例的参考。错误帧率必须失败。两种检查器均不证明像素输出或自动激活／暂停／停止标志。

不下载源游戏也可回归：将维护中的[预设](../tests/fixtures/creator-particle-emission/preset.tscn)、[白色纹理](../tests/fixtures/creator-particle-emission/white.svg)、当前运行时／shader 及其许可复制到外部 Compatibility 工程。该预设是单发射器合成夹具，不是转换后的游戏。导入资产后，直接检查器可使用[数值参考](../tests/fixtures/creator-particle-emission/reference.json)和 `--particle-scene res://preset.tscn --emitter-path Particles` 运行。参考包含十四组合成条件、168 个观测，其中三组短 Director 用例可做帧检查。完整原版构建和 42 条件采集留在外部。修改规则时重新获取独立原版观测，不通过修改预期值迎合目标变化。
