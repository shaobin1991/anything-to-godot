<a id="cocos2d-anything-to-godot-api-reference"></a>

# Cocos2d-x 到 Godot API 参考

[English](cocos2dx.md) | 简体中文

参见 [Cocos2d-x 基础映射](cocos2dx-foundations.zh-CN.md)获取子系统定义与文档推导配方。新增提案不会扩大本参考的验证范围。

<a id="version-scope-and-navigation"></a>

## 版本范围与导航

源参考为 Cocos2d-x 3.x 官方 `v3x`（标注 v3.17），以及明确注明的 3.17.2 源码后备。目标为 Godot 4.6/GDScript；既有运行检查使用 4.6.3。文档链接于 2026-11-12 检查，复用前核对精确版本。

按源子系统、类、成员组织精选条目，不复制完整官方目录。条目为上下文相关指导，不是自动规则；未列 API 的覆盖未知。状态遵循[验证合约](README.zh-CN.md#api-reference-and-verification-contract)。

- 场景图：[Node](#node)
- UI：[LayerColor](#layercolor)、[Label](#label)
- 输入：[触摸监听与 Touch](#eventlistenertouchonebyone-and-touch)
- 存储：[UserDefault](#userdefault)
- 动作：[ActionInterval](#actioninterval)
- 转场：[TransitionFade](#transitionfade)
- 工具：[随机数](#random-generation)
- 物理：[世界、刚体、接触与关节](cocos2dx-physics.zh-CN.md)
- [迁移配方](#migration-recipes)
- [验证证据](#validation-evidence)

<a id="scene-graph"></a>

## 场景图

### Node

官方参考见本节链接。

参考：[Cocos Node](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d3/d82/classcocos2d_1_1_node.html)、[Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html)、[Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html)。

#### addChild

规则 ID：`cocos2dx.node.add-child`。

目标：`Node.add_child(child)`。保留父子关系；GUI 可选 Control，玩法对象需分析合适类型。源重载、绘制顺序、命名、生命周期及 Godot 序列化所有权分别处理，不能只改方法名。

验证：`partial`。已有检查构建并重建目标子树，不证明重载、排序或生命周期等价。证据为场景图检查 validation.cocos2dx.scene-rebuild。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

运行时场景清单可能包含引擎创建的子节点，例如3.17.2参考宿主的默认相机。应按实际类型／源身份选择玩法节点，不假设第一个子节点就是游戏层；BlockGame原生检查使用显式类型保护。

#### removeFromParent / removeAllChildren

规则 ID：`cocos2dx.node.remove`。

目标配方：需要分离时 `remove_child(child)`，需销毁子树时再 `child.queue_free()`。分离与销毁是不同决定；不能把引用计数/autorelease 机械转为 free，须考虑延迟删除和回调。参见[所有权与转场](#ownership-and-transitions)。

验证：`partial`。子树替换可执行，分离对象生命及源清理/生命周期尚未对齐验证。证据为 validation.cocos2dx.scene-rebuild。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

#### setPosition / setAnchorPoint

规则 ID：`cocos2dx.node.position`。

目标依上下文使用 `Control.position`、尺寸和锚点，不存在通用坐标替换。检查源锚点、父变换、视口及目标节点类型，参见[坐标与锚点](#coordinates-and-anchors)；嵌套、旋转和缩放需另行推导。

坐标等价验证为 `unverified`，节点数量检查不足。证据边界为几何检查 validation.cocos2dx.display-geometry。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="instrumented-scene-selection-and-update-ownership"></a>

### 插桩场景选择与更新归属

Cocos2d-x 3.17.2 的 [Scene 初始化](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCScene.cpp)会添加默认 Camera 子节点，场景的第一个子节点不一定是玩法层。应保留明确的层引用，或根据已确认身份定位唯一目标；匹配缺失或不唯一时，在调用 handler 前失败。不能把任意子节点指针强转成游戏类。

受控采集宿主仍需正常建立场景生命周期与渲染器。如果手动按记录的 dt 调用玩法更新，应关闭该对象的自动调度更新，并记录 action/update/render 的顺序。为推进渲染及生命周期而调用 Director 时，不能额外推进玩法。磁带字段仅描述随机选择不等于实际注入；记录真实随机控制方式，或明确将比较限制在观测到的条件内。

## UI

### LayerColor

官方参考见本节链接。

参考：[Cocos LayerColor](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d1/de8/classcocos2d_1_1_layer_color.html)、[Godot ColorRect](https://docs.godotengine.org/en/4.6/classes/class_colorrect.html)、[Godot Color8](https://docs.godotengine.org/en/4.6/classes/class_@gdscript.html#class-gdscript-method-color8)。

#### create(Color4B, width, height)

规则 ID：`cocos2dx.layer.color-create`。

构建 ColorRect，设置 size、Color8 填充，并按选定布局定位。分别分析锚点、透明度传播、输入过滤及绘制顺序。色块只能复现实色填充，不代表所有 Layer 行为。

渲染几何/颜色等价为 `unverified`，证据边界为 validation.cocos2dx.display-geometry。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

### Label

官方参考见本节链接。

参考：[Cocos Label](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/db/de4/classcocos2d_1_1_label.html)、[Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html)、[Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html)。

#### createWithTTF / createWithSystemFont

规则 ID：`cocos2dx.label.create`。

构建 Label，赋文本及所需字体/主题设置，再配置文本框与对齐。显式处理字体文件、许可、回退、度量和基线。默认字体替换不证明视觉等价。

字体/布局等价为 `unverified`，证据边界为 validation.cocos2dx.label-layout。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

#### setString / setSystemFontSize / setTextColor

规则 ID：`cocos2dx.label.properties`。

按目标主题使用 `Label.text`、`add_theme_font_size_override`、`add_theme_color_override`。应用格式化和阈值逻辑独立保留；字号/颜色不能复现源字体渲染。

属性/渲染对应为 `unverified`，尚无独立文本内容、调色板或字号阈值断言。证据边界为 validation.cocos2dx.label-layout/validation.cocos2dx.tile-appearance。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="input"></a>

## 输入

### EventListenerTouchOneByOne and Touch

官方参考见本节链接。

参考：[Cocos listener](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d5/da2/classcocos2d_1_1_event_listener_touch_one_by_one.html)、[Cocos Touch](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d8/d2a/classcocos2d_1_1_touch.html)、[Godot Node input callbacks](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-input)、[InputEventScreenTouch](https://docs.godotengine.org/en/4.6/classes/class_inputeventscreentouch.html)、[BaseButton](https://docs.godotengine.org/en/4.6/classes/class_basebutton.html)。

#### onTouchBegan / onTouchEnded / getLocation

规则 ID：`cocos2dx.touch.events`。

按事件所有权选择 `_input`、`_unhandled_input` 或 GUI；通过 InputEventScreenTouch 的 `pressed`、`index`、`position` 处理按下/释放。显式转坐标；监听优先级、吞触摸、取消、多指及视口变换不由回调名替换解决。GUI 可用 Button.pressed，但 action mode 须符合按下/释放时机。

验证 `partial`。注入触摸/鼠标和部分滑动执行通过，多指、取消、硬件输入、任意变换及源分发等价尚未验证。证据 validation.cocos2dx.menu-activation/validation.cocos2dx.swipe-input。应用专属手势偏差属于验证工程，不属于本 API 合约。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="storage"></a>

## 存储

### UserDefault

官方声明和目标参考见本节链接；固定版本头文件是 API 页面后备。

参考：[Cocos 3.17.2 documented declaration](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCUserDefault.h)、[Godot ConfigFile](https://docs.godotengine.org/en/4.6/classes/class_configfile.html)。

#### getIntegerForKey / setIntegerForKey / flush

规则 ID：`cocos2dx.user.default-integer`。

配方：显式 `user://` 路径的 ConfigFile.load、`get_value(section, key, default)`、set_value 和 save，检查返回错误。定义 section、默认值、保存时机及失败处理。这产生目标持久化格式；原存档兼容/导入需另迁移。内存赋值不会自动保存。

仅目标整数保存/加载往返为 `verified-in-scope`。启动加载、原存档导入、I/O 失败恢复尚未验证。证据 validation.cocos2dx.best-score-save；精确断言及数值见验证记录。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="actions"></a>

## 动作

<a id="actioninterval"></a>

### ActionInterval

#### step(dt)

规则 ID：`cocos2dx.action.interval-step`。依据：官方源码及原生对照；验证 `verified-in-scope`，限于 3.17.2/4.6.3 的有限区间时钟。

源端首步以 epsilon 初始化经过时间，不累加该步 delta；后续按 float32 累加。可用 [CocosIntervalClock](../../src/anything_to_godot/runtime/cocos_interval_clock.gd) 保留此行为，插值、调度与完成回调仍由调用方负责。不要只检查最终位置。[规范和 24 条原生回归](../../specs/0033-cocos-interval-clock.zh-CN.md)包含零时长、变化 delta、完成边界及错误首步负对照；不扩大为完整动作系统支持。

参考：[Cocos 3.17.2 ActionInterval](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCActionInterval.cpp)、[Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html)。

<a id="transitions"></a>

## 转场

### TransitionFade

官方参考见本节链接。

参考：[Cocos TransitionFade](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d8/d60/classcocos2d_1_1_transition_fade.html)、[Godot Node.create_tween](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-create-tween)、[Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html)。

#### create(duration, scene, color)

规则 ID：`cocos2dx.transition.fade`。

配方：在显式内容/场景切换前后使用覆盖层及属性 tween，参见[所有权与转场](#ownership-and-transitions)。定义淡出/入阶段、时长、输入保护和切换时点；不自动复现源场景栈或生命周期顺序。

验证 `partial`：既有流程转场可完成，精确曲线、阶段时序及源生命周期尚未对齐。证据 validation.cocos2dx.scene-fade。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="utilities"></a>

## 工具

<a id="random-generation"></a>

### 随机数生成

固定版本宏声明和目标随机数参考见本节链接。

参考：[Cocos 3.17.2 ccMacros.h](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/ccMacros.h)、[Godot RandomNumberGenerator](https://docs.godotengine.org/en/4.6/classes/class_randomnumbergenerator.html)。

#### CCRANDOM_0_1

规则 ID：`cocos2dx.random.float`。

候选：`RandomNumberGenerator.randf()`；有界整数可使用明确核对边界的 randi_range。按上下文分析端点、分布、种子和调用顺序。不保证跨引擎相同随机流，也不在未记录行为变化时替换递归选择算法。

验证 `partial`：已有生成数量和满盘终止检查，不覆盖统计分布、端点等价或源随机流。证据 validation.cocos2dx.tile-spawn。

参考：[验证台账](../validation/cocos2dx-2048.zh-CN.md#verification-ledger)。

<a id="migration-recipes"></a>

## 渲染图元

### DrawNode

官方源码：[3.17.2声明](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCDrawNode.h)、[实现](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCDrawNode.cpp)、[颜色转换](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/ccTypes.cpp)；目标 [CanvasItem.draw_rect](https://docs.godotengine.org/en/4.6/classes/class_canvasitem.html#class-canvasitem-method-draw-rect)。

#### create、drawRect 与 drawSolidRect

ID：`cocos2dx.drawnode.rect-defaults`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限定3.17.2桌面无变换几何与参考调色板，目标Godot4.6.3。

先读默认值：DrawNode创建默认线宽2，矩形轮廓加入线条队列。分别保留填充／轮廓及绘制顺序。在该固定视口和左下角坐标条件下，以 `(x, H-y-height)` 绘制同尺寸目标矩形，线宽2。源Color4F归一化值经过字节转换，0.5成为127；构造Color8前匹配该量化。其他通道还须匹配源float32算术，不能由这项检查推断字体、混合或任意变换节点等价。

3.17.2 中矩形填充进入三角形缓冲，轮廓进入线条缓冲；`DrawNode::draw` 在单节点内先提交填充、后提交线条，与插入顺序无关。此分组和场景节点顺序分别保留。源轮廓由四条线段组成，Godot 正线宽轮廓使用四点图元；几何、颜色和线宽一致不证明端点/拐角覆盖完全相同。先核对状态与分批，再诊断稀疏残差，保留精确像素失败结果，单独评估接受理由。该配方由 agent 实现，不是自动 DrawNode 转换器。

## 键盘事件生命周期

### EventListenerKeyboard

ID：`cocos2dx.input.key-repeat`。依据：`official-definition`，受控引擎分发与目标浏览器输入的 `runtime-observed`。验证：`partial`。

[3.17.2桌面回调](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/desktop/CCGLViewImpl-desktop.cpp)过滤GLFW_REPEAT，分发按下／释放。相应Godot适配应忽略 [InputEventKey.echo](https://docs.godotengine.org/en/4.6/classes/class_inputeventkey.html#class-inputeventkey-property-echo)。仅按下时移动的回调不等于按住持续移动；快落布尔量在按下时置位、释放时清除，应跨帧保留。参考检查覆盖原生事件分发、目标按住下键／释放及之后的稳定状态；源OS真实事件、其他平台与失焦清理仍未验证。

## 迁移配方

<a id="coordinates-and-anchors"></a>

### 坐标与锚点

固定父高 H、无变换、左下角定位的矩形，目标左上角可能为 `Vector2(x, H - y - height)`。前提是源锚点和目标布局假设匹配。居中文字需自身文本框与对齐，不能机械用同公式。视口及嵌套变换另行分析。

<a id="ownership-and-transitions"></a>

### 所有权与转场

逐对象决定保留、分离还是销毁。在覆盖层下重建内容时，把覆盖层置于被替换子树之外，防止重叠转场。这些决定组合多个 API，属于配方而非一对一替换行。

### 调用处的粒子配置

转换后的 plist 只是初始配置。在玩法中实例化前，追踪活动创建调用和随后的 setter：容量、纹理、位置和父节点所有权都可能覆盖文件配置。Cocos2d-x 3.16 的 `ParticleSystemQuad::setTotalParticles` 还会把发射速率重设为容量除以生命周期，并重置系统；只改变可见粒子上限会得到不同效果。保留生成基线，把具体用法的覆盖配置保存为可编辑资源。

移动发射器需要检查父节点移动前后出生的粒子及其世界坐标，还要检查初始飞行等待期间的发射，以及所属飞行结束时的销毁。粒子数值、生命周期和渲染帧分别提供证据。短动画截图应在取帧前后读取状态，确认画面仍处于目标阶段；截图工具可能等待布局稳定，实际画面晚于对应的状态快照。

### MotionStreak 辅助模块

粒子运行时目录还提供 `motion_streak.gd`（`CocosMotionStreak`），实现 Cocos2d-x 3.16 fast-mode 的采样、采样点衰减、带状网格和 UV。给 Node2D 挂载该脚本，设置源纹理、衰减时间、最小线段和宽度，每帧调用 `step(delta, point)`；point 使用辅助节点局部的 Godot Y 向下坐标，若传入父级局部点，应让辅助节点位于父级原点。模块不自行调度，也不决定显示、隐藏或销毁时机；这些逻辑应按源所有者保留，包括隐藏期间是否继续更新。

`minimum_segment = -1` 按源哨兵值使用 `stroke / 5`。普通 PNG 使用 `source_png_premultiplied = true`：模块在过滤前按源整数公式预乘并缓存纹理，仍保留普通 alpha 混合。若源 PNG 加载器关闭预乘，或目标纹理已经预乘，设为 `false`。可选原生测试覆盖哨兵值、全部 65,536 组颜色通道／透明度组合和关闭预乘；这些字节检查不证明游戏渲染等价。

验证范围为局部：12 组源函数用例以 30／60／120 Hz 对照 1,680 帧、417,692 个状态值，源容量固定按 60 Hz 计算；观测数值误差小于 .000001，字节透明度完全一致。这不保证原生像素、任意父级变换、其他调度顺序或其他源版本等价。转换器会分发模块，但不会自动翻译 C++ 的 MotionStreak 调用。分发时保留 `MOTION-STREAK-NOTICE.txt`。

初始化算术也需保留：fade 为 `.4f`，Director 用 float 保存间隔 `1.0f/60`，倒数先经 float 运算再提升为 double，容量截断后为 25 个点；直接计算十进制 `.4*60+2` 会得到 26，改变采样点保留和 UV。模块保留这一间隔舍入，更新频率与配置的源频率是两个独立输入。

<a id="validation-evidence"></a>

## 验证证据

[验证工程记录](../validation/cocos2dx-2048.zh-CN.md)提供固定源、目标实现、应用行为、原 validation.cocos2dx.* 追踪 ID、复现步骤及详细证据台账。验证工程仅支持限定结论，不定义 API 层级，也不证明整个引擎受支持。
