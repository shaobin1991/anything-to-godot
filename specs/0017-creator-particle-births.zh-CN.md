<a id="creator-fixed-input-particle-births"></a>

# Creator 固定输入粒子出生

[English](0017-creator-particle-births.md) | 简体中文

状态：固定教程12emitter、82立即出生用例内验证；完整生命周期/随机效果仍partial。

<a id="scope-and-native-rules"></a>

## 范围与原生规则

3.3.2 由 package 哈希记录 `source_creator_version` 并附到 emitter。共享运行时也接受 3.4.2，其范围由独立的 [3.4 出生检查](../docs/validation/creator-projectile.zh-CN.md)限定，不扩大固定场景准备命令的支持范围。未经校准或缺少版本元数据时使用回退采样器，需要独立的源对照。正常播放用 native 随机；诊断 callable 可提供 `[0,1)` 均匀值，不假设同 seed 同序列。

出生selector：`floor(uniform * 2147483647)` 得seed，`(seed * 9301 + 49297) mod 233280` 后除233280。用于受支持初始寿命、size、rotation、speed、color。颜色先按源byte插值截断再构造native；Color.lerp可能保留源已截为零的低通道。该helper不证明完整数学API、负/小数种子或任意RNG兼容。

保留draw顺序：初始selector、shape、启用时texture-animation初始化draw，再独立粒子seed `[0,233280)`。seed作诊断，匹配不证明各生命周期模块selector正确。

受测local shape：box三轴draw带scale，不额外取arc；circle/cone-base半径在 `radius*(1-radiusThickness)` 与radius线性插值，不用sqrt。hemisphere先sphere Z、azimuth、radius，再将Z反射至负半球，线性半径不用cuberoot。保留源空间偏差。其他transform、align/random-direction、arc、shape、版本/模块组合另验。[ShapeModule](https://docs.cocos.com/creator/3.3/manual/en/particle-system/emitter.html)。

普通模拟/绘制仍CPUParticles3D，诊断初始local位置/速度/Euler与出生步/预处理分开，不是渲染位置证据。

<a id="headless-comparison"></a>

## Headless 对照

`scripts/compare_creator_particle_births.py` 参数 `--web`、`--source`、`--browser`、`--target`、`--godot` 及新 `--output`。核对源目标身份，记录错误、值、draw消耗、日志、脚本/web/runtime哈希和报告。Playwright为可选验证依赖，源只读。

init包装只在probe活跃范围返回带值。清理/停止emitter，关预热/自动rate，显式emit一粒立即采状态。12emitter各五常量及一条变化带=72例；五shape thickness0/0.35另10例。2e-5比较寿命、初local位置/速度、XYsize、有效Euler、byte色、seed、draw顺序/次数。另108非负整数算术检查，共1584；错出生点和draw顺序必须失败。

不证明预热、运动、lifetime随机、任意分布或图像。退出前释放callable并允许清理；有泄漏警告/错误不算干净运行。

<a id="fixed-input-scene-diagnostics"></a>

## 固定输入场景诊断

场景 `--mode live --particle-random VALUE` 要求finite `0 <= VALUE < 1` 和版本采样器。源init只控制粒子/shape/texture调用栈，玩法随机另录；目标挂callable到现有与新emitter。双方记录控制值和非零draw次数，静默未应用必须拒绝。

解释跨引擎指标前先新场景重复双方。可重复与图像通过分开，匹配随机/初值不证明完整效果。
