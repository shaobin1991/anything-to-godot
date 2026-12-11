<a id="creator-render-baseline-settings"></a>

# Creator 渲染基线设置

[English](0014-creator-render-baseline.md) | 简体中文

状态：限定四场景内验证，完整游戏另验。

记录原WebGL context及实际samples、目标renderer与MSAA。固定build antialias=true、4samples；参考配置原生4x3D MSAA，不从任意Creator或枚举值推断。图形测试小窗、不抢焦点、不置顶。

仅Godot4.6.3 Compatibility：受测opaque、白tint、builtin-unlit纹理用小型unshaded空间shader及版本颜色LUT；保留原生几何、采样、剔除和opaque深度。其他technique/tint/版本/renderer保留StandardMaterial3D。LUT系数保留Godot MIT，不复制源引擎渲染实现。

要求状态匹配，菜单、开场、数字及接触结算通过原门槛，保留墨迹守卫。先单测MSAA再加颜色适配，区分边缘与颜色。测试核对MSAA、shader/声明及所有材质参数。它不证明任意HDR/tonemap、透明色、自然粒子/时钟或全游戏等价。
