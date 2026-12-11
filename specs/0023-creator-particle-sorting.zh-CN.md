<a id="creator-particle-batch-sorting"></a>

# Creator 粒子批次排序

[English](0023-creator-particle-sorting.md) | 简体中文

状态：透明粒子有界排序适配器和原生正/负控制已实现；完整渲染另行验收。

<a id="definition-and-scope"></a>

## 定义与范围

Godot [VisualInstance3D](https://docs.godotengine.org/en/4.6/classes/class_visualinstance3d.html)区分 AABB 中心与节点位置排序。共位对象中排序偏移更高者在上。一源粒子批次拆成多个 CPUParticles3D 后，各系统移动边界可能引起深度重排。仅 `1e-5` 的递增偏移无法覆盖更大中心深度差。

Creator 3.3.2 适配器的 alpha 技术 1 设置 `sorting_use_aabb_center=false`，保留有界逐批次偏移；其他版本维持原路径。已测爆炸顺序恢复，几何、颜色、帧推进和深度测试不变。不同深度轴心、任意源排序、交互透明批次、死亡后重排需独立证据，不推广为全引擎排序等价。

<a id="explicit-batch-pivot-and-priority"></a>

## 显式批次轴心与优先级

对于支持的 Creator 3.3.2／3.4.2 alpha 技术 1／4，发射器元数据 `creator_particle_batch_pivot=true` 显式启用按发射器全局轴心排序。通过 `sorting_offset` 补偿每个原生节点相对轴心的相机深度位移，并保留已有的粒子组偏移。只改变排序，不改变几何、深度测试、颜色或模拟。没有此标志时，保留原有行为。

视图轴须来自 [Camera3D.get_camera_transform](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html#class-camera3d-method-get-camera-transform)，不能直接使用未经调整、带缩放的节点基。[固定版本实现](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/3d/camera_3d.cpp)会正交归一化相机变换。夹具显式调用 `set_disable_scale(false)`，允许节点基保留缩放；默认 Camera3D 会忽略节点缩放。直接按节点缩放补偿深度必须在此控制中失败。

元数据 `creator_particle_render_priority` 为 Godot 范围 `[-128,127]` 内的可选整数，在材质复制前覆盖映射后的优先级。只能按已验证的源排序策略设置，场景同级节点序号不是通用的优先级转换。原生优先级先于深度，因此给不同深度的批次分配不同优先级可能产生错误结果。

将源 shader 的同深度排序编码成目标优先级，只适用于始终同深度的隔离批次组。池化或重叠效果实例处于不同深度时，须跨实例保留源优先级／深度／同深度比较顺序，不能按一次隔离截图给预设设置全局排序级别。

轴心选项要求每个 viewport 只有一个活动相机，且源批次深度由发射器轴心定义。`refresh_particle_sorting()` 在正常处理时更新偏移；直接手动发射，或在暂停／手动播放中移动相机后，须在渲染前显式调用。相机处理顺序、同时多视图、源 shader 的同深度排序、任意批次间透明物和销毁后重排需独立验证。不能因为材质夹具通过就启用此选项。

<a id="checks"></a>

## 检查

[批次夹具](../tests/engine/creator_particle_batch_fixture.gd)使用原生半透明红／蓝网格，调用运行时的 `refresh_particle_sorting()`。将夹具和当前运行时复制到外部 Compatibility 工程，把脚本挂到 Node3D 根节点。`case_json` 设置 `origin`、非零 `direction`、`separate_batches`、`compensated` 及可选的 `force_priority`／`camera_scale`，读取 `case_state` 并截取 128×128 viewport，比较中心 32×32 区域的 RGB。这是原生排序控制，不是粒子运动或原引擎一致性验证。

单批次补偿后，即使节点轴心移动，后绘制的蓝色仍须盖在红色上；不补偿时近处红色在上。双批次优先级相同、粒子深度与批次深度相反时，补偿后近处红色批次须盖在蓝色上。强制提高蓝色优先级则刻意反转此正确深度结果。在正面／背面／斜向相机、零／平移原点及额外的相机非均匀缩放控制下，Godot 4.6.3 原生离屏和标准 Godot 4.6.3 Web Release 均通过 35 项控制，主通道比另一个高出超过 20/255。排序不改变几何和观测状态，无需源游戏资产，Agent Engine 是可选项。

`tests/engine/validate_creator_particle_sorting.gd` 使用相同节点轴心的两个原生单粒子系统，Z 速度相反、红/蓝半透明 quad，蓝有稍高偏移。Godot 4.6.3 Compatibility 的轴心排序须蓝在上；启用 AABB 中心排序的对照须近处红在上。中心像素第一例蓝比红高 0.08，对照红比蓝高 0.08。stderr 须为空。参数 `--resolution 180x180 --fixed-fps 60 --path TARGET --script ABSOLUTE_TEST_PATH -- --output NEW_JSON`；不可抢焦/非置顶窗口内部渲染 128×128。

稀疏透明效果同时采用前景归一化检查和场景区域指标。原生排序控制不证明纹理、时间、预热或完整场景等价。规范规则：`cocos-creator.v3.particle.batch-sorting`。
