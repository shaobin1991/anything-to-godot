# 角色资产验证

[English](character-validation.md) | 简体中文

目标导入并保存后，在新进程运行：

```sh
godot --headless --path /target --script /repository/scripts/check_character_assets.gd -- res://character.tscn /work/expected.json
```

期望文件使用相对场景根节点的 AnimationPlayer 路径，列出包含库名前缀的必需动画：

```json
{"players": {"Actor/AnimationPlayer": ["locomotion/walk", "locomotion/idle"]}}
```

从源资源清单提取期望。要求退出 0、JSON `passed=true`、`checks` 非零且引擎日志干净。stdout/stderr 保存在工程外。空播放器映射和空动画列表属于无效输入。仅检查声明播放器的动画轨道；场景中所有显式带 Skin 的网格均检查绑定。

schema-v1 报告包含引擎身份、场景及期望哈希、期望与现有动画、Skin 绑定、错误和缺口。播放器或动画缺失、空轨道或关键帧、变换节点或骨骼无法解析、Skeleton3D 路径无效、空 Skin 绑定及无效绑定骨骼均失败。非变换属性和事件轨道列入 `gaps`，需要单独验证。场景哈希不覆盖外部动画库和网格，应另存依赖清单与哈希。

脚本不保存场景，也不将场景加入树。实例化可能运行脚本初始化器：只加载可信资源，初始化可能写数据时使用可丢弃的目标副本。这是结构检查，保留 `behavior_verified=false`、`deformation_verified=false`。有效但错误的路径、缺失网格或 Skin、权重、静止姿态、缩放及控制器语义均需独立检查。资源生成、玩法接入与视觉一致性分开报告。

设置 `GODOT_BIN`，运行 `python -B -m unittest discover -s tests -p test_character_assets.py -v`。原创合成资源保存两套独立动画库和不同骨架路径，在新进程重载，并通过 AnimationPlayer 采样两个骨骼姿态。错误路径、缺失动画、空关键帧及错误绑定作为失败对照。修复转换器时还需对应的双实例 base/override 保存重载回归；此夹具不验证外部控制器转换。

变形验收使用带权重网格与动画骨骼，声明静止和绑定变换及固定采样时刻，将实际离屏轮廓或顶点与独立期望比较。错误骨架绑定和轨道路径必须失败。采样姿态不能证明连续播放、过渡、根运动或重定向。参考：[AnimationPlayer](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html)、[MeshInstance3D](https://docs.godotengine.org/en/4.6/classes/class_meshinstance3d.html)、[Skin](https://docs.godotengine.org/en/4.6/classes/class_skin.html)。
