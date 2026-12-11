<a id="testing-and-acceptance"></a>

# 测试与验收

[English](testing.md) | 简体中文

.NET 导出目标需运行实际可执行文件及匹配的程序集和运行时。从初始化开始观察：先记录首次 process/physics 更新和明确的启动早期时刻，再检查稳定状态。不要等待预热后才开始采样。对照独立期望检查出生变换、接地或接触状态、输入就绪及初始化错误。后来的稳定姿态不能证明启动正确。普通启动与插桩入口分开检查；图像使用离屏采集，逻辑使用 headless。错误出生变换或缺失必需启动资源时，检查必须失败。

<a id="off-screen-first-validation"></a>

## 优先离屏验证

自动化图像对照优先使用离屏渲染，逻辑检查使用 headless。常规验证不打开可见编辑器或游戏窗口，不将窗口拉到前台或占用输入焦点。辅助脚本和构建脚本也要检查：其中附带的图形启动自检仍属于图形操作。

记录渲染路径是否创建原生窗口，以及初始化、截图和退出全过程是否保持不可见。将窗口移到桌面之外，不足以证明不会闪现。使用已确认不展示窗口的路径；如果尚未具备，图像检查保留为待验证，继续独立的 headless 检查。可见交互检查单独记录，仅在明确要求时运行。

Headless 运行成功不是图像证据。图像验收必须读取真实视口像素，包含非空白正对照、故意制造显示错误的负对照，以及约定的源/目标比较。模拟和输入覆盖分别记录：冻结的静态预览不证明玩法或实际键盘事件正确。

普通 Godot 同样支持，可通过工程脚本、命令行运行和日志完成验证。Godot Agent Engine 是可选的自动化增强：持续场景会话、状态查询、输入注入、精确步进与离屏截图，可减少重复准备和个案验证脚本。效率收益应按实际任务测量，定制引擎不是迁移的前提。

对于提供场景会话的 Godot Agent Engine，可使用可选的[固定步长轨迹采集器](gameplay-traces.zh-CN.md#optional-agent-engine-collection)。它在隔离工程副本中复用原生动作注入和离屏截图。记录编辑器／API 哈希，并将结果与迁移基准引擎及导出应用的检查分开。

具体启动与捕获步骤见[不显示窗口的渲染配方](offscreen-validation.zh-CN.md)：包括 Cocos2d-x 隐藏上下文与实际渲染帧缓冲捕获、Godot Agent 场景捕获，以及普通 Godot/Web 的边界。

<a id="effective-project-settings"></a>

## 实际生效的项目设置

Godot 配置文件使用 `;` 注释，遵循 [ConfigFile 语法](https://docs.godotengine.org/en/4.6/classes/class_configfile.html)。`#` 不是配置注释；按内容不同，它可能把文本合并为错误键名，或引发解析失败，不能概括成后续所有设置总会被忽略。生成的 `project.godot` 保留版本头，诊断渲染前先核对所选引擎实际读到的值。

仓库维护的[无头设置探针](../tests/engine/check_project_settings.gd)检查独立工程副本实际的标量/Color 值，不只搜索文件文本。创建非空 `expected-settings.json`，例如：

```json
{
  "display/window/size/viewport_width": 960,
  "rendering/environment/defaults/default_clear_color": {
    "$type": "Color", "values": [0, 0, 0, 1]
  }
}
```

使用所选编辑器可执行文件和新报告路径运行：

```sh
godot --headless --path /checks/project-copy --script /tools/anything-to-godot/tests/engine/check_project_settings.gd -- /checks/expected-settings.json /checks/settings-report.json
```

要求退出码 0、`passed=true`、检查数非零及日志无错。报告保留引擎身份、工程/期望哈希和实际/期望值。拒绝已有报告，不编辑工程。不支持的期望类型失败；支持 null、布尔、数字、字符串及带类型的 Color。解析/启动也可能在写报告前失败。这验证配置，不验证像素或玩法。原生回归按需设置 `ANYTHING_TO_GODOT_TEST_GODOT` 后运行 `tests/test_project_settings_probe.py`，覆盖分号注释、错误井号注释、后续设置行为及报告保留。

<a id="release-build-behavior"></a>

## Release 构建行为

通过实际菜单和输入路径检查干净的 Release 导出：进入玩法、切换模式或场景，并在支持时重开。直接实例化场景和受控轨迹可以验证游戏状态，却可能遗漏失效的菜单回调。Debug 和 Release 结果分别记录。

GDScript 在非调试构建中不会求值 `assert` 表达式。场景切换、存档、资源加载等必要操作必须放在断言外，并通过实际执行的代码处理失败。参见 [Godot 4.6 断言定义](https://docs.godotengine.org/en/4.6/tutorials/scripting/gdscript/gdscript_basics.html#assert-keyword)。修复仅在 Release 出现的问题时，保留失败案例并验证修正后的 Release 交互，不能只重跑编辑器。

<a id="font-coverage-on-export-targets"></a>

## 导出目标的字体覆盖

画面非空不等于文字可读。清点菜单、玩法、暂停和结算页使用的文字与动态字符范围，核对导出包中实际字体的覆盖情况，包括标点和所有支持的语言。字符清单改变后，字体子集必须重新生成。

Godot 4.6 的 [SystemFont](https://docs.godotengine.org/en/4.6/classes/class_systemfont.html) 在 iOS、Linux、macOS 和 Windows 上有实现，其他平台回退到默认主题字体。Web 导出应内置许可合适的字体，并同时处理默认主题及节点的显式字体覆盖。只修改默认主题，不能替换节点已有的字体覆盖。逐一检查包含文字的界面状态在目标平台上的实际截图，并保留字体署名和许可全文。

<a id="core-checks"></a>

## 核心检查

从仓库根目录执行：

```sh
python -m unittest discover -s tests -v
python scripts/dev.py engines --json
python scripts/check_repository.py
```

离线测试覆盖 CLI 合约、类型/作用域、诊断、映射、确定性生成及输入输出隔离。参考工程需要[外部输入](validation-inputs.zh-CN.md)，缺少时报告跳过。产物、缓存和日志放在产品外。

可选的 headless 资源生命周期检查包含保留/释放引用的正反对照，以及实际私有 WAV 播放资源的清理：

```sh
python tests/check_resource_release.py --godot /path/to/godot --workspace /work/checks/resource-release
```

它使用合成音频片段、有界墙钟等待和退出诊断。该检查验证清理，不证明声音或硬件延迟正确。见[音频清理规则](migration/cross-cutting.zh-CN.md#audio)。

<a id="choose-checks-for-the-change"></a>

## 按改动选择检查

| 改动 | 必要证据 |
|---|---|
| 文档 | 链接、可运行例子、准确支持范围 |
| CLI/报告 | 成功/失败、schema、退出码、兼容性 |
| 源读取 | 固定版本的合法/损坏/不支持输入、引用与只读 |
| 转换规则 | 有效目标、正确映射、未知行为诊断和有意义回归 |
| 运行适配 | 在相关生命周期和帧阶段实际运行双方 |
| 性能 | 同环境/输入，行为保持和成本测量 |

核心测试不调用付费服务或需要凭据。引擎和模型集成显式执行，记录版本、输入、命令和结果；不可用检查保持未验证。

<a id="sourcetarget-comparisons"></a>

## 原版与目标对照

<a id="function-and-cocos2d-x-references"></a>

### 函数与 Cocos2d-x 参考

使用[代码 UI 配置](validation-inputs.zh-CN.md#cocos2dx-2048)或[物理场景](validation-inputs.zh-CN.md#official-physics)的说明。

需要时用已说明的 shim 编译原方法。原样诊断、agent 准备输入和手工移植分别记录。逻辑参考不等于源引擎运行。

<a id="creator-frame-loops"></a>

<a id="exported-reference-acceptance"></a>

### 导出参考工程验收

预备 Cocos2d-x 参考工程可在导出应用中复用同套检查。将 `tests/engine/cocos2dx_2048_checks.gd`、`tests/engine/validate_2048_export.gd` 复制到目标的 `acceptance/`，导出前添加可选 Autoload：

```ini
[autoload]
MigrationAcceptance="*res://acceptance/validate_2048_export.gd"
```

普通游玩时该节点不执行检查。带验证标志时，替换初始场景为隔离测试实例，执行与 `validate_2048.gd` 共用的棋盘、输入、菜单、存档及重启断言。提供新生成的外部 C++ 对照用例：

```sh
EXPORTED_APPLICATION --headless --fixed-fps 60 --quit-after 600 -- --migration-check --cases /work/checks/cases.json
```

要求退出 0、新写入 `godot-validation.json`、无断言失败且引擎 stderr 为空。另用独立用例文件故意改错一项预期得分，要求退出 1；超时或仅到达 `--quit-after` 不算成功。还需去掉验证标志检查正常启动。Godot 4.6.3 Release 模板没有编辑器的外部 `--script` 入口；需要此可选检查时，验证资源须保留在导出目标内。

测试存档在场景入树前指定。检查还通过实际引擎的许可/版权 API 写出 `godot-notices.json`，分发二进制时附上适用声明并保留源许可。Windows 导出/运行证据不能证明 Linux、移动端、设备输入或视觉等价。

检查实际导出模板支持的命令参数。标准模板默认禁用路径覆盖，编辑器可用的 `--script` 不一定可用；未知参数可能被静默忽略。读取 `--help` 时，只解析参数列，说明文字中提到某参数不表示支持它。使用导出包内显式启用的验证入口，并将验证副本与最终交付程序的代码、资产及构建差异绑定到报告。[命令行适用范围](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)。

验证通过 FileAccess 读取的数据在实际导出包中仍可用；按需使用 Keep File 或非资源导出过滤器。故意排除必要数据，并要求程序明确报错退出，避免仅凭编辑器成功或进程返回 0 判定通过。导入资源与原始文件的访问方式见 [FileAccess 说明](https://docs.godotengine.org/en/4.6/classes/class_fileaccess.html)。

### Creator 帧循环

```sh
python scripts/compare_creator_frame_loop.py --web /work/original-web --source /work/source --browser /path/to/browser --target /work/godot-port --godot /path/to/godot --output /work/new-frame-check
```

使用新鲜、可重复的原版轨迹和匹配目标。按 [spec 0011](../specs/0011-creator-frame-loop.zh-CN.md) 选择 `--scenario opening`、`combat` 或 `progression`。比较有序状态、计时器、输入、分数/生命、对象成员和随机决策的精确消耗。保留数值容差和离散状态精确比较。

负对照须识别错误状态、类型、数量及输入/随机带。确认实际后端和更新阶段，不从注释推断。

<a id="creator-rendering"></a>

### Creator 渲染

`scripts/compare_creator_scene_render.py` 使用同一组源/浏览器/目标/输出参数。

| 模式 | 范围 |
|---|---|
| `controlled` | 声明的静态姿态、文本夹具和结算布局 |
| `animation` | 关闭粒子，比较自动动画时钟 |
| `live` | 启用粒子，可选固定粒子输入以检查可重复性 |

见[场景图像](../specs/0012-creator-scene-images.zh-CN.md)、[字体采集](../specs/0013-creator-label-fonts.zh-CN.md)、[渲染设置](../specs/0014-creator-render-baseline.zh-CN.md)及[动画时钟](../specs/0016-creator-animation-clock.zh-CN.md)。

对齐内部分辨率和渲染设置。小文本墨迹与稀疏粒子前景独立于大区域平均值检查。保留状态门槛、PNG、指标、哈希和错误。截图可重复不等于双方相等。

部分旧图像比较工具会创建不接受焦点、非置顶的小窗口，这不满足前述不展示窗口的要求。调用前检查所选工具。内部渲染分辨率独立于窗口大小。浏览器测试使用 headless。

<a id="creator-particles-and-resources"></a>

### Creator 粒子与资源

| 检查 | 入口 |
|---|---|
| 出生参数与随机消耗 | `scripts/compare_creator_particle_births.py` / [spec 0017](../specs/0017-creator-particle-births.zh-CN.md) |
| 生命周期选择器指纹与绑定 | `scripts/compare_creator_particle_lifetimes.py` / [spec 0018](../specs/0018-creator-particle-lifetime-selectors.zh-CN.md) |
| Burst 边界与 cohort | `scripts/compare_creator_particle_bursts.py` / [spec 0022](../specs/0022-creator-particle-bursts.zh-CN.md) |
| 拉伸几何 | `scripts/compare_creator_particle_stretch.py` / [spec 0024](../specs/0024-creator-stretched-particles.zh-CN.md) |
| 出生、姿态、年龄、预热图 | `scripts/compare_creator_particle_render.py` / [粒子合约](../specs/0010-creator-native-particles.zh-CN.md) |
| 纹理 RGBA/导入设置 | `tests/engine/validate_creator_texture_pixels.gd` / [spec 0015](../specs/0015-creator-texture-pixels.zh-CN.md) |
| 深度、边界和排序 | [0019](../specs/0019-creator-particle-depth.zh-CN.md)、[0020](../specs/0020-creator-particle-bounds.zh-CN.md)、[0023](../specs/0023-creator-particle-sorting.zh-CN.md) |

参数、调度和图像分别检查。错误指纹、随机顺序、透明 RGB 和缺失几何应被对应负对照拒绝。其他检查通过时也保留失败门槛。

<a id="runtime-ui-acceptance"></a>

## 运行时 UI 验收

覆盖每个可见入口及其源目标。测试实际按钮/指针、滚动顶部/中部/底部、长按后移动、取消、空/充足/大数值以及本地化状态。

确认正确视图实际可见，等待过渡，动态赋值后检查文本、父布局和滚动范围。检查会更新静态外观节点的自定义组件。

模型断言、引擎注入、OS 指针和设备验收分别声明。转换了 prefab 或存在隐藏视图不等于视觉验收。

<a id="whole-game-acceptance"></a>

## 整游戏验收

比较入口、游玩、推进、失败、重启和退出。包含相关帧率、生命周期、存档重载、清理及依赖失败。诊断差异前先对齐分辨率和源设置。

玩法状态、回调顺序与所有权需显式比较。给数值容差依据，单独记录细微显示差异。不静默降低已有门槛，不把逻辑失败归为装饰问题。

<a id="report-and-reproduce"></a>

## 报告与复现

结果分为 `passed`（通过）、`within-tolerance`（容差内通过）、`unverified`（未验证）、`failed`（失败）。只有相关版本定义、单位/设置和最小语义检查已确认，且所有既定数值/图像门槛均满足时，才使用“容差内通过”。记录实测误差、原有阈值、适用范围及复现证据；这些已接受的残余差异不阻塞该范围。不能看到失败后再提高阈值。离散玩法结果、事件顺序及未解决的语义差异仍是失败，缺少证据仍是未验证。

诊断结果与项目验收决定分开保存。语义检查完成后，项目负责人可以接受限定范围的残余显示差异或不稳定物理模拟的波动。记录决定、原因、实测范围、受影响的状态和结果，以及仍失败或未运行的诊断。保留原始结果；接受差异不代表精确比较通过。如需改用基于玩法结果的标准，应在新一轮验收前确定。没有评估玩法影响时，验收仍待定；逻辑错误不能通过这种方式豁免。

报告绑定源、目标和测试版本/哈希。保留命令、环境、控制、结果和不支持项，分清生成、导入、执行与行为比较。

CI 见 [checks.yml（英文提交模板）](../.github/workflows/checks.yml)，本地通过不证明远程运行。打包改动还需仓库外安装/调用检查，见[参考验收](examples.zh-CN.md)和[贡献](../CONTRIBUTING.zh-CN.md)。

<a id="inherited-ui-and-legacy-sdk-regression-checks"></a>

## 继承 UI 与旧版 SDK 回归检查

使用指定的 Godot 编辑器运行最小合成继承 Control 夹具：

```powershell
$env:ANYTHING_TO_GODOT_TEST_GODOT = "C:/tools/godot.exe"
python -m unittest discover -s tests -p test_exported_ui_layout.py -v
$env:ANYTHING_TO_GODOT_TEST_CMAKE = "C:/tools/cmake.exe"
python -m unittest discover -s tests -p test_cocos_legacy_linking.py -v
```

UI 检查导入最小基类／派生场景，核对位置、尺寸和布局设置，再导出新的 PCK，通过 `--main-pack` 重复检查。另一个故意改错位置的包必须失败。所有引擎调用都使用 headless 模式。夹具只检查序列化的继承布局；具体应用的动画、输入、渲染和其他导出平台仍需单独验证。

CMake 检查使用合成目标和库标记执行维护中的旧版适配：Bullet 的两个配置必须存在；移除不兼容旧库时保留选定 ABI 和无关库；现代分支不附加旧版音频选项。这些是配置检查，不是 SDK 编译或物理验收。CMake 从显式环境变量或 PATH 选择，缺少可选工具时对应测试跳过。临时工程在外部创建并清理。
