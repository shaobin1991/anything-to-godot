<a id="external-validation-inputs"></a>

# 外部验证输入

[English](validation-inputs.md) | 简体中文

产品包含工具源码、技术合约、API 对照和可复用测试。源游戏、预备玩法模板、参考移植、SDK 和运行产物属于外部输入，不随 Python 包分发。

<a id="configure-inputs"></a>

## 配置输入

预备参考命令需要调用者提供模板、清单及源游戏。这些文件不随安装包分发，仅下载上游游戏源码不足以运行。该变量只配置可选参考检查，普通工程检查和资产转换不需要它。

已有匹配输入时，将 `ANYTHING_TO_GODOT_VALIDATION_ROOT` 指向以下结构的目录：

```text
validation/
  samples/
    cocos2dx-2048/source/
    official-physics/
    creator-airplane/
  profiles/
    cocos2dx_2048/
```

PowerShell：

```powershell
$env:ANYTHING_TO_GODOT_VALIDATION_ROOT = 'D:/validation'
```

POSIX shell：

```sh
export ANYTHING_TO_GODOT_VALIDATION_ROOT=/work/validation
```

该变量只供读取预备参考配置的命令使用，`engines`、`inspect-creator` 不需要。解析器要求输入已存在，拒绝逃出根目录的路径。配置命令缺少输入会报错；配置后仍核对哈希与许可，不自动下载文件。

源、输出、构建、包和缓存均放在产品外。输出独立于源且使用新路径。`tests/fixtures/` 的小型合成数据是正式回归夹具，不是整游戏。

## Cocos2dx 2048

参考配置使用外部 `profiles/cocos2dx_2048/{source.json,project.godot,Main.tscn,game.gd,board.gd}`，调用者提供匹配清单的源及 `LICENSE`。固定来源为 `dzzhyk/2048_Game-Cocos2d-x`，commit `136e44d521f836a1f96351e433d275b1ab86c2c8`。保留 MIT 与文件头，见[行为合约](../specs/0002-cocos2dx-2048-code-mvp.zh-CN.md)及[验证范围](validation/cocos2dx-2048.zh-CN.md)。

带验证的[参考工程流水线](sample-pipeline.zh-CN.md)复用 Cocos2dx 2048 配置。Web 导出额外需要调用者提供 `profiles/cocos2dx_2048/web-font.ttf` 与 `WEB_FONT_LICENSE.txt`，并确保权限及字形覆盖。字体仍是外部输入，安装包不下载或携带游戏字体。

<a id="official-physics"></a>

## 官方物理

外部 `samples/official-physics/` 含 `source.json`、`reference.json`、`source/` 下的代码/图片/许可，以及 `godot/` 参考工程。源为 Cocos2d-x 3.17.2，commit `1528ea01d2749b4ef65e97f79cffa6135fe13c4d`。准备与原生宿主工具依赖这些输入，见[合约](../specs/0006-official-physics.zh-CN.md)和[物理映射](migration/cocos2dx-physics.zh-CN.md)。

<a id="creator-airplane"></a>

## Creator 飞机教程

区分原始仓库根目录和已导入 Creator 工程。比较脚本的 --source 指向包含 LICENSE 和 airplane/ 的仓库根目录；准备脚本的 --project 指向包含 package.json、assets/、library/ 的导入工程。两者可以是不同目录。保留固定哈希校验，不要通过向不完整输入补文件来绕过源校验。

外部 `samples/creator-airplane/` 含 `source.json` 及带署名模板 `godot/{game.gd,actor.gd,SOURCE_LICENSE.txt}`。源为 `cocos/cocos-tutorial-airplane`，commit `2aa02adc51144327a163356f019a77560eb04460`。调用者提供匹配的 Creator 3.3.2 已导入工程和检查结果，浏览器对照还需独立原版 Web 构建。模板是预先手工移植，不是通用 TypeScript 翻译。见[玩法合约](../specs/0009-creator-tutorial-gameplay.zh-CN.md)和 [Creator 映射](migration/cocos-creator.zh-CN.md)。

## 执行检查

从源码目录运行，避免写入字节码或日志：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -v
```

PowerShell 先设置 `$env:PYTHONDONTWRITEBYTECODE='1'`，再执行同一 Python 命令。工程准备合约测试通过 `tests/fixture_inputs.py` 自行生成小型源、清单与模板，无需该环境变量；验证确定性复制、哈希拒绝、源保留与输出隔离，不代表历史游戏行为等价。目录重定向测试在 Windows 使用真实 junction，在 POSIX 使用目录符号链接。引擎/浏览器检查仍需显式执行，并提供声明的引擎、资产和新路径。跳过不是验证证据。

<a id="layaair-official-reference"></a>

## LayaAir 官方参考

LayaAir 官方参考不是内置 `migrate-sample` 配置。源码来源、引擎版本和检查范围见[参考说明](validation/laya-snake.zh-CN.md)。安装包不提供该案例的移植工程或专用验证脚本。
