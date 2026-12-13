# 不显示窗口的渲染配方

[English](offscreen-validation.md) | 简体中文

生成记录通过 `build_profile=modern` 标明新版 CMake 模块，或用 `legacy-3.16` 标明明确识别的 3.16 根构建。旧版分支在 `cocos2dInternal` 中隔离弹窗；其他未知旧版本仍拒绝。选择分支、配置成功，不证明编译、隐藏捕获或游戏兼容；接入游戏类之前先验证非对称标记场景。

自动验证原版或目标前，先按本页选择执行路径。本页说明如何获取真实像素而不展示游戏或编辑器。源工程只读，构建和导入使用独立副本，证据放在工具仓库外。Headless 逻辑与渲染图像是不同的验证层。

<a id="select-a-path"></a>

## 选择路径

| 运行环境 | 路径 | 边界 |
|---|---|---|
| Cocos2d-x 3.17.2 Windows 桌面 / GLFW | 创建时即不可见的窗口，交换缓冲前读取 Director 实际渲染的帧缓冲 | 仍创建原生窗口，需要可用的 OpenGL 驱动，不是无窗口表面的渲染器 |
| 含 `agent_offscreen` 的 Godot Agent Engine Windows 完整编辑器 | 现有场景采集工具，计划设置 `capture: true` | 渲染前检查启动期离屏能力，需要匹配的外部 API 和 OpenGL 支持 |
| 普通 Godot 4.6 | `--headless` 导入和逻辑；独立导出 Web 后用无头浏览器检查图像 | Headless 引擎启动不证明视口像素有效；Web 检查不证明原生导出一致 |
| 普通 Godot 4.6 Windows 导出 player | [独立桌面上的插桩副本](#native-windows-player-capture)，使用真实渲染驱动 | 仅 Windows；需要驱动能在独立桌面运行；不是无表面渲染，也不证明硬件键盘路径 |

这些是限定范围的路径，不代表所有平台或定制构建自动支持。无法满足[不可见执行门槛](testing.zh-CN.md#off-screen-first-validation)时，对应检查保留待验证。不能回退为可见、最小化、小尺寸或屏幕外窗口。构建工具的权限拒绝仍是权限阻塞，换命令包装不是离屏方案。

<a id="native-windows-player-capture"></a>

## Windows 原生 player 截图

### 完整任务与手动交接

导入与导出通过子进程的 `APPDATA`、`LOCALAPPDATA` 使用任务内的 `editor-user-data/` 目录，隔离编辑器设置与帮助缓存，不修改系统环境变量或删除共享缓存。导出的 Player 另有独立用户数据隔离。这些目录属于任务产物，按任务清理策略管理，不构成安全沙箱。

收尾源检查只有在当前清单一致时才记录 `source_preserved=true`。清单不同记录 false；清单不可读或无效记录 null 及 `source_verification_error`，两者都阻止成功。输出目录仍可写时，即使源复核无法完成，也会保存结束状态，并保留此前的阶段失败。

提供源帧时，准备阶段在复制工程前拒绝空帧索引、损坏 ZIP 和重复帧名；执行前重新核对输入身份。索引检查不解码 PNG 像素，也不证明原版与目标已对齐。

重复离屏验证使用 `python scripts/validate_player.py check --project TARGET --editor EDITOR --workspace FIXED_SCRATCH --evidence NEW_EVIDENCE`，预设、尺寸与帧参数沿用 prepare。指定独立的托管临时目录。单次命令依次准备、执行并复核成功结果，随后清除插桩工程、隔离缓存与验证包。摘要、阶段回执、帧和日志保存在临时目录外。result.json 记录执行阶段，summary.json 记录清理结果，缺少摘要表示流程未完成。精简回执无法用于重新检查实体包。需要保留可运行任务时使用下面的人工交接流程。

优先使用 `validate_player.py`，不再自行拼装下面的单步命令。它在固定外部工作目录准备插桩副本、可审阅的 `task.json`、`run.ps1` 入口与 `result.json`：

```powershell
python scripts/validate_player.py prepare --project F:/port/target --editor F:/tools/Godot.exe --workspace F:/port/scratch/player-check --width 960 --height 640 --frames 1
python scripts/validate_player.py run --workspace F:/port/scratch/player-check
python scripts/validate_player.py inspect --workspace F:/port/scratch/player-check
```

准备阶段不启动引擎。已有 Windows 预设用 `--preset NAME` 选择，发布模板需要明确路径时加 `--template MATCHING_RELEASE_EXE`。源工程没有导出预设文件时，在 scratch 创建最小 Windows 预设。已有预设和渲染设置保持原样；移动后的相对模板/依赖路径仍需核查并明确选择。`--warmup` 计算渲染帧，`--timeout` 限定每阶段时长。只有已取得独立且对齐的源证据时才加 `--source-frames DIRECTORY_OR_ZIP`，工具不编造输入/dt/随机对齐。

`run` 依次完成 headless 导入、headless 导出、独立桌面捕获、PNG 预检及可选精确比较，首个错误即停止。退出 0 但日志含错误仍失败，不自动重试、不换包装、不启动可见渲染。固定工具、编辑器/模板、原工程及可选源帧哈希；输入变化会使任务失效。`inspect` 不启动引擎，重新核对已完成图像、运行元数据/日志及 EXE/PCK 身份，不只相信状态字段。不能修改收据使失败变绿。截图预检、采样帧精确相等和游戏行为验收分别声明，不自动把迁移账本标完成。

对官方 Windows `_console.exe` 或 `.console.exe` 启动器，任务同时记录启动器及同目录主程序的哈希。比较结束后再次核对参考帧，报告成功前再次核对编辑器身份；运行中被替换会判失败，并保留比较证据。

客户端无法执行已授权任务时，可以准备任务包，只交给用户**一条命令**：`& 'F:/port/scratch/player-check/run.ps1'`。脚本调用同一个 Python 工具与任务，保留引擎原始日志，避免 PowerShell 重定向改变编码；不改执行/安全策略，不要求提权。用户执行后运行 `inspect`，将报告登记回同一账本。这是明确的手动交接，不是换包装重试被拒命令。被中断的 running 或失败任务保持未完成，先保留证据、定位原因，再准备修正后的任务。所有工作留在选定外部目录，旧临时副本按自有工作目录流程处理，不持续堆积编号尝试。

### 单步辅助工具

原生导出包不属于 Agent Engine 场景采集范围时，使用这条路径。通过 `CreateProcessW(lpDesktop=...)` 在独立 Windows 桌面创建子进程，启动器从不切换到该桌面。窗口可在独立桌面存在，但不会显示到交互桌面；这不是启动后再隐藏或移走窗口。启动器使用自有 Job、超时、前台探针、进程日志及 UTC 时间。创建桌面或分配 Job 失败即停止，没有可见回退，也不能用于绕过终端安全拒绝。

在工具目录执行，需要 Python 3.11+、Godot 4.6 编辑器及匹配的原生导出模板：

```powershell
python scripts/prepare_player_capture.py --project F:/port/target --output F:/port/scratch/player-project
& 'F:/tools/Godot.exe' --headless --path F:/port/scratch/player-project --editor --import --quit
& 'F:/tools/Godot.exe' --headless --path F:/port/scratch/player-project --export-release 'Windows Desktop' F:/port/scratch/player-export/Game.exe
python scripts/run_offscreen_windows.py --exe F:/port/scratch/player-export/Game.exe --cwd F:/port/scratch/player-export --output F:/port/evidence/player-launch --timeout 60 -- --rendering-method gl_compatibility --audio-driver Dummy -- --atg-capture-dir F:/port/evidence/player-frames --atg-capture-frames 1 --atg-capture-warmup 3
python scripts/check_player_capture.py --capture F:/port/evidence/player-frames --launch F:/port/evidence/player-launch/launch.json --width 960 --height 640 --frames 1 --output F:/port/evidence/player-preflight.json
```

按选定工程替换路径、预设、尺寸与渲染方式，先创建外部导出父目录。检查 scratch 导出预设中的模板、探针脚本/autoload 是否包含，以及移动后失效的相对依赖。显式导出路径必须位于 scratch。不要修改交付工程，也不要仅因缺少模板就换用其他引擎版本。Headless **导入/导出**有效；实际渲染的 **player** 不得使用 `--headless`/Dummy 渲染。Dummy 音频与图形渲染器互不等同。

准备脚本拒绝已有、嵌套、工具目录内输出及工程重定向，忽略 `.git`/`.godot`，记录含源哈希及增改文件清单的 `capture-preparation.json`。其他设置、插件及应用行为保持原样，导入前检查工程可信性。只有 Godot `--` 用户参数分隔符后出现 `--atg-capture-dir` 时探针才启用，否则不执行截图。启用时等待 `RenderingServer.frame_post_draw`，跳过指定预热帧，保存 1..600 张 PNG 和 `capture.json` 后退出。预热计算渲染帧，不是固定模拟 tick；探针**不控制**玩法、输入、随机种子、物理或墙钟时间，等价检查仍需要工程自己的对齐驱动。不得据此宣称未插桩包等价或硬件键盘路径通过。

启动器只把子进程的 `APPDATA`/`LOCALAPPDATA` 指向外部证据目录，隔离普通 Godot 存档；不修改全局环境，也不对任意文件/网络访问提供安全沙箱。参数会写入报告，不要传入秘密。启动输出与截图目录都必须是新目录。工具关闭自己的句柄/Job，保留证据及隔离用户数据，不删除引擎 worker 或旧截图。审核后的临时副本沿用自有工作目录清理流程，不持续创建编号目录。清理或安全拒绝单独记录，不作规避授权。

预检需要 Pillow，拒绝启动/清理失败、前台违规、headless 元数据、运行错误、缺帧/多帧、错误尺寸及纯色帧。纯色可能合法，但不足以通过通用非空白检查；需要另行定义独立的内容判定，不能用空白图证明渲染正常。新运行环境先验证已知不对称标记的预期像素，再采用此路径；离线比较器应包含故意改动像素的负对照。精确比较、接受的细微显示残差、逻辑与清理仍分别记录。预检通过不是迁移验收完成。

定义依据：[headless 限制与 frame_post_draw](https://docs.godotengine.org/en/4.6/classes/class_renderingserver.html)、[命令行参数与导出](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)。

<a id="windows-build-environment-conflicts"></a>

## Windows 构建环境冲突

如果 MSBuild 的 MSB6001 内层错误包含 `ProcessStartInfo.get_EnvironmentVariables` 和 `HTTPS_PROXY`/`https_proxy` 等重名变量，应先检查该错误，不能把 CMake 外层“找不到编译器”的汇总直接当成未安装编译器。Windows 环境变量名不区分大小写，但原始继承环境块可能包含大小写冲突项。

对已获准的原生构建，使用 [run_windows_build.py](../scripts/run_windows_build.py) 显式传入键名统一为大写的环境块。脚本保留读取到的值、合并大小写变体、返回原命令退出码，不修改全局设置，不经过 shell，也不打印环境变量值。Python 和脚本需运行在 Windows；直接调用原生可执行文件，不再套一层可能重新构造冲突环境的 shell。

```powershell
python scripts/run_windows_build.py -- C:/tools/cmake/bin/cmake.exe -S C:/checks/cocos-host -B C:/checks/cocos-host/build -G "Visual Studio 18 2026" -A Win32 "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
python scripts/run_windows_build.py -- C:/tools/cmake/bin/cmake.exe --build C:/checks/cocos-host/build --config Release --target CocosOffscreen
```

替换为实际可执行文件和外部工作目录路径。复用失败构建目录前检查缓存：空的 `CMAKE_C_FLAGS_*`/`CMAKE_CXX_FLAGS_*` 可能让 MSVC 使用默认运行库，与 SDK 预编译库产生 LNK2038。对工具拥有的临时宿主，仅在确认选项无效后，在 configure 时使用 CMake `-U CMAKE_C_FLAGS* -U CMAKE_CXX_FLAGS*` 重置这些条目，或使用新的构建目录。保留有意设置的自定义选项，并核对恢复后的 Debug/Release 运行库配置与 SDK 库是否一致。此方法只规范化已允许操作的环境，不能绕过权限拒绝。configure 成功不代表应用构建或渲染通过，仍需分别完成构建与无可见窗口的采集检查。验证报告应包含原始错误及修复结果。

<a id="cocos2d-x-hidden-context-and-scene-pixels"></a>

## Cocos2d-x 隐藏上下文与场景像素

已有原生参考使用 Windows 上的 Cocos2d-x 3.17.2。[桌面 GL view 实现](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/desktop/CCGLViewImpl-desktop.cpp)会创建 GLFW 窗口。[GLFW 可见性提示](https://www.glfw.org/docs/3.3/window_guide.html#window_hints_wnd)必须在创建前设置。维护中的宿主在 `Director::EVENT_AFTER_DRAW`、交换缓冲前读取实际帧缓冲，保留相机过滤与 stencil 裁剪，不截取桌面。范围依据见[原生参考验证](validation/cocos2dx-blockgame.zh-CN.md#受控原生与目标检查)。

在独立原生宿主中，将原游戏类链接到真实 Cocos 引擎及它自身的 GLFW 库。不能替换 `Node`、`Director`、事件分发器或渲染器后，将 shim 测试称为引擎运行。不要另链一份 GLFW：它的提示可能控制不到创建引擎窗口的实例。SDK、构建前置条件和权限要求仍须满足。

仓库提供[宿主生成脚本](../scripts/prepare_cocos_offscreen.py)、[正式捕获辅助代码](../scripts/native/cocos2dx_offscreen/capture.h)与[CMake 模板](../scripts/native/cocos2dx_offscreen/CMakeLists.txt.in)，不要再从文档复制代码。脚本仅离线生成新外部工程，不安装 SDK、不执行构建或程序。先用内置不对称标记验证环境：

```powershell
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.17.2 --output /checks/cocos-host
$migrationCmake = python scripts/prepare_cmake.py --cache /checks/build-tools | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw "CMake preparation failed" }
& $migrationCmake.executable -S /checks/cocos-host -B /checks/cocos-host/build -G "Visual Studio 18 2026" -A Win32 "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"
if ($LASTEXITCODE -ne 0) { throw "CMake configure failed" }
& $migrationCmake.executable --build /checks/cocos-host/build --config Release --target CocosOffscreen
if ($LASTEXITCODE -ne 0) { throw "Native build failed" }
& $migrationCmake.executable --build /checks/cocos-host/build --config Release --target capture
```

在 Windows PowerShell 中用实际路径替换占位符，并选择匹配已安装 Visual Studio 的生成器；上例为 VS 2026。需要兼容的 MSVC/Windows SDK 和完整 Cocos SDK 依赖。`CocosOffscreen` 目标只编译，`capture` 才显式运行。构建权限被宿主拒绝时保持阻塞，不能换工具包装绕过。生成结果为 `preparation.json`、源文件及许可、`bin/CocosOffscreen.exe`（构建后）、`results/{initial.png,final.png,preflight.json}`（捕获成功后）。生成脚本和捕获宿主均拒绝覆盖已有结果；需要重跑时先将已有证据移至自己拥有的归档位置。不能清理用户工程或已手改的宿主。

CMake 不在 PATH 不等于必须安装到系统。[便携准备脚本](../scripts/prepare_cmake.py)获取固定 SHA-256 的 CMake 4.2.1 Windows x64 Python 分发包，解包到外部缓存并返回原生可执行路径，不执行安装器、不改全局 PATH。分发方为 scikit-build，内含 Kitware CMake 及许可；缓存保留来源、文件哈希和完整许可，修改过或无管理记录的目录不覆盖。`--offline` 只允许复用已核验缓存。获取需要网络许可，不能绕过宿主拒绝。

[VS 2026 生成器](https://cmake.org/cmake/help/v4.2/generator/Visual%20Studio%2018%202026.html)从 CMake 4.2 加入，不能笼统要求 3.x。上例的[外部 policy 下限](https://cmake.org/cmake/help/v4.2/variable/CMAKE_POLICY_VERSION_MINIMUM.html)用于尝试配置旧 SDK 子工程，不改 SDK 声明，也不保证所有旧依赖能构建。SDK/编译问题仍需保留真实失败。

接入游戏时用原场景的 `createScene()`，例如：

```sh
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.17.2 --classes /sources/game/src/Classes --scene-header GameScene.h --scene-class GameScene --license-file /sources/game/LICENSE --output /checks/game-capture-host --width 960 --height 640 --frames 30
```

按需用 `--resources /sources/game/Resources` 复制资源。脚本原样复制所选 C++/头文件和资源，拒绝嵌套重定向，保留输入哈希及双方许可。`AppDelegate.cpp` 被明确排除，使用替代应用启动器；这是**真实引擎中的场景级宿主**，不验证原 AppDelegate 生命周期、固定时钟、物理键盘或任意原版入口。`--frames` 是首次初始化之后额外运行的真实主循环次数，间隔约 16 ms，delta 来自实际墙钟；不是固定步长确定性回放。`status=prepared` 只证明脚手架生成，`status=captured` 也不是像素等价通过。任意额外库/特殊初始化仍需显式接入，不能把缺依赖改成空函数。完整应用验证可复用捕获头文件接入原独立启动副本。



在独立副本的原 `AppDelegate` 或其他启动代码中，用 `migration_capture::create_view(W, H)` 替换原来创建 GL view 的调用；位置应在原 `initGLContextAttrs()` 之后、任何窗口创建之前。不要为了预设 view 而跳过上下文属性初始化。保留 `getOpenGLView()` 检查及其他初始化分支，不改玩法。如果工程还会重建或显示窗口，也只适配独立副本中的启动代码，并记录差异。保留原 GL 上下文属性、逻辑设计分辨率、分辨率策略、viewport 和相机。`W`、`H` 是声明的参考渲染尺寸，不是任意缩小的桌面窗口尺寸。

生成的独立 CMake 目标用 `no_dialogs.cpp` 替换 SDK 的 Windows 模态消息包装：GL 失败或引擎 `MessageBox` 转为捕获失败和诊断，不弹前台对话框。不会修改 SDK 文件，未知 SDK 源布局会在配置时失败。游戏/原生插件直接打开的 Win32 对话框或额外窗口仍需审查启动路径，这个包装不是沙箱。

通过真实引擎运行原入口和场景初始化，确认场景已入树且渲染状态就绪，再在同一引擎/渲染线程对场景调用 `migration_capture::capture`。PNG 写到证据目录的新绝对路径。`newImage(true)` 按 API 对文件图像翻转，用不对称标记确认方向，不要再凭猜测加一次翻转。读像素前必须提交渲染命令。不要为了截图额外推进模拟；捕获钩子和 visit 仍可能有副作用，应比较前后观察状态。

显式选择时钟。正常循环冒烟与受控宿主是不同证据。若关闭了原定时更新、改为给原回调传固定 delta，须记录，并避免同一采样又跑自动更新。通过引擎分发键事件可在不抢桌面焦点的情况下检查监听器，但不验证物理键盘输入。这条路径无需 `SetForegroundWindow`、`glfwShowWindow`、强制聚焦或移动桌面鼠标。

记录真实引擎/构建身份、帧缓冲及逻辑尺寸、可见/焦点检查和启动器审查。检查到退出为止是否有后续显示、聚焦或额外窗口；启动后单次读取 `visible=false` 不足以证明初始化没闪窗。意外显示时停止自有测试、修正启动路径，不能隐藏后继续算通过。结束时释放图像和捕获资源，并关闭自有宿主。


相机、裁剪和场景切换使用仓库内的合成回归场景。将第一条宿主生成命令替换为下面的命令，并把上文所有配置／构建／运行命令中的 `/checks/cocos-host` 换成 `/checks/cocos-regression`，最后运行像素检查。需要 CMake 3.18 以上；具体 Visual Studio 生成器可能要求更新版本。

```sh
python scripts/prepare_cocos_offscreen.py --engine-root /tools/cocos2d-x-3.16 --output /checks/cocos-regression --classes tests/fixtures/cocos-offscreen-regression --scene-header RegressionScene.h --scene-class RegressionScene --license-file tests/fixtures/cocos-offscreen-regression/LICENSE.txt --width 320 --height 240 --frames 3
python scripts/check_cocos_capture_fixture.py --results /checks/cocos-regression/results
```

两张图都必须隐藏 camera mask 为零的蓝块，并把绿色内容裁剪到 20×20；三次额外循环后红块必须变成替换场景的黄块。检查要求完整像素匹配；任何失败均退出非零，不代表完整游戏等价。

<a id="godot-agent-engine-collection"></a>

## Godot Agent Engine 采集

使用已有[场景采集工具](gameplay-traces.zh-CN.md#optional-agent-engine-collection)，不要再猜启动命令。它需要可信的外部引擎检出目录和完整原生编辑器可执行文件，不能仅凭文件名选择 `.console.exe` 启动器或裁剪构建。源工程使用独立副本导入。

引擎检出正被并发开发时，先冻结提供的编辑器与 API，再采集：

```sh
python scripts/prepare_agent_snapshot.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --output /checks/agent-runtime
python scripts/prepare_agent_snapshot.py --check /checks/agent-runtime
python scripts/collect_agent_trace.py --engine-root /checks/agent-runtime --editor /checks/agent-runtime/bin/godot.windows.editor.x86_64.agent_editor.exe --project tests/fixtures/offscreen-marker --plan tests/fixtures/offscreen-marker/capture-plan.json --workspace /checks/frozen-marker
python scripts/check_offscreen_marker.py --workspace /checks/frozen-marker
```

[快照脚本](../scripts/prepare_agent_snapshot.py)将原生编辑器、所选 `agent/tools`、`agent/workers`、`agent/api` 代码/数据及引擎声明复制到新的外部目录。复制前后哈希必须相符；准备期间输入变化会失败，不发布半成品。多次捕获复用同一份已核验快照，不每个用例新建一份。它不克隆 Git、不锁开发检出、不修改其文件，也不关闭完整性校验。运行产物留在快照自有 artifact 区和采集工作区，不属于冻结的 API 输入。

同时使用返回的引擎根目录和编辑器副本。存在 `agent-snapshot.json` 时，采集器在运行前后核对声明的 API 数据、代码、许可和编辑器，拒绝混用原目录的编辑器。原检出后续修改不会使使用未变快照字节的采集失效。除原有编辑器/API 哈希外，还保留快照清单哈希。副本一致不等于编辑器/API 兼容，接游戏前仍须先通过标记检查。GPU 驱动、外部环境配置、引擎源码/构建配方、插件和导出应用不在这份快照内；不能通过修改快照代码压掉检查失败。

先用仓库维护的[最小标记工程](../tests/fixtures/offscreen-marker/project.godot)及[计划](../tests/fixtures/offscreen-marker/capture-plan.json)验证引擎：

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project tests/fixtures/offscreen-marker --plan tests/fixtures/offscreen-marker/capture-plan.json --workspace /checks/marker
python scripts/check_offscreen_marker.py --workspace /checks/marker
```

像素检查需要可选依赖 Pillow。检查器验证两张 960×640 图像中红色标记的位置/方向、30 帧移动 30 像素、对应运行状态和空白反例；它只适用于该夹具，不是任意游戏的验收器。引擎图像支持确认后，再替换为游戏计划，不必自行搭建正例。

在外部建立 `offscreen-plan.json`，将场景及观察节点路径/属性替换为工程实际值：

```json
{
  "schema_version": 1,
  "scene": "res://Main.tscn",
  "physics_hz": 60,
  "width": 960,
  "height": 640,
  "observations": {
    "position": {"path": "Player", "property": "position"}
  },
  "samples": [
    {"steps": 0, "capture": true},
    {"steps": 30, "capture": true}
  ]
}
```

从 Anything to Godot 检出目录执行，替换成实际绝对路径：

```sh
python scripts/collect_agent_trace.py --engine-root /tools/godot-agent-engine --editor /tools/godot-agent-engine/bin/godot.windows.editor.x86_64.agent_editor.exe --project /ports/game --plan /checks/offscreen-plan.json --workspace /checks/agent-trace
```

外部场景 API 的 `EngineWorkspace` 在自有 worker 环境设置 `GODOT_AGENT_OFFSCREEN=1`。能力探针先 headless 运行，在开启渲染会话前要求 `offscreen_windows=true`（原生 `agent_offscreen` 特征）、`AgentSceneTree` 及完整编辑器所需类。定制的原生窗口策略阻止引擎绘制窗口显示或激活。随后渲染使用 `gl_compatibility` / `opengl3` 和 `--disable-render-loop`，只在捕获时绘制。**单独添加这些渲染参数或环境变量，不能把普通 Godot 变成启动期安全的离屏引擎。** 不得绕过失败的能力检查。

计划中的 `capture: true` 选择渲染路径；不请求捕获时采集器用 headless。辅助工具检查图像元数据/哈希，以及捕获前后的观察属性和帧计数。要求退出码 0、`report.json` 的 `status=collected`、`source_preserved=true`、干净的 `runtime.log`、会话关闭及 `scratch_cleanup=completed`，以及 `captures.zip` 中有请求的图像。还需检查实际前景内容，这些结构检查不证明目标游戏状态真的可见。保留报告的编辑器/API/计划哈希；失败不会启动可见窗口作为回退。

上面的计划不含输入，不能证明控制正常。按[轨迹合约](gameplay-traces.zh-CN.md)增加已声明的 InputMap action 或视口指针事件；只处理原始键码的游戏需要另行限定输入路径。原生固定步进、捕获和物理设备输入分别声明。对照独立采集的原版观察及图像，`status=collected` 不是等价通过。实际导出验收也不等于编辑器场景会话。

<a id="standard-godot-and-web"></a>

## 普通 Godot 与 Web

普通 Godot 在独立工程副本中导入和逻辑冒烟可用：

```sh
godot --headless --path /checks/project-copy --editor --import
godot --headless --path /checks/project-copy --quit-after 2
```

使用所选引擎的[命令行参考](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)。两个命令均保留 headless；控制台启动器或 `--disable-render-loop` 不会隐藏普通图形启动。Headless 脚本返回 PNG、视口读取成功或退出码 0，缺少真实渲染路径及正反例时都不足以作为图像证据。

支持 Web 的工程可用匹配模板重新导出，通过回环地址提供服务，在 `headless=True` 的浏览器自动化会话中打开，例如 Playwright。对齐 canvas 内部分辨率，等待显式游戏就绪和目标状态，再捕获 canvas 元素，不截桌面。需要输入检查时对该页面发按键/指针事件。固定浏览器、运行时和模板版本，记录导出差异。不要打开桌面浏览器标签，也不要回退到 headful。[参考渲染检查](validation/cocos2dx-blockgame.zh-CN.md#画面与普通玩法)证明的是这一有限 Web 路径，不是普通原生 Godot 的图像一致。Agent、独立 Windows player 与受支持 Web 路径均不适用时，目标图像验收保持待定，继续 headless 逻辑。

<a id="evidence-and-controls"></a>

## 证据与正反例

### 重启引擎前先复用已采集证据

命令没有返回时，先核对已有 `report.json`、`trace.json` 和 `captures.zip`，再判断是否没有产物。进程退出、采集、比较和清理分开记录。清理失败不证明 PNG 无效，但文件存在也不代表采集完整：先检查计划/运行时/输入哈希、预期帧名与数量、归档完整性和观测对齐。不要为了离线比较而删除失败运行的 scratch。

以下源码辅助工具比较平铺目录或 ZIP 中所有同名 PNG，不启动引擎、不解压文件，也不改变输入，需要 Pillow：

```sh
python -B scripts/compare_frame_sequences.py --source /work/source-frames --target /work/capture/captures.zip --output /work/evidence/frame-comparison.json
```

退出 0 表示解码后 RGBA 像素精确一致，1 表示比较有差异，2 表示输入或输出无效。报告保留缺失/多余帧名、尺寸、PNG 哈希、差异像素数、包围框，以及每帧至多八个实际/期望像素示例。RGB 和 RGBA 统一比较但不丢弃 alpha 差异；PNG 编码不同不一定表示像素不同。空输入、归档重名或已有报告会被拒绝。证据写在产品和输入目录之外。此项不证明玩法/输入等价，也不证明会话清理成功。

稀疏差异先检查首个分歧帧、坐标、颜色和邻近几何，再决定是否修改代码。复核源码定义、绘图命令分批、线宽、视口变换及图元/拐角覆盖。不能因为同为一个像素，就套用此前修复。逻辑/事件检查与精确图像结果分开；已有授权的微小显示残差政策须在评估行为影响后适用，保留失败的精确比较与明确接受理由。不提高阈值或修改像素使报告通过。

无关的最小执行/文件操作若也以同一宿主状态失败，应停止反复调用，记录根因未知的客户端/通道故障。保留交接，在正常且已授权的环境独立离线分析，或刷新客户端会话后恢复。此做法不授权用其他包装重试单独被拒绝的构建/删除。只调整受影响任务状态；通道失败不证明玩法有错或渲染器缺能力。

两端均保留可执行文件、源码和测试哈希、精确启动/构建命令、后端、逻辑尺寸、相机、状态/输入/随机/时间设置、输出哈希和清理结果。审查辅助脚本、构建后步骤和顶层命令。记录是否存在隐藏原生窗口，不要写成完全没有原生窗口。

比较前需要含已知不对称内容的非空白正例，以及图像检查必须检出的故意显示改动。对齐最终屏幕坐标、裁剪、颜色/透明度、字体覆盖和状态；转换前绘图指令相同不代表像素相同。正常启动/玩法、源 shim、受控时钟、双方渲染和导出检查分别标注。接受残余差异时不改写原始诊断结果。见[测试与验收](testing.zh-CN.md#report-and-reproduce)。

<a id="cleanup-and-acceptance"></a>

## 清理与验收

`session_cleanup` 是引擎会话关闭结果；外部工作区文件清理用独立的 `scratch_cleanup`。采集器在文件清理异常或残留 scratch 时将整体结果标为失败，保留 `collection_status` 和已有采集证据。宿主若在命令外层取消/拦截操作，旧报告不证明最终清理状态，还需核对实际目录和拒绝信息。用户取消的删除不能重试、换包装或改目录规避；取得覆盖明确托管路径的授权后再继续，不承诺宿主不再显示确认。

不能因为暂时无法重采集，就保留已经确认的配置错误；在已有修改授权内修复，保留旧证据并标注受影响检查过期/待验证。任务账本完成仅证明已声明任务；原请求要求的双方图像比较未做时，必须列为未完成，不能自动改成可选。只有用户明确缩小当前范围，才能另记阶段性交付。

完成的观测会在关闭会话或清理 scratch 前保存到 workspace 根目录的 `trace.json`、`captures.zip` 和 `runtime.log`。关闭前的 `report.json` 使用 `status: cleanup_pending`、`collection_status: collected`，收尾及清理字段保持 pending。宿主终止进程时保留该检查点：它只证明已取得观测，不证明关闭、最终完整性检查或整次运行成功。清理抛异常仍使命令失败，但保留已采集文件；后续完整性检查失败时，即使文件存在也不能保留原验证结论。

不把删除旧 worker 当成无关任务的前置条件。重定向 session 输出不代表引擎 worker 文件也在外部，启动前应检查该版本引擎的 worker 位置；不支持外部 worker 根目录时，记录具体接入能力缺口。清理被拒后保留原目录，不再前台／后台重试、缩小批次、换包装或复制引擎以规避拒绝。仅有 SIGTERM 不能证明目录受硬保护，也不能证明确认弹窗失效；保留准确的信号／错误，无证据时根因记为未知。只在确有宿主审批步骤或缺失决策时询问用户，不让用户选择实现路径或豁免必需的图像检查。

采集器在打开引擎会话前写入 `phase: opening_session`，推进采集前写入 `phase: collecting`，关闭前的检查点记录 `phase: closing_session`。捕获到的中断保留 `error_type` 并继续抛出。这些字段只说明最后到达的阶段；没有图像或只有导入完成日志，不能证明 RPC 死锁或缺少编译环境。进程被外部终止时，后续字段仍可能来不及写入。
