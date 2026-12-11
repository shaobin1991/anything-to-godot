# 0044：可复用离屏验证脚手架

[English](0044-offscreen-scaffolding.md) | 简体中文

状态：已实现源码检出辅助工具。原生生成及头文件编译检查通过；生成的 CMake 构建/捕获路径仍需具体环境的运行验收。

<a id="native-windows-exported-player-checks"></a>

## Windows 原生导出 player 检查

官方 Windows console 启动器及其委托的同目录编辑器主程序须一起记录哈希。比较后重新核对参考帧，报告成功前重新核对编辑器哈希；运行中变化时保留比较证据并判失败。

导入／导出子进程通过 `APPDATA`／`LOCALAPPDATA` 使用任务内的 `editor-user-data/roaming`、`editor-user-data/local`，隔离编辑器设置与帮助缓存，不修改系统环境或删除共享缓存。Player 启动器另有独立用户数据隔离。这些目录遵循任务保留／清理策略，不构成安全沙箱。

准备阶段在复制输入前验证非空源帧索引。收尾源清单异常时，只要任务输出仍可写，就必须保存失败结果：`source_preserved=null`、`source_verification_error` 和 `finished_utc`，并保留此前的阶段失败。清单可读但不同使用 false，两者均不能通过。比较阶段的预期 ZIP 读取错误应记为 comparison 失败，不能留在 running。

`validate_player.py prepare/run/inspect` 将辅助工具组合为一个限定任务。准备参数包括源工程、编辑器、外部工作目录、可选 Windows 预设/发布模板、尺寸/帧数/预热/超时及可选独立且对齐的源帧；不启动引擎，记录源/scratch/工具/编辑器/模板/帧哈希、增改清单及手动 PowerShell 入口，拒绝已有工作目录。Run 先核对身份，再进行 headless 导入/导出、独立桌面截图、预检及可选精确比较，原始日志、退出码、时间及首个失败阶段写入 `result.json`。退出 0 但日志含错误也失败；失败/中断任务不能自动重跑。Inspect 不启动引擎，通过任务还要重新核对构建日志、截图像素/元数据/日志、EXE/PCK 及可选源比较，不能只信状态字段。缺失/过期证据保持未完成，不自动完成游戏账本，不证明未控制的状态/输入/随机等价。手动脚本执行同一任务，不改安全策略、不提权。

`prepare_player_capture.py --project PROJECT --output NEW_SCRATCH` 复制 Godot 工程，忽略 `.git`/`.godot`，保留源哈希并注册可选 autoload。拒绝已有、重叠、工具目录内输出、重定向输入及探针路径冲突，记录增改文件。仅用户参数中的 `--atg-capture-dir ABSOLUTE_NEW` 启用探针；拒绝 headless，等待绘制结束，跳过 0..600 渲染预热帧，保存 1..600 张 PNG 及渲染器/引擎/帧元数据后退出。未启用时不截图或退出。不控制模拟、输入或随机；必须注明插桩导出副本的范围。

`run_offscreen_windows.py --exe EXE --cwd DIR --output NEW --timeout SECONDS -- ARGS` 仅在 Windows 的独立桌面启动，从不切换桌面。挂起创建、分配自有 kill-on-close Job 后恢复，失败无可见回退。记录 EXE/相邻 PCK 前后哈希、前台探针、日志、UTC 时间、退出/超时及句柄清理。子进程 APPDATA/LOCALAPPDATA 指向外部输出，不改全局设置，也不是安全沙箱。保留文件、不删除 worker。`check_player_capture.py` 要求启动与截图路径匹配，运行/清理成功、输入保留、无前台违规、真实渲染元数据、请求的帧数/尺寸、非纯色图像及无运行错误；拒绝覆盖报告。通过只表示预检，不能替代独立源证据与受控帧比较。见[原生 player 配方](../docs/offscreen-validation.zh-CN.md#native-windows-player-capture)。

<a id="inputs-and-preparation"></a>

## 输入与准备

`scripts/prepare_cocos_offscreen.py --engine-root SDK --output NEW` 准备 Windows GLFW Cocos2d-x 场景宿主，声明兼容目标为 3.17.2。要求 SDK 中的 CMake、引擎和 GLFW 头文件，但不下载依赖、不调用编译器或应用。默认输出自写不对称标记。选择原源码时，`--classes`、`--scene-header`、`--scene-class` 和 `--license-file` 必须一起提供，场景须有 `createScene()` 工厂；`--resources` 可选资源树。宽高为 64–4096 的整数，额外循环次数为 0–600。

发布前拒绝已有输出、与源/SDK/许可/工具仓库重叠、嵌套源/资源重定向、缺输入、注入的 include/类名及不支持的 CMake 路径字符。逐字节复制所选 `.cpp`、`.cc`、`.cxx`、`.h`、`.hpp`、`.inl`，排除 `AppDelegate.cpp`。保留原头文件、资源、源许可和脚手架的 MIT 许可。自有暂存目录无覆盖发布，记录源副本和模板哈希；准备完成不代表构建成功。

<a id="portable-cmake-prerequisite"></a>

## 便携 CMake 前置工具

`scripts/prepare_cmake.py --cache EXTERNAL` 获取固定的 scikit-build CMake 4.2.1 Windows x64 wheel，不通过 pip 安装或执行。发布前核对固定 SHA-256、HTTPS 发布来源、解包尺寸/路径限制、原生可执行文件和许可。保留所有归档文件/声明及来源/文件哈希回执。拒绝被改动或无管理记录的缓存及与产品重叠的目录。`--offline` 禁止下载。返回明确原生路径，不改全局 PATH、不运行安装器、不编译项目、不绕过执行拒绝。VS 2026 需要 CMake 4.2 生成器；旧 SDK 配置使用外部 policy 下限，不改 SDK 声明。

<a id="native-host"></a>

## 原生宿主

唯一实现位于 `scripts/native/cocos2dx_offscreen/`：捕获头文件、main 模板和 CMake 模板。生成工程引用外部 SDK 并复制所选源输入，不把 SDK 或游戏代码放入工具仓库。构建 `CocosOffscreen` 不执行程序，仅显式 `capture` 目标在结果目录运行宿主。

仅独立 CMake 目标将 SDK 的 `CCCommon-win32.cpp` 换成维护中的包装：引擎 `MessageBox` 抛错、Lua 日志输出 stderr，避免已知 GL 失败弹框；源 SDK 不变。未知布局配置失败。游戏/插件直接调用平台对话框不在这个包装的范围内。

窗口创建前设置 GLFW 不可见并请求八位 stencil 缓冲。渲染前后核对不可见且无焦点，在 `Director::EVENT_AFTER_DRAW`、交换缓冲前读取实际默认帧缓冲，保留正常相机、stencil 和当前场景的渲染流程。要求帧缓冲尺寸匹配且 stencil 可用，不重新遍历保存的场景指针。仍需隐藏原生窗口和 OpenGL 驱动，不使用可见回退。替代应用启动器调用原场景工厂，不验证 AppDelegate、任意资源/启动依赖、OS 输入或确定性时钟。额外循环使用实际主循环墙钟 delta 和约 16 ms 延迟，不是固定步长对比。

拒绝已存在的 `preflight.json`、`initial.png` 或 `final.png`。成功捕获写入两张图和 preflight，包含实际引擎身份、请求尺寸、帧缓冲尺寸及范围。失败返回非零，尽可能写诊断；残留部分输出仍是失败证据。调用方负责 SDK/构建权限及受信任场景脚本。需要更广生命周期验收时，将头文件接入原启动器的独立副本。

<a id="godot-marker-acceptance"></a>

## Godot 标记验收

要求红色标记左上角有 12×8 绿色块，且绿色像素数量正确；仅检查红色边界不能证明方向。Cocos 相机／stencil／场景替换用例由 `check_cocos_capture_fixture.py` 检查三次额外循环前后的完整 320×240 像素。

复用 `collect_agent_trace.py` 和仓库维护的 `tests/fixtures/offscreen-marker` 小工程/计划，不新增另一套引擎启动器。使用外部 Agent 编辑器与匹配 API，在 tick 0 和 30 采集两张 960×640 图像。`scripts/check_offscreen_marker.py --workspace DIR` 要求采集/源保护/清理成功、日志无错、带类型的位置和两帧红色标记像素边界符合预期，并检查空白图像反例。仅像素检查需要可选 Pillow。无效、未运行或翻转图像返回 JSON 和退出码 1；通过输出限定范围的 JSON 和退出码 0。检查器不写文件、不启动引擎。

夹具通过仅证明声明的合成渲染/步进检查。具体游戏图像比较、实际输入分发、独立原引擎证据和导出应用仍需各自检查。按[操作配方](../docs/offscreen-validation.zh-CN.md)执行，并保留原始失败结果。

<a id="effective-settings-preflight"></a>

## 实际设置预检

`tests/engine/check_project_settings.gd` 在独立工程中 headless 运行，接收两个用户参数：非空的期望设置 JSON 对象（最多 64 键）及新报告路径。支持标量及带类型 Color，拒绝不支持的类型和已有报告。比较实际 ProjectSettings 值，附 ConfigFile 解析状态、引擎身份及工程/期望哈希。成功退出 0，不匹配/I/O 失败退出 1，参数/期望对象整体格式无效退出 2。启动失败可能发生在报告创建前。不改设置，不回退到图形运行，也不据此推断图像等价。可选原生测试覆盖分号/井号注释及无覆盖行为。
