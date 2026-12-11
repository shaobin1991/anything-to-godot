<a id="particle-assets-and-platform-adapters"></a>

# 粒子资产与平台适配器

[English](standalone-tools.md) | 简体中文

这些源码目录辅助工具可独立于整游戏迁移使用，需要 Python 3.11+，不自动翻译玩法调用。输入只读，输出使用独立 Godot 工程。

<a id="cocos2d-x-particle-plists"></a>

## Cocos2d-x 粒子 plist

先在现有目标工程中准备引用的外部纹理，再从 anything-to-godot 源码目录运行：

```sh
python scripts/convert_cocos_particles.py --source /source/effects --project /target/Godot --textures /target/Godot/assets/effects
```

输出包括 `data/particles.json`、`effects/source/` 中的生成基线、可编辑的 `effects/<source-name>.tres`、`.tscn`，以及 `cocos_particles/` 运行时。可实例化场景或调用 `CocosParticles.from_preset(resource)`。Inspector 提供生命周期、发射、尺寸、颜色、自旋、重力和编辑器预览。多实例共享资源时也共享修改；逐实例修改需使用 Make Unique。

重跑更新描述文件和基线，保留已有可编辑场景与资源。加 `--check` 只比较描述和基线，不写入。本地修改过的运行时文件会使转换失败，不会被覆盖。比较新基线，再人工合并所需修改到可编辑资源。

重力模式的运行范围限定为 Cocos2d-x 3.13.1 的以下行为：发射时序、独立随机偏差、带符号速度、源随机批处理及坐标/混合转换。仅接受 GL 混合对 `(ONE, ONE_MINUS_SRC_ALPHA)` 和 `(SRC_ALPHA, ONE)`，基本半径模式已支持（Cocos2d-x 3.16 受控数值验证），包括半径插值、-1 哨兵、角速度、方差、Y 翻转和连续发射；configName 命名模式仍未覆盖，数值检查不证明独立渲染像素等价。外部纹理保留源文件基本名；缺失时将 base64 gzip/zlib 内嵌 PNG 解码到目标纹理目录的 `_embedded/<effect>.png`。单图解码上限 64 MiB，损坏、截断或尾随数据属于无效输入，非 PNG 格式尚未覆盖，不覆盖已修改的解码纹理。这是自定义、可编辑的 Node2D 模拟，不是 GPUParticles2D 转换，也不是通用 Creator 粒子导入器。其他版本的运行行为需单独验证，运行时保留 `PARTICLE-NOTICE.txt`。

<a id="plist-position-and-parameter-rules"></a>

### Plist 位置与参数规则

ID：`cocos2dx.particle.plist-position`。[3.13.1 加载器](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.13.1/cocos/2d/CCParticleSystem.cpp)将 plist 的 `sourcePositionx/y` 应用于发射器节点。新场景及 `CocosParticles.from_preset` 按 `(x,-y)` 初始化位置。重跑保留已有可编辑场景的人工位置；旧版转换产生的场景需人工补位置。之后修改 preset 不覆盖节点摆放。本规则不覆盖 Creator 或 Cocos2d-x 3.17.2 非默认 `sourcePositionCompatible=false`。

ID：`cocos2dx.particle.plist-parameters`。保留带符号的方差、尺寸/时长输入，以及超出 Inspector 提示范围的正生命周期/容量。先按源方差采样尺寸，再限制结果粒子尺寸；只有结束尺寸 -1 表示保留初始尺寸，只有 duration=-1 表示持续发射；提示范围不能静默改变导入行为。省略的旋转字段默认为零，与 [Cocos Value 数值默认值](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCValue.cpp)一致。内嵌纹理回退依据[官方加载器](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCParticleSystem.cpp)，当前仅支持 PNG。

这些规则有官方源码定义及原生资产/配置检查，包含 Cocos2d-x 3.17.2 cpp-tests 的 plist。该证据不证明 3.17.2 运动、随机流、混合或渲染图像等价。

<a id="fixed-validation-workspace"></a>

### 固定验证工作目录

```sh
python scripts/validate_cocos_particle_assets.py --source /source/Particles --textures /source/Images --godot /tools/godot --workspace /work/checks/cocos-particles
```

无界面检查会复制输入、转换支持的效果、调用 Godot 导入，检查场景/构造位置及资源参数，再推进粒子检查有限数值和容量。未覆盖项与无效输入分别报告；未覆盖表示转换器尚无对应实现，不表示 Godot 缺少该能力，转换器意外错误使整次验证失败。这是资产/配置检查，不是源轨迹或图像比较。

使用一个固定外部目录。工具仅接管空目录或带自身所有权标记的目录，拒绝与源/纹理/产品目录重叠，并阻止并发使用。`work/` 内的生成工程和导入缓存无论成功失败都清理，下次运行也清除中断留下的已拥有临时内容。只保留最新 `report.json`、实际生成时的 `engine.json`，以及 `stdout.log`/`stderr.log`。不要把人工成果放入临时目录；已有用户工程不属于清理对象。独立转换器仍保留可编辑输出，不自动删除。

<a id="review-disposable-copies"></a>

### 核对临时副本

清单报告与回执必须使用受保护输入及删除目标之外的新路径。首次写入不覆盖已有文件；后续回执更新要求内容摘要仍匹配工具上次写入，临时写入使用唯一文件，不使用共享的 `.tmp` 名称。

旧脚本可能保留了临时工程副本。先明确目录并审阅盘点结果，停止写入后再执行清理：

```sh
python scripts/cleanup_workspace.py plan --root /work/migration --disposable evidence/old-run/project --protect /source/game --protect /target/game --report /work/cleanup-plan.json
python scripts/cleanup_workspace.py apply --plan /work/cleanup-plan.json --receipt /work/cleanup-receipt.json
```

盘点只记录路径、文件摘要和逻辑字节数。执行时先核对完整清单，拒绝内容变化、保护路径重叠及符号链接/junction，并记录部分失败。清单和回执必须放在删除范围外。哪些内容可删除由操作者判断，工具不能识别人工修改或未使用的依赖。先停止写入；此可信本地工具不能防御恶意并发文件系统变更。压缩文件实际释放空间可能小于逻辑大小。

新脚本应使用 `validation_workspace()` 管理生成工程和导入缓存，成功失败都清理。每项检查复用一个临时目录，单独保留最新成功证据及有用的失败诊断。源输入、人工成果、截图和报告放在临时目录外，不把时间戳命名的完整工程副本不断积累为证据。

<a id="admob-mediation-and-game-center"></a>

## AdMob Mediation 与 Game Center

```sh
python scripts/prepare_platform_services.py --project /target/Godot
python scripts/install_platform_sdks.py --project /target/Godot --cache /external/sdk-cache
```

第一条命令将自有适配器与可编辑设置复制到 `services/`，拒绝已有且内容不同的文件。第二条下载固定上游版本、验证 SHA-256 并安装插件。anything-to-godot 不捆绑 SDK 源码、二进制或缓存；安装需要网络和外部缓存。版本与本地兼容性调整记录在 `services/dependencies.lock.json`。原生模板固定为 Godot 4.7.2，其他导出版本未验证。

启用已安装的 AdMob 编辑器插件，iOS 还需 Game Center Export 插件。在 Project Settings 设置各平台 AdMob **App ID**（含 `~`），在 `services/service_settings.tres` 配置广告单元 ID（含 `/`）和排行榜 ID。默认启用测试广告。Windows 桌面 mock 需显式启用，不发送真实请求。macOS 上重跑安装器以安装/激活 Game Center 原生扩展；非 macOS 安装推迟此扩展。

将 `services/platform_services.gd` 挂到应用拥有的常驻 Node；回调待处理期间保持所有者存活。按以下接口接入源调用：

| 源职责 | 目标适配器 |
|---|---|
| 初始化广告 | 服务 `_ready()` 处理同意流程、初始化及预加载 |
| 继续前插屏 | `try_interstitial(callback)`；返回 false 时立即继续 |
| 激励广告 | `try_rewarded()` 和 `reward_earned`；仅奖励信号允许发奖 |
| 横幅布局 | `banner_pixels_changed` |
| 保存/提交最高分 | 先本地保存，再 `submit_best(score)` |
| 原生排行榜 | `show_leaderboard()` |

AdMob Mediation 需要配置聚合组并安装广告网络适配器；一个 AdMob ID 不会配置其他网络。供应商逻辑放在继承 `GameAdsBackend` 的适配器内，不用 SDK 回调替代游戏计分或进度。奖励回调去重，仅关闭广告不能发奖。UMP 同意处理不代表已满足 ATT 或商店隐私要求。

Android 需要 JDK、Android SDK、匹配的 Godot 导出模板及 Gradle 导出。iOS 需要 macOS/Xcode、签名、Game Center entitlement 和 App Store Connect 排行榜。发布前在设备验证同意流程、真实测试广告、回调、横幅几何和 GameKit。

<a id="dependencies-and-validation-boundaries"></a>

## 依赖与验证边界

- Poing Studios [AdMob v5.1.0](https://github.com/poingstudios/godot-admob-plugin/releases/tag/v5.1.0)，MIT。安装器保留许可，并给两个编辑器辅助脚本添加 `@static_unload`，记录在 lock 中。
- [GameCenterKit v1.0.1](https://github.com/keremvatandas/godot-ios-gamecenter/releases/tag/v1.0.1)，MIT。安装器保留许可；Google、Apple 及聚合 SDK 条款另外适用。
- 粒子运行时源码来源与 MIT 声明随代码保留，不包含游戏纹理。

通过源码辅助脚本使用这些工具。运行离线测试，并在 Godot 中检查生成资产；粒子数值、画面与服务回调分别验收。桌面 mock 不能证明移动构建、真实广告聚合、GameKit 或原生隐私表单可用，这些集成仍需设备验证。
