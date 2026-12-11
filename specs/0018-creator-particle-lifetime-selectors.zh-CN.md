<a id="creator-particle-lifetime-selectors"></a>

# Creator 粒子生命周期选择器

[English](0018-creator-particle-lifetime-selectors.md) | 简体中文

状态：隔离3.3.2选择域内验证，完整效果仍partial。

<a id="runtime-contract"></a>

## 运行合约

出生采样器保留独立整数seed `[0,233280)`，lifetime模块用它而非初值ratio。`P(s) = ((s * 9301 + 49297) mod 233280) / 233280`：

| 属性 | 选择器 |
|---|---|
| Rotation Z | `P(seed + 125292)` |
| Uniform size | `P(seed + 39825)` |
| Texture frame over time | `P(seed + 90794)` |
| Velocity speed modifier | `P(seed + 197866)` |
| Velocity X | `P(seed XOR 197866)` |
| Velocity Y | `P(seed XOR 156497)` |
| Velocity Z | `P(seed XOR 984136)` |

应用到native角速度、size、静态sheet参数、普通velocity/speed及已有combined-gravity位置适配。保留出生draw顺序；其他源版本独立验证前走原policy。Godot继续普通模拟绘制。

不覆盖随机startframe/gradient、分轴size/rotation、非线性纹理、force、trail、任意帧率或完整轨迹图像，见[粒子模块](https://docs.cocos.com/creator/3.3/manual/en/particle-system/overview.html)及[出生合约](0017-creator-particle-births.zh-CN.md)。

<a id="verification"></a>

## 验证

`python scripts/compare_creator_particle_lifetimes.py` 使用 `--web`、`--source`、`--browser`、`--target`、`--godot` 和新 `--output`，双方headless，要求固定源3.3.2。记录错误与实现哈希，native stderr或失败均拒绝。

源probe隔离单粒unit-range模块，逐个seed0..233279采真实输出，不含预期公式。selector乘233280舍入为uint32小端流并哈希，五域含三velocity共1632960标量。再644未量化样本核对真实配置角速度、birthvelocity、initialspeed、bakedsize及animoffset。既有最大误差<3.2e-8，容差2e-5。

域指纹错及未量化样本错分别必须失败。改seed获取须重跑出生draw/初值。参数指纹只覆盖声明域，全场景门槛不变且独立。
