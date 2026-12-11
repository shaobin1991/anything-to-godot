<a id="layaair-api-and-behavior-mappings"></a>

# LayaAir API 与行为映射

[English](layaair.md) | 简体中文

旧版 1.7.19.1beta .ui 工程使用[独立格式适配层](../laya-legacy-ui.zh-CN.md)复用静态生成器，不扩大下方 3.x API 的验证声明。版本特定的规范化／切片取整分别处理；两种格式都需先解析皮肤／帧尺寸，再计算锚点偏移。

范围：LayaAir 官方源码提交 `cee668349119fd9a94e707c8c12152e84d520da7`，其 package 声明版本为 `3.4.1`；目标 Godot 4.6.3。这些规则指导 agent 编写适配，已有[离线检查和限定静态草稿工具](../laya-inspection.zh-CN.md)，尚无通用 TypeScript 玩法转换器，其他版本需要单独验证。 本页分版本条目还覆盖明确限定的 LayaAir 3.1.4 UI／时序。

<a id="application-and-timing"></a>

## 应用与时间

<a id="layainit--asynchronous-initialization"></a>

### Laya.init：异步初始化

ID：`layaair.app.init`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限参考示例初始化。

等待 [Laya.init](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/Laya.ts) 完成，再创建依赖引擎的显示对象。初始化映射到场景构建与 [_ready](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-ready)，异步资源依赖单独保留。这是生命周期配方，不保证所有 Laya 初始化回调都与 Godot 回调顺序相同。

<a id="timerframeloop-and-timerloop--frames-milliseconds-and-missed-intervals"></a>

### Timer.frameLoop 与 Timer.loop：帧、毫秒和错过的间隔

ID：`layaair.timer.frame-ms`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限 scale 为 1、`frameLoop(1)` 及默认补帧行为的 `loop(3000)`。

固定版本的 [Timer](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/utils/Timer.ts) 区分帧数与毫秒。原版按帧计算位移时，Godot 每次 [_process](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-process) 更新一次；额外乘 delta 会改变行为。原版的帧率依赖也要保留。

时间回调需将 Godot delta 的秒转换为毫秒。原版默认重复定时器在延迟帧后执行一次并推进截止时间，不一定补跑每个错过的间隔。动画更新与食物生成同时到期时，保留注册顺序。原生 [Timer](https://docs.godotengine.org/en/4.6/classes/class_timer.html) 只能在核对截止时间、补帧和回调阶段后作为替代。非单位 scale、暂停恢复及 `jumpFrame=true` 未在本次验证范围内。

<a id="display-and-transforms"></a>

## 显示与变换

<a id="sprite-position-rotation-and-graphics--local-geometry"></a>

### Sprite 位置、旋转和 graphics：局部几何

ID：`layaair.sprite.transform-2d`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限示例无缩放、无斜切的几何。

源 [Sprite](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Sprite.ts) 的旋转以度保存。[Node2D](https://docs.godotengine.org/en/4.6/classes/class_node2d.html) 可用 `rotation_degrees`，绘制变换则用弧度。保留示例的局部像素坐标、X 向右、Y 向下。绘制偏移与声明宽高分别处理：逻辑尺寸不一定等于实际绘制范围。轴心、斜切、缩放和舞台适配模式需要补充映射。

<a id="nodeaddchildat-and-noderemovechild--parent-and-order"></a>

### Node.addChildAt 与 Node.removeChild：父节点和顺序

ID：`layaair.node.parent-order`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限头部插入、绘制顺序及错误父节点移除。

[Node.addChildAt](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Node.ts) 可映射为 [Node.add_child 与 move_child](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-move-child)，同时核对实际绘制顺序和 Z 设置。固定版本中，对非父节点调用 `removeChild` 不会移除该子节点。应先检查父节点来保留这一结果，不能无条件释放对象。移除、脱离和销毁是不同操作。

<a id="interaction-and-numeric-state"></a>

## 交互与数值状态

<a id="spritehittestpoint--global-point-and-half-open-local-rectangle"></a>

### Sprite.hitTestPoint：全局点与半开局部矩形

ID：`layaair.hittest.half-open`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限无位移父容器及轴对齐、显式设定大小的食物精灵。

[Sprite.hitTestPoint](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Sprite.ts) 先将全局点转为局部坐标，固定版本的 [Rectangle.contains](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/maths/Rectangle.ts) 包含左上边界，排除右下边界。Godot [Rect2.has_point](https://docs.godotengine.org/en/4.6/classes/class_rect2.html#class-rect2-method-has-point) 使用相同边界约定。先转换坐标，再检测。自定义命中区、嵌套变换父节点和绘制边界需要额外验证。

<a id="accelerator-change--device-values-versus-desktop-simulation"></a>

### 鼠标事件：事件坐标与画布变换

ID: `layaair.input.event-coordinates`。依据：`official-definition` 与 `runtime-observed`。验证：`verified-in-scope`，覆盖参考工程的鼠标／菜单路径及带平移缩放的画布检查。

适配源鼠标回调时保留事件所对应的舞台坐标。Godot [InputEventMouse.position](https://docs.godotengine.org/en/4.6/classes/class_inputeventmouse.html#class-inputeventmouse-property-position) 在 `_input`／`_unhandled_input` 中相对于视口，在 `_gui_input` 中相对于 Control 局部。接收者与待测精灵位于同一画布时，先以 `get_canvas_transform().affine_inverse() * event.position` 映射视口点，再用精灵的局部变换做边界判断。事件驱动的光标应缓存移动／按钮事件坐标。处理注入事件时轮询物理桌面光标可能得到另一个位置；鼠标注入不会移动桌面光标。其他 CanvasLayer 或 SubViewport 要使用各自变换；捕获鼠标模式则需要相对位移，见[鼠标坐标](https://docs.godotengine.org/en/4.6/tutorials/inputs/mouse_and_input_coordinates.html)。[原生回归](../../tests/engine/validate_mouse_event_coordinates.gd) 会拒绝直接把视口点当画布点；操作系统设备验收另行进行。

### CLICK — 松开触发与拖动取消

ID：`layaair.click.phase-cancel`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限固定 3.1.4 参考工程的稳定菜单控件及不缩放舞台。

[InputManager 3.1.4](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/events/InputManager.ts) 在按下时派发 `MOUSE_DOWN`，松开后才派发 `CLICK`。它先把舞台坐标取整；任一轴的位移一旦超过 `clickTestThreshold`（默认 10）便取消点击，移回原位也不会恢复。单纯按住既不触发点击，也没有超时取消。原按下目标仍有效时可以收到点击；强制要求松开目标相同会改变行为。即时命中与菜单点击必须分别处理。

可选[跟踪器](../../src/anything_to_godot/runtime/laya_click.gd) 接受舞台坐标和控件标识。传入每次移动与松开，使用源端阈值，在场景或控件变化时重置标识。[原生检查](../../tests/engine/validate_laya_click.gd) 覆盖松开、取消、阈值与重置；参考对照还覆盖菜单保持、移出再返回后的取消、松开激活和地鼠即时命中。该辅助实现不包含事件冒泡、祖先回退、双击、多点触控或任意缩放，这些需要另行适配和验证。Godot [BaseButton.action_mode](https://docs.godotengine.org/en/4.6/classes/class_basebutton.html#class-basebutton-property-action-mode) 可选择按下或松开激活，但这一设置本身不能证明上述拖动及目标选择语义一致。

### Accelerator CHANGE：设备值与桌面模拟

ID：`layaair.input.acceleration`。依据：`official-definition`，受控事件值有 `runtime-observed`。验证：`partial`。

示例订阅 [Accelerator](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/device/motion/Accelerator.ts)，读取包含重力的加速度。Godot [Input.get_accelerometer](https://docs.godotengine.org/en/4.6/classes/class_input.html#class-input-method-get-accelerometer) 是设备端候选接口，尚非已验证替代：平台支持、权限、单位和方向都需对齐。桌面方向键可以显式模拟这些值；模拟遥测不证明真实传感器等价。

<a id="typescript-number--avoid-premature-float32-state"></a>

### TypeScript number：避免过早变成 float32 状态

ID：`layaair.number.state`。依据：`document-derived`、`runtime-observed`。验证：`verified-in-scope`，限参考示例的三角函数跟随链。

适配 JavaScript/TypeScript 计算时，保留双精度标量状态。Godot [float](https://docs.godotengine.org/en/4.6/classes/class_float.html) 为 64 位，标准构建的 [Vector2](https://docs.godotengine.org/en/4.6/classes/class_vector2.html) 分量为 32 位。中间玩法状态过早转为 Vector2 会引入额外舍入；严格数值对照时，可以到绘制边界再转换为向量。先保留原版计算顺序，再判断数值差异能否接受。

<a id="validation-and-remaining-scope"></a>

## 验证与剩余范围

[官方贪吃蛇参考记录](../validation/laya-snake.zh-CN.md)说明固定输入、轨迹对照、错误对照和初始画面容差。这些规则可在前提满足时复用；参考工程保留在外部，由 agent 编写适配。静态场景／UI 草稿见[工具说明](../laya-inspection.zh-CN.md)，独立适配和检查见[多场景参考](../validation/laya-hitmole.zh-CN.md)。通用资源加载、物理及任意 TypeScript 玩法仍未实现自动转换。

## 分版本的 UI 与调度

### Clip —— 帧尺寸与补白

ID：`layaair.clip.version-grid`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，覆盖 3.1.4 按列切帧，以及 3.4.1 的静态夹具输出。

[3.1.4 Clip](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/ui/Clip.ts) 对按数量切分的帧尺寸向上取整；[3.4.1 Clip](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/ui/Clip.ts) 向下取整，并区分 `clipBySize`。178 像素图集分成十列时，旧版每帧逻辑宽度为 18，包括尾帧的两个透明像素。可用 [AtlasTexture.margin](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html#class-atlastexture-property-margin) 保留补白。直接向下取整会改变数字位置和缩放。草稿工具拒绝未支持的初始索引和未知版本的不均匀网格；完整 Clip 播放仍须适配。

### Timer.pause 与 Tween —— 两套时钟

ID：`layaair.timer.tween-pause`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，限定 3.1.4、时间缩放 1 及参考工程的 back 缓动地鼠动作。

[Timer](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/utils/Timer.ts) 暂停回调时间，[Tween](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/utils/Tween.ts) 却从 Browser.now 计算经过时间。暂停全局 Timer 后回调停止，恢复时缓动姿态可能直接跨过暂停的墙钟时长。应分别维护回调截止时间与缓动经过时间。单个暂停的 Godot Timer 或 Tween 不能直接证明等价。受控时钟检查覆盖上升、停留、下降和暂停恢复；任意缓动、时间缩放及平台调度仍未验证。

### 场景导出变量 —— 重名绑定

ID：`layaair.scene.exported-binding`。依据：`source-inspection`、`runtime-observed`。验证：`verified-in-scope`，限定固定 3.1.4 参考层级。

连接 `_$var` 前先核对 [HierarchyParser](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/loaders/HierarchyParser.ts) 和实际场景实例。参考工程导出两个 `GameOver` 节点，运行时绑定后出现的 Image，而非第一个 Box。应保留全部源 ID 并诊断重名。草稿不自动选择最终绑定；其他解析顺序和 prefab 覆盖不在该观察的验收范围。

### Stage 不缩放 —— 设计画布与网页留白

ID：`layaair.stage.noscale-center`。依据：`official-definition`、`runtime-observed`。验证：`verified-in-scope`，覆盖参考工程在 800 × 600 和 1000 × 800 浏览器中的居中 800 × 600 舞台。

[Stage](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/display/Stage.ts) 区分缩放与对齐模式。该配置应保留居中的 800 × 600 画布、不拉伸，并保留网页白色外侧区域。Godot Web 除工程 stretch 设置外还须配置画布 resize policy 与 CSS；仅调整场景仍可能拉伸导出画布。其他缩放模式、小视口和移动端方向须另行验收。
