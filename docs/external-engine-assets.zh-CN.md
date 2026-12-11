<a id="external-unity-and-unreal-asset-tools"></a>

# 外部 Unity 与 Unreal 资产工具

[English](external-engine-assets.md) | 简体中文

角色导入后，先运行[序列化角色验证](character-validation.zh-CN.md)，再进行姿态与变形验收。

源码发行包中的 `scripts/import_engine_assets.py` 在隔离 Godot 工程内调用外部工具。第三方代码随许可复制到生成目标，不内嵌进 anything-to-godot。指定 --tool-root 使用已有副本；否则从外部托管缓存复用或下载固定转换器。编辑器和 SDK 不自动安装。

此工作流通过外部转换器导入场景资产，并提供源到目标的诊断。Unity C# 与 Unreal 蓝图/C++ 玩法由 agent 依据源码上下文和迁移规则适配。资产辅助工具作为独立脚本随源码发行。转换器原始声明和分发边界见[第三方声明](../THIRD_PARTY_NOTICES.zh-CN.md)。

<a id="dependencies-and-input"></a>

## 依赖与输入

| 后端 | 所需外部工具 | 输入 |
|---|---|---|
| `unity-unidot` | [Unidot](https://github.com/V-Sekai/unidot_importer/tree/9719eaa2c5ac10c6444800913a06f28934f4dc34)，MIT | 已序列化的 Unity Assets 目录，包含场景或 prefab 及其元数据 |
| `unreal-layout` | [UnrealToGodot](https://github.com/vortechU/UnrealToGodot/tree/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b)，MIT | 完整 schema-v2 包：layout.json、含 glTF 依赖的 models/，以及被引用时所需的 textures/ |

有界验证基线为 Unity 2021.3.45f2 或 Unreal 5.6.1、上述固定工具和 Godot 4.6.3 Compatibility。Unreal 工具上游声明的测试范围是更新的引擎版本；这里的基线只证明所列小输入检查，不代表任意工程兼容。外部工具会在 Godot 或源编辑器内执行代码，应使用可信来源。

资产导入需要 Godot 编辑器构建。辅助工具会先检查可执行文件公布的 `--headless`、`--editor` 和 `--import` 参数；不具备这些能力的导出模板会在启动导入前被拒绝。

<a id="managed-dependencies"></a>

## 托管依赖

托管流程使用 scripts/engine_tools.json 中的准确 commit 及归档/文件树/许可 SHA-256，不追随 latest 分支。Windows 默认存放于 LOCALAPPDATA/anything-to-godot/engine-tools，其他平台使用 XDG_CACHE_HOME/anything-to-godot/engine-tools，缺少环境变量时回退至 ~/.cache/anything-to-godot/engine-tools。可用 --cache 指定独立空目录或已自有目录。

```sh
python scripts/engine_tools.py doctor --backend unity-unidot --cache /work/cache/engine-tools
python scripts/engine_tools.py setup --backend unity-unidot --cache /work/cache/engine-tools
python scripts/engine_tools.py setup --backend unreal-layout --cache /work/cache/engine-tools
```

doctor 只读检查文件、许可和来源，报告 ready、missing 或 modified；不下载、不执行引擎，也不证明原生兼容。setup 从记录的 HTTPS GitHub 归档获取缺失版本、校验并保留原始声明，只交付完整缓存项。已修改缓存报错而不替换；获取中转内容会清理，工具留在外部缓存。不包含源编辑器可执行文件、激活或许可权益。

导入时不指定 --tool-root，会自动使用相同获取流程。--offline 禁止下载并要求已有已验证缓存；显式 --tool-root 优先使用且绝不下载，有意使用的自定义变体保留随附许可和记录的哈希。更新固定版本前，应审核上游代码、声明和兼容性，再修改清单。

<a id="import-unity-assets"></a>

## 导入 Unity 资产

使用由 Unity 生成并保存的源快照；正式迁移不要手写近似 Unity 序列化数据。原生批处理准备遵循 [Unity 命令行接口](https://docs.unity3d.com/2021.3/Documentation/Manual/EditorCommandLineArguments.html)，Godot 侧导入本身不需要 Unity 正在运行。

```sh
python scripts/import_engine_assets.py --backend unity-unidot --source /source/Assets --cache /work/cache/engine-tools --godot /tools/godot --output /ports/unity-assets --workspace /work/checks/unity-import
```

打开 asset-import-report.json 列出的场景。Unidot 负责层级、支持的网格/材质及组件。C# 文件列入 unconverted_scripts；适配行为前检查未支持组件和上游诊断。UI、自定义 shader、人形动画与 FBX 转换不属于本工具的小型基本几何场景检查所证明的范围。

工作副本的 `unity.unidot.nested-sequence` 补丁支持 Sprite outline/physicsShape 的紧凑嵌套序列，原始缓存不变。这只修复元数据解析。固定后端未实现 SpriteRenderer、Rigidbody2D 等 2D 组件转换，UGUI 需要单独适配。仅有 Assets 的快照还可能遗漏包内 UI 脚本 GUID 或源工程本身缺失的引用。即使上游回执成功，导入错误仍必须保持失败；不能忽略错误或伪造 GUID 目标来宣称完整导入。这些后端覆盖或源依赖问题不代表 Godot 缺少对应能力。

<a id="inspect-unity-gameplay-context"></a>

## 检查 Unity 玩法上下文

可选[参考 UGUI 布局/文本](migration/unity-ui.zh-CN.md)需要 `--ui` 及源工程已有 UGUI 包。只增加请求尺寸下的受控 Overlay 几何与属性，不代表玩家画面或运行时 UI 验收。默认检查不注入 UGUI 专用导出器。

需要独立于 Unidot 的有界静态二维快照时，先原生检查，再使用 [Sprite 草稿工具](migration/unity-sprites.zh-CN.md)。可选生成受覆盖的正交相机；UI、物理和玩法仍未转换。检查命令接受 `--width`/`--height`（默认 1280×720），在明确参考宽高比下采样原生相机投影，不渲染、不进入 play mode。

`scripts/inspect_unity_context.py` 使用已安装的 Unity 编辑器检查显式选定的已保存场景。工具将 Assets、Packages 和 ProjectSettings 复制到固定临时目录，再运行 `UnityMigrationContext.cs`，不修改源工程、不复制 Library。使用匹配的编辑器和可信源码：即使不进入 play mode，包导入和场景加载也可能执行编辑器回调。上述三个目录之外的依赖不会被复制或安装。

```sh
python scripts/inspect_unity_context.py --source /source/unity-project --unity /tools/Unity --scene Assets/Main.unity --output /ports/unity-context --workspace /work/checks/unity-context
```

重复 `--scene` 可选择多个场景。输出必须是独立的新目录。`unity-context.json` 记录场景哈希、节点/Transform 全局 ID、含同级序号的层级路径、挂载的 MonoBehaviour 类型、脚本路径/哈希、启用状态、声明的生命周期/物理回调签名，以及包括隐藏字段在内的序列化属性。对象引用保留全局 ID 和可用资产路径，节点表可解析场景 GameObject/Transform 引用。支持标量值和对象引用；其他属性类型明确标注 `value_supported=false`，并继续检查 Unity 暴露的嵌套属性。数值以固定区域格式的字符串记录。丢失脚本明确列为缺口。

各场景另有独立于 MonoBehaviour 的 `audio_sources`：组件身份/启用状态，以及选定的片段、输出 Mixer Group、播放、增益、声像和 bypass 序列化字段。引用沿用 resolved/null/missing 合约。这些记录供 agent 查明路由依赖，不会转换 AudioMixer 效果、快照或音频输出。原生 Sprite 夹具同时检查保存的 AudioSource，覆盖非默认增益/音高/循环及 null 片段/Mixer 路由。

使用 `--audio-pcm` 可将可读取的主 AudioClip 依赖导出为交错排列的小端 float32，并在 `audio_clips` 中记录实际导入设置、原生采样率/声道与摘要。该选项需要源工程的 Audio 模块，不改变导入加载模式，不复制混音输出，也不证明播放器等价；无法读取的片段保留明确记录。参见 [PCM 检查合约](../specs/0035-unity-audio-pcm.zh-CN.md)。

节点还记录所有挂载组件类型。每个场景的 `dependencies` 来自 Unity 原生递归序列化依赖查询，包含资产 GUID、可用源文件哈希和包名/版本。子资产记录类型和字符串形式的 `local_id`，避免 JSON 消费端舍入 64 位 ID。Sprite 子资产记录 pixels-per-unit、像素 rect/pivot 和物理轮廓；这是源端元数据，不是 Godot 转换结果。包脚本通过原生 API 识别并记录哈希，不复制或翻译源码，不输出包安装绝对路径。依赖查询不能证明动态加载完整或引用全部有效。

`source-inventory.json` 保存复制输入的哈希，交付前再次核对原始输入。编辑器/编译失败、源文件变化、缺少回执或已有输出都不能交付结果。最新 `unity-context.log` 留在工作目录，临时文件会清理。

将上下文与资产导入报告、原始声明一起用于选择 agent 的迁移单元。按[基础规则](migration/foundations.zh-CN.md)检查回调时序、字段引用与所有权，按需补读调用方和依赖。声明不代表执行顺序或调用图。仅在 prefab 中存在的逻辑、运行时生成对象、非序列化状态、ScriptableObject 内容和仅在包中的逻辑需要另查。不声称源到目标节点已经关联，也不转换 C# 行为；`behavior_verified` 保持 false。原生验收仅覆盖 Unity 2021.3.45f2。

读取契约依据 Unity 2021.3 官方的 [SerializedProperty.Next](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SerializedProperty.Next.html)、[SerializedObject.GetIterator](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SerializedObject.GetIterator.html) 和 [GlobalObjectId](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/GlobalObjectId.html) 定义。导出的声明和值属于编辑器观察，不是已经验证的 Godot 转换规则。

<a id="export-and-import-unreal-assets"></a>

## 导出并导入 Unreal 资产

在源工程的可丢弃副本中运行固定版本导出器，启用 Python Editor Script、Editor Scripting Utilities 和 glTF Exporter。Unreal 会写入编辑器/构建状态，因此该阶段不能直接运行在受保护的原工程上。使用 [Epic Python 命令行接口](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.6)，导出前明确加载目标地图。

上游可调用入口位于 UnrealToGodot/Content/Python，分别为 export_all_level_meshes 和 export_level_to_json。传入显式导出路径、show_dialogs=False，以及指向新资产包目录的 godot_project_dir。本有界工具需禁用地形、植被、导航、贴花与后处理；网格和布局一起导出，保留 models/ 与 textures/ 的相对路径。单独的布局并非完整输入。

```sh
python scripts/import_engine_assets.py --backend unreal-layout --source /exports/ue-bundle --cache /work/cache/engine-tools --godot /tools/godot --output /ports/unreal-assets --workspace /work/checks/unreal-import
```

打开 ImportedLevel.tscn。该路径调用上游 Godot 导入器；上游直接写 .tscn 是另一条路径。包装工具拒绝非空且未覆盖的环境/地形/植被/导航/贴花数据、越界或缺失的文本 glTF 依赖，以及导入器报告的错误。上游警告保留在结果中；复杂材质、动画、碰撞保真和玩法需独立验收。

固定导入器的审计还会在场景中没有任何材质使用反照率纹理时拒绝结果，即使无纹理是有意设计的。包装工具保留这个失败，不假设它无害；这类输入仍在已接受子集之外。不能添加虚假纹理或屏蔽审计错误来声称源材质等价。

交付或移动生成工程后，在无界面场景检查前，先用编辑器打开，或执行带 --headless --editor --path TARGET --import 的 Godot 命令。导入缓存不随工程分发；未重建 glTF/纹理导入就直接运行时，即使序列化场景存在，也可能缺少几何。

<a id="inspect-unreal-migration-context"></a>

## 检查 Unreal 迁移上下文

使用源码发行包中的辅助工具、匹配的已安装 Unreal 编辑器及可信工程：

```sh
python scripts/inspect_unreal_context.py --project /source/Probe.uproject --unreal /tools/UnrealEditor-Cmd --map /Game/Main --output /ports/unreal-context --workspace /work/checks/unreal-context
```

重复 `--map` 可选择多个已保存的 `/Game` 地图包，不带 `.umap`。工具将 Content、Config、Plugins、Source、Binaries 和选定工程描述文件复制到自有临时目录，仅在副本启用 PythonScriptPlugin 和 EditorScriptingUtilities，不安装依赖、不编译原生模块。原生工程需要兼容的预编译二进制；外部插件/代码依赖需要另行准备。地图加载可能执行构造或编辑器代码，因此即使不进入 play mode，也必须使用可信输入。检查以无人值守、null RHI 和无声音模式运行。

`unreal-context.json` 记录已加载 Actor 的对象路径、标签、类（包括生成的蓝图类）、父级挂接、厘米制世界位置、pitch/yaw/roll 角度、缩放、标签数组和组件路径/类。组件属性子集包括挂接父级、静态网格、材质槽、灯光强度及点光源衰减半径，不是完整属性导出。Actor 标签不作为身份，应在选定已保存地图内使用对象路径。直接的磁盘硬/软包依赖来自资产注册表，不代表传递依赖或运行时调用图。`native_sources` 列出已复制的 C/C++ 头文件/源文件及 C# 构建文件，源哈希保存在 `source-inventory.json`。

工具拒绝已有或重叠输出、越界地图、重定向输入、编辑器失败、缺少回执及源文件变化。成功/失败均清理临时内容，最新编辑器日志保留在工作目录。交付前再次核对已保存源文件哈希。并非所有 Actor 都一定加载：流式关卡、World Partition 外部 Actor、仅在包中的逻辑、蓝图图表/事件、C++ 函数体及玩法时序均保持为明确缺口。不代表目标关联、玩法转换或行为等价；`behavior_verified=false`。

契约使用 UE 5.6 官方的 [EditorActorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorActorSubsystem?application_version=5.6)、[LevelEditorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem?application_version=5.6) 和 [AssetRegistry](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetRegistry?application_version=5.6) 接口。有界原生验收使用 UE 5.6.1，由编辑器创建蓝图 Actor 及挂接光源，核对类关联、同名标签的独立对象路径、挂接、位置、标签、灯光值和已保存地图的包依赖。此源上下文与资产导入报告共同用于指导 agent 修改，不能代替独立的 Godot 行为验证。

<a id="game-entry-is-separate-from-placed-actors"></a>

### 游戏入口与关卡摆放的 Actor 分开检查

上下文导出器还记录地图 WorldSettings 的 GameMode 覆盖值及原生 [GameMapsSettings](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GameMapsSettings?application_version=5.6) 工程默认值。对选定候选，通过原生类默认对象读取 HUD、PlayerController、Pawn 和 GameState 类引用。这些类可能实现整个游戏，而不直接摆放在已保存关卡中；即使 Actor 列表为空，也要读取它们的原始声明。URL 参数、别名、地图前缀和专用服务器覆盖尚未解析，不能把候选当作通用运行时 GameMode 选择结果。工程回退值以原生默认对象为准，不能从任意 INI 文件里找到同名键就认为生效。

<a id="output-diagnostics-and-cleanup"></a>

## 输出、诊断与清理

目标必须尚不存在，且不能与源、依赖、产品或临时目录重叠。工具在成功导入前后计算源文件哈希，记录依赖和集成实现哈希，只有获得新的引擎完成报告及生成场景后才交付目标；不向用户已编辑工程增量重导入。

固定自有工作目录保留 report.json 和各阶段日志，生成中转内容及导入缓存自动清理。目标保留外部工具声明和项目许可；自动化插件不作为普通目标启动的一部分启用或交付。

status=asset_imported 只证明资产生成，behavior_verified 始终为 false。即使生成完成，也需审阅 diagnostics_present 与 importer_diagnostics。Godot 4.6.3 无界面运行可能产生上游退出/资源泄漏诊断，这些会保留，不能据此声明运行干净或已满足发行验收。参见[测试](testing.zh-CN.md)和[规范 0029](../specs/0029-external-engine-assets.zh-CN.md)。

<a id="version-scoped-rules"></a>

## 有版本范围的规则

### Unreal 场景实例覆盖

ID: `unreal.layout.scene-instance-overrides`。验证：Godot 4.6.3 有界原生保存重载检查。

固定导入器在场景实例处停止设置子节点所有权；未将实例标为可编辑时，子节点的材质覆盖、可见距离与阴影设置不会保存在目标场景中。包装器仅在中转副本将实例标为可编辑，要求匹配已识别的原始 helper，并记录修正前后哈希。未知或已修正的 helper 在导入前失败，依赖缓存保持不变。这不升级固定的导出器/导入器，也不启用新版功能。

Unreal 输入校验接受固定顶层字段：版本、关卡/工程元数据、计数、网格、actor 和灯光。其他非空顶层字段在启动引擎前拒绝，包括相机、音频、反射探针、电缆和未来扩展。空或 null 功能节仍可使用。同为 schema-v2 不代表功能支持一致；此检查不是完整的嵌套材质或玩法校验器。

```sh
python -B tests/check_unreal_scene_owners.py --tool-root /cache/unreal-to-godot --godot /tools/godot --workspace /work/checks/unreal-owners
```

原创合成模型经真实 owner helper 处理、保存，并在新进程重载。原版必须丢失声明的三项子节点设置，中转修正版必须保留。要求退出 0 且报告 `passed=true`，日志保存在工程外。headless 编辑器退出警告仍保留；此项只证明属性持久化，不证明干净退出、完整玩法或 GPU 渲染。参考 [Godot 可编辑场景实例](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-set-editable-instance)。

<a id="unity-cameraorthographicsize"></a>

### Unity Camera.orthographicSize

ID：`unity.unidot.camera-size`。依据：official-definition、document-derived 和有界 runtime-observed。验证：partial。

[Unity](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera-orthographicSize.html)定义垂直视野半高，[Godot Camera3D.size](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html#class-camera3d-property-size)定义所保留轴的完整尺寸。KEEP_HEIGHT 且单位一致时，目标 size = 2 * 源 orthographicSize。镜头偏移、物理相机、viewport 矩形和其他纵横比模式需独立映射。

[固定版本 Unidot 适配器](https://github.com/V-Sekai/unidot_importer/blob/9719eaa2c5ac10c6444800913a06f28934f4dc34/object_adapter.gd#L6118)的上限钳制会压缩普通相机尺寸。辅助工具只修改其中转副本，以正数下限执行完整高度映射。要求存在准确识别的相机表达式；不识别则拒绝，不猜测修改。报告记录原依赖哈希与修改后文件哈希，下载缓存不变。这是本地兼容适配，不宣称上游已修复。

<a id="coordinate-conventions-belong-to-the-backend"></a>

### 坐标约定属于具体后端

ID：`unity.unidot.space`。验证：partial。固定 Unidot 路径翻转源位置的 X；有界平移/缩放层级检查使用 (-x,y,z)。不要对生成场景再额外套一遍通用 Z 翻转。

ID：`unreal.layout.space`。验证：partial。固定导出器将厘米制 Actor 位置映射为米制 Godot 的 (y,z,-x)*0.01。网格局部 glTF 轴与碰撞局部轴另有约定。应验证组合后的世界几何，而非只看 Actor 原点或简单重排缩放分量。定义和实现见固定工具的[共用变换代码](https://github.com/vortechU/UnrealToGodot/blob/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b/UnrealToGodot/Content/Python/ue2g_common.py)及 [Godot 导入器](https://github.com/vortechU/UnrealToGodot/blob/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b/addons/unreal_importer/import_unreal_layout.gd)。

这些规则覆盖简单序列化层级、非均匀缩放、静态网格包围盒、基础材质/纹理与灯光范围。旋转层级、镜像绕序、复杂碰撞体、完整渲染和完整游戏需要另测。实际输入、版本、观察值和失败对照保留在验证报告中。

<a id="unity-waitforseconds-and-cancellation"></a>

### Unity WaitForSeconds 与取消

ID：`unity.wait.callback-phase`。依据：official-definition、document-derived 和有界 runtime-observed。验证：partial；原生 Unity 6000.3.18f1、Godot 4.6.3，固定 50 Hz 回调观察。

[WaitForSeconds](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/WaitForSeconds.html)使用缩放时间，相对帧末开始等待，并在后续满足条件的帧恢复。[SceneTreeTimer](https://docs.godotengine.org/en/4.6/classes/class_scenetreetimer.html)在当前帧节点之后处理。调度起点、暂停/时间缩放策略、观察阶段及取消语义必须分别对齐；`_process` 内的倒计时不自动等价于源协程。

有界玩法检查发现：最终结果相同，AI 却提前一个观察帧落子。对齐源等待起点/阶段后，所记录检查点一致；这不能推广为所有计时器都加一帧，也不证明变帧率等价。应记录等待中的状态和事件帧，而非只在长时间等待后比较结果。重开必须使待执行回调和旧模型引用失效。取消前已经消费的随机决策必须保留；到延迟动作执行时才抽取，会改变后续行为。候选实现包括正确分阶段的计时器/协程调度器和显式取消令牌；该条目不增加通用可执行协程转换器。

<a id="unreal-ahud-screen-coordinates"></a>

### Unreal AHUD 屏幕坐标

ID：`unreal.hud.screen-space`。依据：official-definition、document-derived，以及 UE 5.6.1/Godot 4.6.3 下的有界 runtime-observed。验证：partial。

[AHUD 绘制](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/GameFramework/AHUD?application_version=5.6)使用屏幕坐标；[DrawRect](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/HUD/DrawRect?application_version=5.6)接受左上角位置和像素尺寸。Godot CanvasItem 绘制可作为显式 HUD 投影的候选实现。不要对屏幕像素或游戏自定义归一化状态应用 3D 厘米转米规则。投影、纵横比适配、绘制顺序和输入方向须分别保留。游戏可能完全由 HUD 绘制，没有网格可导出。

在选定渲染器核对图元及混合行为。有界原生对照观察到：源线条颜色虽含透明度，扫描线仍输出不透明；移植按该实测结果适配。这不代表所有 Unreal 线条绘制都会忽略 alpha。光栅化、字体及其他渲染通道需独立视觉证据。逻辑应使用[独立玩法轨迹](gameplay-traces.zh-CN.md)核对，不能把截图匹配当作行为等价。

解析器最小检查（需要固定版本的外部 Unidot 和 Godot）：

```sh
python -B tests/check_unidot_sequences.py --tool-root /cache/unidot --godot /tools/godot --workspace /work/parser-check
```

检查多个轮廓、physicsShape 和后续同级字段，包含未修改解析器的失败对照。只保留最新报告/日志，临时工程自动清理。

原生查询依据（Unity 2021.3）：[GetDependencies](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AssetDatabase.GetDependencies.html), [TryGetGUIDAndLocalFileIdentifier](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AssetDatabase.TryGetGUIDAndLocalFileIdentifier.html), [PackageInfo](https://docs.unity.cn/2021.3/Documentation/ScriptReference/PackageManager.PackageInfo.html), [Sprite.pivot](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pivot.html).
