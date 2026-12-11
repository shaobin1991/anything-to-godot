# 0033：有限 Cocos 区间时钟

[English](0033-cocos-interval-clock.md) | 简体中文

状态：已实现；原生对照限于 Cocos2d-x 3.17.2 和 Godot 4.6.3。

## 合约

可选的 [CocosIntervalClock](../src/anything_to_godot/runtime/cocos_interval_clock.gd) 是显式推进的 RefCounted 辅助类，提供单个有限区间的归一化进度和完成状态。调用方提供调度 delta，并负责插值、事件分发、暂停、取消及回调顺序。它不实现 ActionManager、Sequence 或通用动作转换。

- `start(seconds)` 接受有限、非负且可表示为 float32 的时长；零使用源端 epsilon。成功时重置经过时间和首步状态，非法输入返回 false，保留原区间状态。
- `advance(delta)` 接受有限、非负、可表示为 float32 且不会使累加器溢出的 delta。首步初始化为 epsilon，后续以 float32 累加，返回截断在 0 到 1 的 float32 进度。
- 未配置或 delta 非法时，`advance` 返回 NaN，不改变状态。
- `is_finished()` 表示已配置区间是否达到时长；调用方负责仅分发一次完成事件，并决定何时停止推进。

将辅助类与[声明](../src/anything_to_godot/runtime/COCOS_ACTION_NOTICE.txt)一起复制到目标工程；wheel 包含两者。规则及官方参考见 [ActionInterval.step](../docs/migration/cocos2dx.zh-CN.md#actioninterval)。

## 验收

维护的 [C++ 夹具](../tests/engine/cocos_interval_reference.cpp) 直接调用原生 MoveTo，不显示窗口。将其作为独立提供的 Windows Cocos2d-x 3.17.2 宿主入口编译，在外部工作目录执行，生成 interval-reference.json。夹具检查头文件和运行时版本，拒绝其他源版本；源 SDK 配置与编译由调用方负责。

四种时长（含零）各推进六个 delta，对照共 24 条经过时间、进度及完成状态：

```sh
python -B tests/check_cocos_interval.py \
  --reference /work/native/interval-reference.json \
  --godot /tools/godot \
  --workspace /work/interval-check
```

检查还覆盖非法输入、重新开始，并要求故意错误的首步实现被检出。固定目录保留最新报告和日志，自动清理 work。上述版本的原生向量和负对照已通过；不据此声明调度顺序、变速、重复/反向/缓动动作、重入回调或整游戏等价。
