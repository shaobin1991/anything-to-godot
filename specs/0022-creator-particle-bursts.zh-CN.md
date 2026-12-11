<a id="creator-particle-burst-frame-boundaries"></a>

# Creator 粒子 burst 帧边界

[English](0022-creator-particle-bursts.md) | 简体中文

状态：七个全新单组调度用例为 verified-in-scope；激活阶段与完整效果渲染分别限定。

<a id="scope-and-definition"></a>

## 范围与定义

范围为 Creator 3.3.2、固定教程中 time=0、重复六次、间隔 0.12 的单 burst 组，以及 Godot 4.6.3 Compatibility 原生粒子适配器。[官方主模块参考](https://docs.cocos.com/creator/3.3/manual/en/particle-system/main-module.html)定义时间、数量、重复次数和间隔，不定义离散帧边界及漏事件行为。以下为版本限定运行观察，不是通用粒子规则。

全新隔离发射器关闭 rate-over-time 后，事件时间落在 `[previous_time, current_time)` 时处理 burst；初始 lifetime 扩展为 `event_time - previous_time`，年龄/运动仍推进完整更新 delta。事件恰好在区间末端时等下一更新。大更新跳过下一待处理重复时，不补发该组。比较 oracle 以源数量/年龄/lifetime 快照为准，不假定调度公式。

<a id="implementation-boundary"></a>

## 实现边界

分开完整出生 delta 与 burst lifetime 扩展；直接 emit 与连续发射保持原合约。保留源版本门控，各组独立，漏事件不转为额外粒子。循环回绕、启动延迟、多组/交互组、count 曲线、容量耗尽和任意帧序列需另做源验证。隐藏到激活的帧顺序是独立生命周期问题，不能用无解释 burst 偏移修复。

<a id="verification"></a>

## 验证

`scripts/compare_creator_particle_bursts.py` 复用固定源比较框架。每例新建发射器、禁用自动播放/预热及运动/模块，记录实际 emit 参数和显式更新后的数量/年龄/lifetime。目标用相同 dt 序列：60/30 Hz、0.07、精确间隔 0.12、大步长 0.35/0.5/1.0。不一致返回非零；源参考、原生结果、哈希及日志留在外部。破坏预期批次作为负控。适配器改变后重跑受影响出生、预热和场景检查。本合约不证明图像或游戏整体等价。

源参考将每个 delta 作为八字节小端 Float64 传输，在 Godot 4.6.3 Windows 解码。近似十进制相同不足以证明事件区间成员相同。这是限定版本/平台的测试传输，不保证通用二进制序列化。参考：[JSON 数值解析](https://docs.godotengine.org/en/4.6/classes/class_json.html)、[PackedByteArray 解码](https://docs.godotengine.org/en/4.6/classes/class_packedbytearray.html#class-packedbytearray-method-decode-double)。

支持序列须通过；损坏预期 lifetime 及不保留边界的适配器须失败。出生、生命周期选择器、预热批次及条件运动为独立回归。

<a id="activation-phase"></a>

## 激活阶段

版本限定的隐藏后自动重启：发现激活时初始化播放，下一个 process 帧开始模拟。显式 restart 后手动 advance 保持显式步进。激活时也刷新绘制/继承缩放 uniform。跨激活比较数量、经过时间、年龄及 lifetime；其他场景加载和生命周期顺序另需验证。
