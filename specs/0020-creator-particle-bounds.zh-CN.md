<a id="creator-particle-billboard-bounds"></a>

# Creator 粒子 billboard 边界

[English](0020-creator-particle-bounds.md) | 简体中文

状态：有界实现；完整场景验收仍为部分通过。

<a id="definition-and-conversion"></a>

## 定义与转换

Godot [GeometryInstance3D](https://docs.godotengine.org/en/4.6/classes/class_geometryinstance3d.html#class-geometryinstance3d-property-extra-cull-margin)支持额外剔除边距，[CPUParticles3D 可见性边界](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles3d.html#class-cpuparticles3d-property-visibility-aabb)描述可见区域。shader 变换后的 billboard 顶点可能超出未旋转原生网格边界；改变顶点方向不会自动改变 CPU 边界。

适配器保留原生边界，为模式 0、2 增加保守边距。文档推导半径为 QuadMesh 对角线的一半，乘最大绝对统一尺寸曲线范围和绘制缩放补偿。出生及发射器继承缩放更新时刷新。拉伸模式 1、剪切、任意投影/缩放组合不在结论内。只改变剔除，不改变生命周期、位置、纹理或深度策略。

<a id="regression-contract"></a>

## 回归合约

图形 Godot 4.6.3 Compatibility 参数：`--resolution 180x180 --path TARGET --script ABSOLUTE_PATH_TO/tests/engine/validate_creator_particle_bounds.gd -- --output NEW_JSON`。TARGET 为外部固定 Creator 教程配置并含当前适配器。隔离 cloud 发射器，采用白色 2×2 合成粒子，禁用运动/模块，内部渲染 128×128。窗口小型、不可抢焦且非置顶。

正交相机 size=4。四例：中心在边缘外但几何相交（白像素 >100）、同例零边距（0）、完全在外（0）、中心在内（>100）。零边距是回归敏感性负控。缺输入、超时、输出已存在或用例失败均失败。报告记录实际引擎/渲染器、窗口策略、边距、亮像素数及逐例结果；单独保留 stderr 且要求为空。

这些检查仅验证孤立水平 billboard 配置。受控、自动动画、固定输入实时场景检查仍分开；裁剪控制不证明整个效果或场景验收通过。
