<a id="no-contact-chipmunk-motion-phase"></a>

# 无接触 Chipmunk 运动阶段

[English](0025-chipmunk-motion-phase.md) | 简体中文

状态：观察的 Creator 1.0.1 应用自由飞行轨迹为 verified-in-scope；接触处理未验证。

源夹具为 The Cannon，应用提交 `2b1fb3b3b9ff1c25552f8ea62c3628f7a8e44054`，发布构建提交 `35501be10ccfd02e64e1d68a868ae59454810fd5`。在只读、本地提供的发布 `play/` 页面，用 `tests/engine/creator1_chipmunk_motion_probe.js` 观察原 `game`、`bullet` 组件。等待场景/物理空间就绪，新页面固定 `Math.random=()=>0.5`，收集浏览器错误；仅无错误时添加空 `browser_errors`。随 JSON 保留源/构建/探针哈希。辅助脚本手动推进源 game 组件，不证明自动帧循环顺序或调度等价；不捆绑游戏资产或引擎。

`tests/engine/compare_chipmunk_motion_phase.gd` 接收 `--reference` 和新 `--output`，使用调用方独立 Godot 工程及无界面 Godot 4.6.3。每例声明初位置/速度、重力、形状尺寸、固定 dt 和观察样本。源 Y 向上转为目标 Y 向下；替换阻尼为零、禁用睡眠/接触。每个位置/速度分量误差须 <=0.002 源单位。拒绝不支持源版本和非倒数形式固定步长；输出保留实际状态和逐项失败。

默认使用原生 RigidBody2D、`custom_integrator=true`，在当前步位置推进后的 `_integrate_forces` 应用重力。原生碰撞/位置机制保留，只适配有界力阶段。`--default-integrator` 是必需负控：仅对齐重力/阻尼时应不满足相同位置阈值。调用方不得加入其他重力覆盖或交互刚体。

比较三种步长、每例二十个状态的位置/速度 XY。修正模式须通过，默认积分负控须失败，两次 stderr 均须为空。范围不含碰撞、恢复/摩擦、回调、移除、可变 dt、视觉旋转或完整玩法。
