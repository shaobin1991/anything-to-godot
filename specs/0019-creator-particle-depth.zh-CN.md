<a id="creator-particle-depth-comparison"></a>

# Creator 粒子深度比较

[English](0019-creator-particle-depth.md) | 简体中文

状态：Godot 4.6.3 Compatibility 有界适配；完整图像验收仍为部分通过。

<a id="behavior"></a>

## 行为

固定 Creator 3.3.2 粒子材质使用严格 `LESS` 深度测试，不写深度。教程背景与 portal 粒子可共面；Godot Compatibility 默认接受相等深度，使源拒绝处仍显示粒子。不要移动原几何或删除效果掩盖差异。

在 Godot 4.6.3 Compatibility 的版本限定采样路径启用粒子 shader 的 `strict_depth_test`。用最近邻、不重复的 `hint_depth_texture` 读取不透明深度，目标深度方向反转，因此 `FRAGCOORD.z <= opaque_depth` 时 discard。保留普通原生深度测试，不写粒子深度。其他版本/渲染器未验证前禁用附加比较。这只是限定的不透明深度比较，不是通用源管线状态导入器。

参考：[Creator pass 参数](https://docs.cocos.com/creator/3.3/manual/en/material-system/pass-parameter-list.html)、[Godot 4.6 空间 shader 深度模式](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html)、[深度纹理重建](https://docs.godotengine.org/en/4.6/tutorials/shaders/advanced_postprocessing.html)。

<a id="checks-and-limits"></a>

## 检查与限制

图形 Godot 参数：`--resolution 180x180 --fixed-fps 60 --path TARGET --script ABSOLUTE_PATH_TO/tests/engine/validate_creator_particle_depth.gd -- --output NEW_JSON`。小型、不可抢焦、非置顶窗口绘制蓝色不透明 quad 和白色粒子 shader quad。四个检查要求：后方拒绝、相等拒绝、前方 0.01 单位可见、关闭附加比较后相等深度可见。引擎 stderr 必须为空。

受控/自动场景及粒子图像单独检查。原生批次/参数相同不能替代等分辨率图像比较。报告保留严格深度控制和完整场景未解决差异。

夹具不证明任意投影/缩放精度、亚像素共面边缘、所有 MSAA resolve、写深度的透明物或任意源覆盖。扩展结论前须验证这些条件。
