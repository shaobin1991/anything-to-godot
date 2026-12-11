<a id="cocos2d-x-validation-project-2048"></a>

# Cocos2d-x 验证工程：2048

[English](cocos2dx-2048.md) | 简体中文

本页介绍预备 2048 验证工程与实现追踪；可复用指导见[引擎 API 参考](../migration/cocos2dx.zh-CN.md)。源为 dzzhyk/2048_Game-Cocos2d-x 提交 `136e44d521f836a1f96351e433d275b1ab86c2c8`。原引擎版本未固定，本地源验证使用 Cocos2d-x 3.17.2。目标 Godot 4.6.3/GDScript，代码创建 UI。参见[行为规范](../../specs/0002-cocos2dx-2048-code-mvp.zh-CN.md)。

源 GameScene.cpp、Card.cpp、MainMenu.cpp 和目标 game.gd、board.gd、Main.tscn 的位置见[输入说明](../validation-inputs.zh-CN.md#cocos2dx-2048)。

<a id="project-implementation-trace"></a>

## 工程实现追踪

除明确标注外，各行为对应均为 `sample-implemented`，不是可执行替换规则。

| ID | 源 API/行为 | Godot 实现 | 前提与差异 |
|---|---|---|---|
| validation.cocos2dx.scene-rebuild | Scene::create、Layer::create、addChild | 根 Control、_clear_content、add_child | 单根下重建菜单/棋盘，未复现场景栈 |
| validation.cocos2dx.display-geometry | LayerColor::create、setPosition、Color4B | _rect：ColorRect、position、size、Color8 | 固定无变换布局 top Y=1136-source_y-height，不是通用规则 |
| validation.cocos2dx.label-layout | Label::createWithTTF/createWithSystemFont、setString、字号/颜色 | _label、_refresh：Label.text、主题覆盖、显式框 | 用默认字体，度量/基线/锚点不同，未证明像素相等 |
| validation.cocos2dx.menu-activation | 菜单 Label 命中与触摸回调 | Button.pressed.connect(_start_game) | 替换 touch-began，精确按下/释放时机不同 |
| validation.cocos2dx.swipe-input | EventListenerTouchOneByOne、Touch::getLocation | _input：InputEventScreenTouch、指针 ID，新增鼠标 | swipe_direction 翻 Y、保留整数截断及 +50 偏差，不是通用分发适配 |
| validation.cocos2dx.board-move | doUp/doDown/doLeft/doRight、Card 数值 | Board.move、cells、score | 源零行仍为底行，每步只合并一次，逻辑与显示分离 |
| validation.cocos2dx.tile-spawn | 递归 CCRANDOM_0_1 生成 | Board.spawn：枚举空位、RandomNumberGenerator | 保持意图上的均匀空位及 90% 2/10% 4；随机流不同，满盘 false |
| validation.cocos2dx.tile-appearance | Card::setNumber、得分 Label | _refresh：颜色/文字/字号阈值 | 保留调色及空外观；分数字号改连续区间，包含源恰为 100000 的缺口 |
| validation.cocos2dx.best-score-save | UserDefault 整数最高分 | _ready、_save_best：ConfigFile、user:// | 新路径/键，不导入源存档；结束保存并查错，验证用隔离存档 |
| validation.cocos2dx.scene-fade | TransitionFade::create(1.5,...)、切场景 | _fade_to_new_game：覆盖层、双 tween、状态保护 | 0.75 秒淡出+0.75 秒淡入，只保留时长意图，不保留场景栈/精确生命周期 |
| validation.cocos2dx.round-restart | checkGameOver | Board.is_game_over、apply_move、_finish_round | 成功移动/生成后检查，达到 2048 不终止，先存再重启 |
| validation.cocos2dx.audio-font-resources | 源音频/字体/背景音频生命周期 | unsupported | 未移植；见生成报告，选择目标 API 也只能算提案，不能算已验证支持 |


<a id="verification-ledger"></a>

## 验证台账

状态遵循[验证合约](../migration/README.zh-CN.md#api-reference-and-verification-contract)。源／版本范围见上方。复现命令、C++ oracle 提取、用例生成及 Godot 断言为仓库证据。记录的验证覆盖 4028 个 C++ 比较用例、21 个 Godot 运行检查，本地输出不分发。新 PR 须提供自己的日期/版本结果。

| ID | 验证 | 已有检查与缺口 |
|---|---|---|
| validation.cocos2dx.scene-rebuild | partial | 菜单、棋盘及重启执行；完整场景栈、所有权、生命周期未验 |
| validation.cocos2dx.display-geometry | unverified | 节点存在，但无几何/颜色比较验证坐标配方 |
| validation.cocos2dx.label-layout | unverified | Label 存在，字形、布局、字体度量和视觉未比较 |
| validation.cocos2dx.menu-activation | partial | 注入鼠标启动通过，源 touch-began 时序及所有按钮模式未验 |
| validation.cocos2dx.swipe-input | partial | 四方向、小滑动偏差、注入触摸/鼠标合并通过；多指、取消、设备、全部视口变换未验 |
| validation.cocos2dx.board-move | verified-in-scope | 4028 固定用例比较棋盘、分差、变化标志、终态，不覆盖所有棋盘 |
| validation.cocos2dx.tile-spawn | partial | 初始/生成数量、无效移动不生成、满盘拒绝通过；统计分布及源随机等价未验 |
| validation.cocos2dx.tile-appearance | unverified | 无专门调色板、文本内容、字号阈值断言 |
| validation.cocos2dx.best-score-save | verified-in-scope | save high score/high score persisted 在隔离文件断言 ConfigFile 保存/加载 best=128；不含原存档导入、启动读取、I/O 恢复 |
| validation.cocos2dx.scene-fade | partial | 菜单及结束转场在 1.6 秒等待前完成；曲线、阶段及源生命周期未验 |
| validation.cocos2dx.round-restart | partial | 终态参与 4028 比较，成功终止移动触发转场并重启两块；完整生命周期未验 |
| validation.cocos2dx.audio-font-resources | unverified | 不支持，无音频/字体/后台生命周期证据 |


参考：[外部验证输入](../validation-inputs.zh-CN.md#cocos2dx-2048)、[C++ oracle extraction](../../scripts/make_2048_reference.py)、[case generation](../../scripts/generate_2048_cases.py)、[Godot assertions](../../tests/engine/validate_2048.gd)。

<a id="project-implementation-notes"></a>

## 工程实现说明

<a id="coordinates-and-anchors"></a>

### 坐标与锚点

固定高度屏幕中，左下角定位、高 h 的矩形：

```gdscript
node.position = Vector2(source_x, 1136 - source_y - h)
```

居中文字需测量文本框和半尺寸偏移，见 _label。不要套用到 Label、嵌套变换、Node2D 或旋转/缩放父级。一般布局须考虑源锚点、父变换、视口及目标布局。当前引擎检查验证节点数量和输入，不覆盖全部渲染几何。

<a id="input-and-preserved-source-quirks"></a>

### 输入及保留的源特性

计算滑动前将触摸坐标转回源方向，保留整数截断与 delta+50 比较。因此短右滑仍可能判左；修复是独立产品变更。方向键和 R 重启为显式桌面新增。

<a id="pure-logic-and-presentation"></a>

### 纯逻辑与表现

Board.move 对 16 个整数单元运算并返回变化。apply_move 再更新最高分、生成、刷新 UI、检查结束。保留顺序，无效移动不生成。此分离允许不依赖渲染/音频地比较源 C++。

<a id="ownership-and-transitions"></a>

### 所有权与转场

_clear_content 移除旧子树并 queue_free，不逐字翻译 autorelease。淡出层留在子树外，重建棋盘不删它；transitioning 阻止重叠输入/转场。其他移植中的分离/引用计数对象需独立分析。

<a id="editable-scenes"></a>

### 可编辑场景

当前 Main.tscn 只有根和脚本。提取稳定菜单/棋盘为可编辑场景仍为 proposed。先定义编辑器拥有的值，启动代码不得覆盖有意布局编辑。随机生成留在运行逻辑。

<a id="validation-and-limits"></a>

## 验证与限制

validate_2048.gd 对 C++ 结果比较棋盘、分差、变化和终态，再检查菜单激活、转场完成、节点数量、键盘/触摸/鼠标、生成数量、无效移动、最高分持久化及重启。提取/用例脚本提供 oracle，输入说明提供复现。

CLI 独立测试源校验、只读、输出隔离与可复现性。原引擎检查和 C++ 算法对照支持不同声明；导出目标使用[参考导出验收流程](../testing.zh-CN.md#exported-reference-acceptance)。生成或有界运行检查均不证明完整视觉、精确 RNG、音频、场景栈、所有平台打包及完整后台生命周期等价。实际运行结果保存在验证报告中。

参考：[Godot assertions](../../tests/engine/validate_2048.gd)、[C++ oracle extraction](../../scripts/make_2048_reference.py)、[case generation](../../scripts/generate_2048_cases.py)、[外部验证输入](../validation-inputs.zh-CN.md#cocos2dx-2048)。

<a id="applying-these-notes-to-another-project"></a>

## 应用于其他工程

复用语义问题及测试方法，按新工程版本、变换、资源和行为逐条复查。固定哈希有意拒绝变化的示例代码；新工程需要新范围/验证，不能绕过哈希。本页映射不会被 CLI 自动执行。
