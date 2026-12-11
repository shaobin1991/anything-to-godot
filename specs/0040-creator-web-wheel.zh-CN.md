<a id="creator-web-wheel-input"></a>

# Creator Web 滚轮输入

[English](0040-creator-web-wheel.md) | 简体中文

状态：已实现用于 Godot 4.6.3 Web 的显式可选运行时适配器，保留 Creator 3.4.2 Web 滚轮语义。原生桌面／设备滚轮行为不在此合约内。

<a id="input-and-behavior"></a>

## 输入与行为

Creator 3.4.2 Web 输入将 DOM `deltaY` 乘以 `-5` 作为滚轮 Y，不转换 `deltaMode`。Godot 4.6.3 将像素／行／页增量分别乘以 `0.03`／`0.3`／`1` 作为按钮 factor。所得 factor 不保留原始 delta mode，因此不能通过一个固定倍率恢复全部源事件。见[固定版本定义及适用范围](../docs/migration/cocos-creator-34.zh-CN.md#eventmouse-wheel-values)。

`runtime/creator_web_wheel.gd` 是显式安装到目标的 RefCounted 辅助类。不改源工程，不打开浏览器／窗口，不注册全局 agent 工具。目标负责其生命周期：

1. Web canvas 存在后构造并调用 `attach()`。可传 canvas ID 选择指定画布，否则选择第一个 canvas。
2. 在所属节点的 `_input` 对所有事件调用 `tag(event)`。按下的滚轮按钮事件会消费对应 DOM 记录，将 `creator_scroll_y` 元数据附在该事件上；释放和无关事件不消费记录。
3. 仅在已有玩法输入路径（如 `_unhandled_input`）中使用元数据，避免被 UI 消费的滚轮事件引起玩法缩放。保留源的玩法敏感度及限制。
4. 所属节点退出时调用 `detach()`，只移除自己的监听器，释放回调／队列引用。重复附加／移除不能产生重复监听器。

监听器在引擎监听器前采集有限的原始增量，不阻止默认行为、停止传播或直接调用玩法。水平事件也要消费，其源滚轮 Y 为零，防止后续垂直事件错配。每个实例拥有独立回调和 FIFO。滞留超过 1024 个事件时标记溢出，直到干净重连前停止提供适配值，不静默猜单位。滚轮事件缺少对应 DOM 记录时报告失败。非 Web 环境中的 `attach()`／`tag()` 不安装内容并返回 false。

<a id="acceptance-and-limits"></a>

## 验收与限制

使用真实浏览器 WheelEvent，检查正负像素、行、页输入、连续事件、水平后垂直的顺序、按下／释放，以及移除／重连。与原版运行值或玩法状态对照，不只验证代数期望；保留错误倍率反例。无 DOM 事件的 Godot 合成输入不属于此适配路径，原生系统输入另需映射。

[工程参考](../docs/validation/creator-projectile.zh-CN.md)将限定运行输入证据与画面／物理验收分别记录。转换器不会自动安装或绑定此辅助类。
