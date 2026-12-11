<a id="native-3d-contact-response-checks"></a>

# 原生 3D 接触响应检查

[English](0041-native-contact-response.md) | 简体中文

<a id="scope"></a>

## 范围

在 60 Hz 的 GodotPhysics3D 4.6.3 中检查独立的等质量球对，不需要渲染、资产或源引擎。它检查物理映射的原生一侧，不证明跨引擎接触等价。

每球半径为 0.125，重力／阻尼／摩擦为零，bounce 为 0.125。X 方向速度相反，大小取 1、3、6，初始球心间距取 2、2.02。配置分别为：默认 shape bias／16 次迭代、显式 shape bias 0.2／16 次迭代、默认 shape bias／32 次迭代。shape bias 为零表示使用引擎默认值，不代表关闭修正。按[快照阶段](../docs/migration/cocos-creator-34.zh-CN.md#physics-snapshot-publication)读取实际服务器接触与状态。

<a id="acceptance"></a>

## 验收

18 个用例均须发生原生接触。等质量正碰的反弹速度须符合合并 bounce 0.25，容差 `1e-5`。上述 bias／迭代设置变化不应改变首次接触的反弹速度，使用同一容差。低 shape bias 位置对照须能区分位置修正和物理反弹；位置完全不变的对照无效。

`tests/engine/validate_physics_contact_response.gd` 接受 `--output NEW_ABSOLUTE_JSON`。要求输出父目录存在、文件尚不存在，并使用指定引擎／后端／步频。记录实际引擎版本、配置、首次接触位置／速度、检查数量和失败项；失败时退出非零。退出前释放自有刚体，不接受运行错误。输出保留在工程外。

更广速度、不等质量、斜碰、角运动／摩擦耦合、堆叠、其他后端／版本及完整玩法分别验证。原生固定恢复系数检查不能覆盖掉源引擎与穿透／软约束相关的观测。
