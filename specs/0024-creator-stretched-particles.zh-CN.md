<a id="creator-stretched-particle-geometry"></a>

# Creator 拉伸粒子几何

[English](0024-creator-stretched-particles.md) | 简体中文

状态：八个受控几何用例为 verified-in-scope；真实纹理效果保真仍为 partial。

范围：Creator 3.3.2 CPU 拉伸 billboard、局部模拟/绘制缩放，以及 Godot 4.6.3 Compatibility。[渲染器手册](https://docs.cocos.com/creator/3.3/manual/en/particle-system/renderer.html)区分速度与尺寸贡献；运行白色 quad 控制另外确定 U 轴、前锚点及局部到世界速度变换。

已测平面例中，宽度为粒子 size X × drawing scale X；长度为 size Y × drawing scale Y × lengthScale + 世界速度模长 × velocityScale。U=1 位于粒子位置，U=0 沿投影运动反向延伸，quad 朝向相机。局部速度由发射器基变换，不乘原生实例的粒子尺寸缩放；用朝向基保留 V 方向。平行相机/零速度、负缩放、剪切、任意相机旋转、重力及更广模块组合另需验证。

`scripts/compare_creator_particle_stretch.py` 比较源实际渲染白 quad 和原生图像，变化速度/尺寸贡献、方向、发射器旋转和非均匀缩放。源探针读取实际 WebGL framebuffer 并保存 PNG，不用目标公式计算源几何。要求前景 IoU >=0.97、前景 RGB MAE <=2/255、源/Godot 视口正确、无错误。使用不满足拉伸映射的适配器作为失败对照，空白/背景不得稀释指标。

真实教程重放是独立证据。稀疏层前景失败不能因宽场景区域通过而豁免。几何匹配不证明混合、采样、生命周期或完整场景等价。

参考固定源提交 `2aa02adc51144327a163356f019a77560eb04460`、Creator 3.3.2、Godot 4.6.3 Windows Compatibility、四采样 MSAA。夹具独立于原生运动提供静态速度，仅在有效原生出生更新后冻结。实际适配器世界速度绑定须单独验证；几何控制不覆盖整个出生/运动管线。
