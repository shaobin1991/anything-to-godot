<a id="platform-service-shells"></a>

# 平台服务接口壳

[English](0021-platform-service-shells.md) | 简体中文

状态：激励视频桩及显式本地 mock 已实现，真实 SDK 集成尚未实现。

<a id="scope"></a>

## 范围

迁移玩法时通过预留接口表示外部服务。按影响分为可选展示、玩法门槛/奖励、必要依赖；保留调用分支和完成合约。关键玩法库不能用空方法宣称等价，接口壳不能覆盖必需行为时明确保留迁移缺口。

此壳不引入真实广告、内购、分析、认证等 SDK。首个实现是面向 Godot 4.6 的独立 GDScript 激励视频接口，需显式安装到目标工程，不自动检测或接入已有配置。

<a id="interface-and-behavior"></a>

## 接口与行为

`ad_service.gd` 继承 Node。默认 STUB 后端中 `is_ad_available(placement)` 返回 false；显式 MOCK 使用 `mock_available`。`show_rewarded_video(placement, callback)` 异步返回字典，包含 `placement`、`backend`、`simulated`、`status`、`reward_earned`。status 为 `unsupported`、`unavailable`、`completed`、`failed`、`cancelled`、`busy` 或 `invalid_placement`。只有显式 mock 完成可设 `reward_earned=true`，不表示真实播放或奖励验证。

MOCK 可选择完成/失败/取消，不涉及网络、视频 UI、SDK 初始化、凭证或支付。请求时捕获配置。重叠请求返回 busy，不影响已接受请求。每个请求最多回调一次，所有回调均延迟。空 placement 无效。回调所有者已释放、排队删除或脱离树时不完成；服务退出或释放使待处理回调失效。使用绑定所有者的方法；捕获其他对象的 lambda 仍需调用方检查生命周期。

日志标识 stub/mock 调用。迁移报告记录替代的 SDK/源调用、后端、受影响玩法分支、模拟检查及未完成真实集成。mock 成功只验证本地成功分支，不验证奖励、反作弊、网络、真实取消或平台合规。

<a id="validation"></a>

## 验证

维护的无界面 `tests/engine/validate_ad_service.gd` 在新外部 Godot 工程运行，运行脚本位于 `res://ad_service.gd`，参数 `--output NEW_JSON`。覆盖默认不支持、显式无广告、模拟成功/失败/取消、延迟交付、重叠请求、配置捕获、无效 placement、回调所有者销毁及服务退出。真实引擎版本、逐项结果和日志留在产品树外。mock 通过不能提升源 SDK 兼容或完整游戏验收状态。
