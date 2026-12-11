<a id="platform-service-shells"></a>

# 平台服务壳

[English](platform-services.md) | 简体中文

固定版本的可选 AdMob Mediation 与 Game Center 适配器见[独立工具](standalone-tools.zh-CN.md)。本页接口壳仍独立，迁移命令不会自动接线。通过小接口及明确本地模拟保留不可用、成功、错误与取消分支。判断依赖是否影响核心玩法：可选服务用 stub，奖励/复活门槛用可控 mock；空壳无法复现的关键模拟或内容依赖仍是迁移缺口。

<a id="rewarded-video"></a>

## 激励视频

把 [ad_service.gd](../src/anything_to_godot/runtime/ad_service.gd) 复制到目标并挂到有明确所有者的 Node。默认返回 unsupported/unavailable 并记录未实现。显式选择 MOCK 来测试玩法分支：

```gdscript
var ads = preload("res://ad_service.gd").new()

func _ready() -> void:
    add_child(ads)
    ads.backend = ads.Backend.MOCK
    ads.mock_available = true
    ads.mock_outcome = ads.MockOutcome.COMPLETED

func request_revive() -> void:
    ads.show_rewarded_video("revive", _on_ad_result)

func _on_ad_result(result: Dictionary) -> void:
    if result.reward_earned:
        # MOCK exercises the local reward branch; no real ad was shown.
        revive_player()
    else:
        show_ad_unavailable(result.status)
```

`revive_player` 和 `show_ad_unavailable` 是游戏接入点，不是适配器方法。`is_ad_available("revive")` 查询模拟可用性；不可用时 show 仍返回结果。MOCK 可选择 failed/cancelled，回调延迟交付，不显示视频，也没有网络、广告平台或插件依赖。壳随运行时源码提供，现有命令不会自动安装或接线。

结果含 `backend` 和 `simulated`，诊断及报告保留该区别。回调绑定拥有它的 Node，服务随指定场景/服务所有者释放。持久服务回调对象池节点时，调用者增加激活代次检查。模拟完成不证明真实 SDK 发放奖励。Godot [Callable 有效性](https://docs.godotengine.org/en/4.6/classes/class_callable.html)与[延迟调用](https://docs.godotengine.org/en/4.6/classes/class_object.html#class-object-method-call-deferred)只定义交付原语，不证明源 SDK 等价。

<a id="integration-record-and-future-backend"></a>

## 集成记录与未来后端

记录被替换 SDK/版本/调用、玩法门槛、接口、stub/mock 及所测结果；真实集成标记未实现。保留源奖励/取消语义，不能认为所有完成回调都能发奖。

沿实际调用链检查可用性、结果处理、显示状态与持久化状态。保留源端的状态提交时机，区分界面更新与存储状态变更。检查成功、取消、失败和重复回调，并覆盖场景退出及所有者复用。平台回调和延迟界面任务绑定激活代次，避免过期请求修改后续交互。分别说明检查覆盖的是源逻辑、本地模拟还是真实服务。

未来真实后端保留调用者合约，映射平台可用性、异步播放、错误/取消和已确认奖励事件。独立声明版本/平台、许可和真实测试。其他服务在遇到时才添加接口；当前没有通用 SDK 路由或现成支付/登录模拟器。精确合约见 [spec 0021](../specs/0021-platform-service-shells.zh-CN.md)。
