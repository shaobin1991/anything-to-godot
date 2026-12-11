<a id="cross-cutting-migration-checks"></a>

# 跨模块迁移检查

[English](cross-cutting.md) | 简体中文

这些事项补充[基础映射](foundations.zh-CN.md)，是审阅与验收要求，不代表新增转换器或运行验证。按源工程实际使用选择，确定 API/版本，再用[模板](RULE_TEMPLATE.zh-CN.md)补规范条目。不适用项简述原因，未测行为明确保留。

<a id="recovering-an-executable-source-baseline"></a>

## 恢复可执行的原版基线

<a id="apparent-problems-and-source-fidelity"></a>

### 核对异常与忠实移植

发现疑似问题，先核对固定版本的原版源码及实际生效的场景、输入配置；原版能运行时，使用相同输入对照。将结果分为“原版已有”“移植引入”“尚未确认”，在迁移记录保留复现输入、两端表现及证据边界。仅检查源码不能写成已经观察过原版运行。

原版已有的行为应保留，记录影响及可选修正，交给用户决定；未经明确要求，不改变原版规则、操作或效果。移植引入的差异应修复并重新对照。尚未确认的行为保持不变，继续收集证据。验收时分别列明保留的原版问题、用户同意的差异及未确认项。

旧编辑器不可用时，先检查工程是否自带运行时和浏览器入口。保留原始脚本函数体进行编译，将宿主、依赖版本及重建代码放在外部。需要重建场景时，先还原序列化组件引用、预制体元数据、节点尺寸、相机配置及事件绑定，再说明哪些原版行为实际运行过。固定引擎标签／commit 和二进制摘要，不能只信可能过时的内部版本字符串。重建宿主与编辑器正式导出分别标记。

原生玩法可以将未改写的源码函数与明确的世界／渲染替身编译，作为限定范围的规则对照程序。区分真正执行的引擎操作与替身；这不能证明原生渲染、物理、生命周期顺序或完整引擎运行。蓝图默认值、预制体覆盖及关卡中 Actor 变换可能覆盖 C++ 或脚本构造函数，选择目标参数前检查这些资产。

受控状态转移与真实浏览器输入分别检查。保留按帧还是按时间移动、首次 tick、严格／包含边界、计时超出部分是否丢弃、按键重复、随机调用顺序及源服务占位符。直接调用处理函数不能证明真实计时调度，浏览器点击也不能覆盖全部规则边界。明确记录已知源错误及有意修正，不应从验收中忽略所有控制台或网络错误。

<a id="editable-presentation-from-native-data"></a>

## 从原生数据生成可编辑表现

区分 Sprite 逻辑尺寸、源帧矩形及纹理像素尺寸，明确处理拉伸和裁剪。只复制节点缩放可能让背景变小，碰撞与输入测试却仍然通过。生成资源后检查非中心锚点、嵌套子节点插入顺序及组合 UI。先在干净目标中导入新字体资源，再于运行时加载；导出游戏也要检查，不能只依赖已经导入过资源的编辑器缓存。

不支持的旧骨骼格式可以使用有边界的原生运行时采样：以明确采样率捕获所需动作／皮肤组合，保留变换后的顶点、UV、索引、透明度、绘制顺序及碰撞边界。遇到未知绘制指令应失败；保存图集与采样文件摘要，使用可编辑的 Godot 场景／资源代码渲染。排队的 Canvas 绘制指令使用期间保留网格资源。采样不会自动支持任意新皮肤、程序约束、事件时间线或插值，需说明覆盖组合和差异。用于生成验证数据不代表可以再分发源引擎。

[六引擎参考案例记录](../validation/showcase-expansion.zh-CN.md)说明具体应用及边界。这些方法指导 agent 适配，不代表新增通用脚本、蓝图或骨骼动画转换器。

<a id="target-build-and-native-dependencies"></a>

## 目标构建与原生依赖

比较行为前，记录编辑器和运行器的准确版本、二进制哈希、构建功能、所选物理后端及原生依赖版本。Godot 的[构建选项](https://docs.godotengine.org/en/4.6/engine_details/development/compiling/optimizing_for_size.html)可以独立于项目设置移除模块；`--headless` 只选择运行方式，不能恢复缺失模块。先用功能完整的构建验证，再优化面向具体项目的导出模板。

使用预期的编辑器重新导入隔离副本，加载项目实际使用的资源格式。导入退出成功或节点类已注册，都不足以证明贴图、字体或物理可用。对于 [GDExtension](https://docs.godotengine.org/en/4.6/tutorials/scripting/cpp/gdextension_cpp_example.html)，记录绑定/API 的目标版本与二进制来源；最低版本声明不等于具体项目已通过验收。执行游戏实际使用的原生操作，缺少必需虚方法或资源加载报错时判为失败。基准引擎与替代引擎的结果分别记录；验证期间二进制发生变化时，本轮结果作废。

最小检查：导入并加载代表性资源，实例化实际原生依赖；需要物理时运行最小碰撞/行为检查，并与同一份源工程轨迹对照。关闭场景处理的静态预览不能验证游戏初始化或模拟。

<a id="audio"></a>

## 音频

清点音乐、单次/空间音效、混音组、增益单位、循环、中断、暂停和完成回调。保留重叠播放及跨场景所有权。[AudioStreamPlayer](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayer.html) 无空间定位，2D/3D 版本用于空间音频。自然完成信号不证明 stop/移除所有者时具有相同行为。

最小检查：开始/停止/重播、同时两音效、循环边界、静音/音量、退出场景、后台恢复，记录播放事件并检查实际设备声音。资源有效或 headless 通过不证明声音与同步正确。

`AUDIO-STOP-CLEANUP` — 依据：[AudioStreamPlayer.stop](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayer.html#class-audiostreamplayer-method-stop) 与 [Godot 4.6.3 AudioServer 实现](https://github.com/godotengine/godot/blob/4.6.3-stable/servers/audio/audio_server.cpp)；检查设计：实现推导，不代表通用源/目标生命周期等价。停止播放可将资源清理推迟到调用返回之后。快速固定步长测试可能在这些工作完成前退出；几个模拟帧或固定休眠不足以证明资源释放。停止播放并移除所有者后，对私有播放实例和流资源使用弱引用，在有界墙钟期限内让主循环继续处理并等待释放。等待期间不保留临时强引用，也不要求共享或缓存资源消失。源码工作区的检查可使用 [resource_release.gd](../../tests/engine/resource_release.gd)。包含保留强引用导致超时的负对照，以及释放引用后的正对照；保留实际退出警告。资源清理不证明硬件音频延迟或声音等价。

<a id="application-lifecycle-and-device-adaptation"></a>

`AUDIO-MIXER-ROUTE` — 依据：[Unity 2021.3 AudioMixer](https://docs.unity3d.com/2021.3/Documentation/Manual/AudioMixer.html) 与 [Godot 4.6 音频总线](https://docs.godotengine.org/en/4.6/tutorials/audio/audio_buses.html)；映射：文档推导，通用转换尚未经运行验证。沿各 AudioSource 的输出组核对父组、效果顺序、bypass/mute 状态及当前快照。复制音频片段并保留源音量，不代表保留 Mixer 输出。应解析实际生效的参数，包括快照中省略的版本默认值：Unity 2021.3 [SFX Reverb](https://docs.unity3d.com/2021.3/Documentation/Manual/class-AudioReverbEffect.html) 的电平控制使用 mB，Room 默认值为 -10000 mB（-100 dB）。仅有效果节点不能证明存在可听的湿声贡献。检查 [Mixer 休眠机制](https://docs.unity3d.com/2021.3/Documentation/Manual/AudioMixerInspectors.html)，分别验证首次、保持活跃、重新触发和休眠恢复后的播放。记录参数单位及未映射效果，同名滤波器或混响不等于已经验证的系数映射。共享总线 DSP 可在声部重新播放后保留尾音，因此烘焙单次处理结果不自动等价于重复调用 Play。应经过实际效果链验证单次及重复播放，包含静音/延迟对照；已知未静音的阳性对照本应产生非零输出时，渲染接口返回成功但输出全零，不能作为有效证据；另保留有意静音的对照。

`AUDIO-IMPORTED-CLIP` — 依据：[Unity 2021.3 Audio Clip 导入设置](https://docs.unity3d.com/2021.3/Documentation/Manual/class-AudioClip.html)；映射：文档推导，通用转换尚未经运行验证。复制源音频文件前，记录实际使用的平台覆盖、压缩、质量、采样率转换、声道转换与归一化设置。运行时导入的音频片段可能与原始文件不同。也要核对目标导入设置：[Godot 4.6.3 WAV 导入器的默认设置](https://github.com/godotengine/godot/blob/4.6.3-stable/editor/import/resource_importer_wav.cpp#L70-L82) 选择 QOA 压缩。无压缩诊断对照应显式使用 PCM，并记录实际加载的流格式；文件扩展名或采样率相同，不代表解码后的采样相同。对照时分开检查解码后的采样、重采样/声道增益和混音输出；调整混音器不能证明前序差异来自哪个阶段。保留采集的采样率、声道数、起始采样对齐与阳性/静音对照。应对齐并记录两端实际混音采样率，不能只看片段采样率；在集成工程内检查 Godot AudioServer.get_mix_rate()，最小验证工程的默认值可能不同。用于迁移的解码资产仍受原资产许可证约束。

`AUDIO-VOICE-RESTART` — 依据：[Godot 4.6.3 播放器实现](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/audio/audio_stream_player_internal.cpp) 与 [AudioStreamPlayback](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayback.html)；映射：文档推导，不是通用运行时适配器。应区分重启正在使用的 playback 与创建替代声部。该固定版本的播放器每次调用 `AudioStreamPlayer.play()` 都创建 playback；设置 stream 会停止当前播放，即使赋入同一资源。对照重触发边界处重叠的采样，不只比较事件次数。复用原生 PCM playback 需要明确生命周期、采样率/音高/声道约束及[音频驱动同步](https://docs.godotengine.org/en/4.6/classes/class_audioserver.html#class-audioserver-method-lock)。缓存的音频资源保持不可变；需要改变声部数据时使用独立资源。保留硬重启行为时，应加入普通声部替换方式的错误对照。

## 应用生命周期与设备适配

将失焦、后台/挂起/恢复、时间缩放、中断和退出与切场景分开。按需要包含 resize、方向、DPI 和安全区。定义哪些时钟、动画、声音、请求继续/暂停/取消；源没有补跑时不把挂起墙钟全部灌入模拟。

最小检查：玩法及存读档期间挂起、两次恢复、失焦和重启；确认无卡键、重复初始化或意外补跑。移动端需真机证据。

<a id="events-asynchronous-work-and-threads"></a>

## 事件、异步与线程

记录顺序、同步/重入或延迟交付、监听寿命、取消、重复投递及销毁后完成。对象池用激活身份阻止旧回调影响新激活。保留源线程边界，Godot [线程安全说明](https://docs.godotengine.org/en/4.6/tutorials/performance/thread_safe_apis.html) 不允许任意工作线程改活动 SceneTree。

检查退出前/后完成、取消后晚到、断开监听、池复用和依赖回调。仅将已证明安全的工作移到后台；异步加载不证明消费者线程安全。

<a id="data-semantics-serialization-and-reference-identity"></a>

## 数据语义、序列化与身份

检查除法/余数、溢出、精度、舍入、真假值、null/缺失、遍历顺序、编码、枚举与时间单位。对象身份和共享引用独立于值相等。实例化前解析 ID、prefab 覆盖和依赖，必要引用未解析时显式失败。

检查数值边界、默认字段、Unicode、共享资源、多 prefab 实例和重载。通信/存档格式另有兼容声明。

GDScript 的 [float](https://docs.godotengine.org/en/4.6/classes/class_float.html) 是 binary64，写 `float(...)` 不等于 C++ binary32 字段存储。分别核对源参数、累积字段、中间表达式、阈值类型及编译假设。舍入影响事件边界时，在交付运行代码或随附适配器中保留所需语义，测试使用相同路径。[PackedFloat32Array](https://docs.godotengine.org/en/4.6/classes/class_packedfloat32array.html) 可显式转换为 binary32；Vector2 精度取决于引擎构建。只在输入处转换，不能保留源累积字段每次写入时的舍入。通用源浮点模拟仍需逐规则推导，不代表工具自动覆盖。

<a id="reproducible-behavior-and-validation"></a>

## 可复现行为与验证

记录输入时序、步长、随机输入、墙钟依赖与检查点。同一个种子不保证跨引擎同随机流；[Godot RNG](https://docs.godotengine.org/en/4.6/classes/class_randomnumbergenerator.html) 的算法属于实现细节。精确回放用决策带、注入均匀值或另行规定的兼容 RNG，诊断控制与正式玩法分开。

重复轨迹、另一相关帧率及能被比较器拒绝的负对照；逻辑、图像、声音和性能证据分开。容差需理由，不能靠放宽掩盖回归；确定性测试不证明任意游玩等价。

边界敏感计时先检查数值传输。[Burst 回归](../../specs/0022-creator-particle-bursts.zh-CN.md) 使用版本限定的精确 Float64 传输，十进制转换曾改变事件归属。时钟近似相等不足以证明事件集合一致。

回放输入必须独立于目标观测。按声明的表示转换投递记录的步长、操作和随机决策，并记录实际投递值。不能用“期望时钟减去目标当前累积值”反算替代步长，也不能用期望输出引导运行状态。在独立副本中故意改坏目标实现时，输入日志应保持不变，行为比较应能检出错误。从像素推导状态/随机选择的对齐夹具，只证明声明的显示用例，不证明独立记录的随机流或不可见游戏状态。

<a id="import-custom-rendering-and-export"></a>

## 导入、自定义渲染与导出

范围包含滤波/压缩、色彩空间、alpha、pass、深度/剔除、uniform 和动画导入。能匹配时优先原生渲染，自定义 shader/未知效果做限定适配或明确缺口。复制图片不证明导入结果一致。

测试真正导出应用的资源包含、动态路径、大小写、可写目录、权限和干净环境首启。[Godot 导出流程](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_projects.html) 需要平台 preset/工具。编辑器启动不等于可分发构建验证。签名凭据外置，注明未测平台。

<a id="external-libraries-and-platform-services"></a>

对于原生扩展，应根据 [GDExtension 配置](https://docs.godotengine.org/en/4.6/tutorials/scripting/gdextension/gdextension_file.html)核对所选平台、架构对应的库及依赖 DLL。用摘要绑定交付二进制与许可声明，在实际模板中运行行为检查，并在独立副本中移走必需库作为负对照。仅凭进程退出码不能判定成功：还要检查扩展加载诊断并要求新生成的行为记录。包含验证入口的 Debug/Release 回放，与不含验证资源的正式交付包首启，须分开记录；它们均不证明画面、实际音频或硬件输入一致。

## 外部库与平台服务

清点渲染/动画/导航库及广告、支付、统计、登录和平台 SDK。记录精确版本、平台、接口及代码/资产许可。服务先预留接口与显式 stub/mock，真实接入延后。按是否影响玩法保留门槛和回调；适用时用[激励视频壳](../platform-services.zh-CN.md)。核心游戏库不能用空 stub 验收，优先匹配 Godot 能力并记录缺口。

检查依赖不可用、显式模拟成功/失败/取消、所有者退出和重复初始化。日志报告指出未实现真实服务，模拟成功携带 mock 来源；它只证明本地分支。初始化不能静默禁用核心玩法。

<a id="extension-scope"></a>

## 扩展范围

工程实际使用时再加入 tilemap、导航、骨骼动画、shader 族或脚本桥。选择实现前记录缺失能力；缺少基础条目表示未知，不代表源功能不必要。
