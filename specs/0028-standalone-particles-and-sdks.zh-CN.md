<a id="standalone-gravity-particles-and-platform-adapters"></a>

# 独立粒子资产与平台适配器

[English](0028-standalone-particles-and-sdks.md) | 简体中文

状态：辅助工具提取已实现；目标运行及设备验证待完成。

<a id="contract"></a>

## 合约

- 输入：支持的 Cocos2d-x 重力／半径模式粒子 plist 目录、现有 Godot 工程中已准备的外部纹理；平台适配器安装需要现有 Godot 工程及显式 SDK 缓存。
- 输出：可编辑 `.tres`、`.tscn`，分离的源基线/JSON，自有粒子运行时；服务适配器、设置、版本锁，以及可选的校验和验证上游 SDK 插件。
- 入口：`scripts/convert_cocos_particles.py`、`scripts/prepare_platform_services.py`、`scripts/install_platform_sdks.py`。参见[用法与映射](../docs/standalone-tools.zh-CN.md)。
- 源工程只读。可编辑资产仅首次初始化，修改过的运行时/服务文件被拒绝覆盖。生成的粒子基线和描述文件可刷新。
- 尚未覆盖：Particle Designer configName 命名格式、非 PNG 内嵌纹理、任意混合因子、自动玩法重写、Creator 粒子转换、已有平台壳调用自动升级、移动导出自动化。内嵌 PNG 回退采用有界解码，拒绝覆盖已修改的目标文件。

<a id="acceptance"></a>

## 验收

转换器对有效但尚无实现的功能（Particle Designer 命名格式、混合因子、内嵌纹理格式）返回退出码 3，JSON 包含 `status: uncovered` 和 `reason_code`。无效粒子输入使用退出码 2、`status: invalid_input`；执行失败仍作为错误。验证报告分别记录 `uncovered` 和 `invalid_inputs`。`passed` 仅表示已覆盖资产的检查通过；存在未覆盖或无效资产时，`coverage_complete` 为 false。这些状态均不代表 Godot 的能力缺口。

`scripts/validate_cocos_particle_assets.py` 在自有固定目录中用指定 Godot 检查生成场景/资源，无论成功失败都清理临时内容。报告区分未覆盖资产、无效输入、执行错误与原生检查；源轨迹及视觉等价另验。测试覆盖清理、并发拒绝、输入保护、临时目录重定向、内嵌数据边界、源隔离和保留编辑。参见[工作目录及参数合约](../docs/standalone-tools.zh-CN.md#fixed-validation-workspace)。

`tests/test_standalone_tools.py` 使用非游戏专属名称的合成重力／半径 plist，检查生成资产、保留编辑、不支持模式拒绝、服务准备幂等，以及 SDK 路径穿越/覆盖拒绝。既有仓库测试仍须满足。SDK 安装验证固定发布哈希；目标应用独立验证渲染效果和供应商回调。

独立适配器的原生 SDK 集成尚未验证；桌面 mock 不代表设备支持。原生 SDK 模板固定为 Godot 4.7.2。Android/iOS 导出、真实请求、聚合竞价、GameKit、同意/ATT 表单未验证。

<a id="ownership"></a>

## 所有权

旧临时目录可通过 `scripts/cleanup_workspace.py plan --root ROOT --disposable RELATIVE_DIRECTORY --protect INPUT --report PLAN` 显式盘点。schema-v1 清单记录保护路径、完整 SHA-256 文件摘要、空目录及逻辑字节数。`apply --plan PLAN --receipt RECEIPT` 在删除前拒绝清单变化、路径重定向、目标重叠及保护路径重叠，随后记录完成项或部分失败。执行前停止写入；工具不自动判断内容可否删除，也不提供并发保证。两条命令失败都返回非零。参见[清理用法](../docs/standalone-tools.zh-CN.md#review-disposable-copies)。

自有源码位于 `src/anything_to_godot/runtime/`；辅助工具仍是源码目录入口，不在通用 CLI 内。SDK 源码/二进制、参考游戏和证据留在外部。保留上游许可及 Cocos 粒子 MIT 声明。既有桌面激励视频壳仍是独立接口。
