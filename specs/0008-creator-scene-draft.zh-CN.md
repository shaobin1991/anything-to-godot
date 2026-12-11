<a id="creator-scene-draft"></a>

# Creator 场景草稿

[English](0008-creator-scene-draft.md) | 简体中文

状态：限定子集已实现，完整可玩迁移另行验收。

<a id="input-and-output"></a>

## 输入与输出

`scripts/prepare_creator_scene.py` 接受已导入Creator3.3工程、匹配检查结果、场景UUID和独立新输出。工程及 `library/` 只读，导入为前提，不运行/分发编辑器。当前viewport720×1280，其他尺寸另验布局。

输出 `scene-data.json`、设置、必要图片/音频、`source-notices/` 下可用根LICENSE/NOTICE及准备报告。对读取依赖和复制资源绑定哈希，列限定收集范围的缺资源，玩法及运行验证明确未完成。准备成功不解决资产权利。

粒子保留展开配置，材质单放 `particle_materials`，材质/renderer纹理加入共享收集和哈希。收集不创建目标粒子或翻shader，防止普通unlit构建器误解粒子材质。

<a id="deterministic-subset"></a>

## 确定性子集

- 展开本地节点/组件、属性覆盖、嵌套实例和目标覆盖；实例独立。缺失/歧义目标、循环、mounted/removed成员报错。
- 解码未压缩静态三角网格、支持float属性与8/16/32bit索引；查边界、索引、有限值，反转绕序。
- 无权重clamp标量通道用于向量/颜色。linear/Hermite保留key/导数生成Bezier；constant段用60Hz值轨道回退。未知ease、权重、binding、clip模式失败；Euler节点用YZX，连续和播放另验。
- 保留完整组件供agent适配；无缺网格/材质/精灵不代表所有粒子/脚本依赖齐全。

`scripts/build_creator_scene.gd` 构建可编辑场景和ArrayMesh。材质子集builtin-unlit opaque/alpha，UI使用声明viewport位置/锚点。AnimationPlayer保存Bezier或fallback轨道及速度。碰撞几何为Area3D/BoxShape3D，语义配置前禁用layer/mask，不是通用刚体转换。

拒绝已有场景；构建器变更使用新准备输出。[粒子适配器](0010-creator-native-particles.zh-CN.md)与网格材质分开生成。脚本、音频、按钮和接触未实现项保留 `scene-build-report.json`，未验证前不删除诊断。

<a id="evidence"></a>

## 证据

离线覆盖二进制网格边界、插值、prefab隔离/引用错误和只读/隔离。[教程记录](../docs/validation-inputs.zh-CN.md#creator-airplane)注明输入和场景检查。`tests/engine/validate_creator_scene.gd` 检查层级、几何、正交投影、动画资源/速度与可见渲染；显式菜单可见、动画零时刻和限定warmup。它不测试玩法、连续动画等价或像素一致。
