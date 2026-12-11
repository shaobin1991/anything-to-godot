<a id="creator-animation-startup-clock-and-scene-playback-checks"></a>

# Creator 动画起始时钟与场景播放检查

[English](0016-creator-animation-clock.md) | 简体中文

状态：固定教程三clip、五自动播放快照内验证，完整粒子/游戏另验。

<a id="native-playback-contract"></a>

## 原生播放合约

保留AnimationPlayer、Bezier/value、循环、速度和插值。Creator3.3.2新播放首更新采零，再累计；Godot默认首更新就前进，play也不立即应用初姿态，可能差一帧或暴露错误结算姿态。

准备读取并哈希package，仅精确3.3.2启用 `scene-data.json.animation_clock.first_update_zero`。其他/缺失保持默认等待验证。启用时每个AnimationPlayer挂creator_animation_player.gd，设手动callback，在animation_started采零、首process保持，之后playing时native advance(delta)。重入树不重复连信号，不替换原生插值。blend、queue、倒放、pause/resume、别版本及变帧率另验。

定义：[AnimationPlayer.play](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html#class-animationplayer-method-play) 的延迟与advance(0)；[手动callback](https://docs.godotengine.org/en/4.6/classes/class_animationmixer.html#enum-animationmixer-animationcallbackmodeprocess)。

<a id="scene-comparison-modes"></a>

## 场景比较模式

compare_creator_scene_render.py接受 `--web`、`--source`、`--browser`、`--target`、`--godot`、新 `--output`，需可选Playwright/Pillow及图形Godot。`--mode`：

- `controlled` 默认按0012四例，关粒子，背景/默认clip采零，结算0.8秒。
- `animation` 先明确重启autoplay，再普通director/process运行；关粒子，采菜单120tick、开场48、接触结算303/327/351，不在采图时seek到预定时刻。
- `live` 相同五例，显式重启/预热后开粒子；玩法随机受控记录，粒子默认不控。保留失败和粒子诊断，仅用于诊断，偶然图通过不代表整游戏。

[0017](0017-creator-particle-births.zh-CN.md) 可加 `--particle-random VALUE`，和玩法控制分开。即便固定值图重复，也保留失败，不证明任意种子。

源HTML在初始化前规范化，每例新浏览器；目标每例新场景，事件/随机回放，固定60Hz，小窗180x320、不抢焦点/置顶，内部720x1280。只在指定模拟帧后冻结，不改变最终姿态。

自动模式以2e-5比clip身份、时长及播放时刻；源循环时间无界，按duration取模并覆盖边界。所有不符时钟参与overall。空检查、缺clip、错时长、非有限时间、差一帧均失败。粒子数/时间仅诊断，不断言不受控随机相等。

图像/玩法门槛按0012。五图20区、三clip13个活跃时钟检查；姿态通过不证明时钟，通过无粒子动画不证明自然粒子。未挂接适配器的目标作为失败集成对照。
