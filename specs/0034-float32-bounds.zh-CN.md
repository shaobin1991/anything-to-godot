# 0034：float32 轴对齐包围盒

[English](0034-float32-bounds.md) | 简体中文

状态：已实现；原生对照范围为 Unity 2021.3.45f2 与 Godot 4.6.3。

## 合约

[Float32Geometry](../src/anything_to_godot/runtime/float32_geometry.gd) 提供 `axis_aligned_bounds_size(center, geometry_size) -> Vector2`。输入为世界坐标中的矩形中心和非负完整尺寸，二者使用相同单位。中心指查询包围盒之前的几何中心，不是从已舍入包围盒反推的中心。输入、半尺寸、各轴下界和上界以及最后的差值，逐步舍入到 float32。非有限输入、负尺寸或 float32 溢出返回非有限向量；支持零尺寸。辅助代码不保存可变状态。

这是主动调用的数值适配，只覆盖活动、已烘焙缩放的轴对齐矩形，不是 Collider2D 转换器。旋转或剪切形状、禁用或未激活的碰撞体、宽阶段扩展包围盒及碰撞皮肤不在合约内。数值计算影响玩法时，先复现源坐标单位中的运算，再换算单位。分发时随代码附上工具的 MIT 许可。

## 验收

维护的 [Unity 夹具](../tests/fixtures/unity-bounds/BoundsProbe.cs) 读取六组中心、尺寸对应的实际 Collider2D.bounds，每组分别使用烘焙尺寸和 Transform 缩放。它在独立、可清理的 Unity 2021.3 编辑器工程运行，不含游戏资产。将十二项原生尺寸向量按 float32 精确对照，并检查无效输入、溢出和零尺寸。故意直接返回几何尺寸的负对照必须失败。

```sh
python tests/check_unity_bounds.py --unity /tools/Unity --godot /tools/godot-editor --workspace /work/unity-bounds
```

报告绑定夹具、辅助代码摘要及引擎版本。成功或失败后均清理临时工程。尺寸验证通过不能证明碰撞解算、形状顺序、通用 Bounds 转换或整游戏等价。
