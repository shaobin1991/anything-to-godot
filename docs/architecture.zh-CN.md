<a id="architecture"></a>

# 架构

[English](architecture.md) | 简体中文

Anything to Godot 为源码游戏工程提供 Python CLI 和迁移 skill。源只读，输出独立。CLI 无第三方运行依赖，不直接调用模型。

迁移 skill 和版本化语义对照指导玩法适配。确定性转换器处理合约范围内的资产，验证工具检查源／目标行为。

<a id="technology"></a>

## 技术组成

[可重复验证计划](validation-workflows.zh-CN.md)串联声明的检查，保留失败日志，并复用未变化的成功阶段。

- **Python 3.11+**：CLI、工程检查和确定性生成；核心命令使用标准库。
- **Godot、GDScript 与原生场景**：提供可编辑的输出和运行时适配。
- **Unidot 与 UnrealToGodot 适配层**：可选外部资产转换，提供固定版本下载、完整性校验及许可保留。
- **Unity 原生 C# 编辑器接口与 Unreal Python 接口**：在临时副本中提取源场景、组件、引用和入口上下文。
- **可移植的 agent skill**：指导用户现有的编程 agent 选择上下文、执行工具和补充适配。

<a id="implemented-commands"></a>

## 已实现命令

| 位置 | 职责 |
|---|---|
| `src/anything_to_godot/` | CLI、格式检查与限定转换核心 |
| `src/anything_to_godot/runtime/` | 生成工程可复用的 Godot 运行时模块 |
| `scripts/` | 源码发行的准备、外部工具接入与验证辅助脚本 |
| `skills/anything-to-godot/` | 可安装的 Agent 入口与按需执行参考 |
| `tests/` | 回归夹具、单元检查与显式引擎检查 |
| `docs/migration/`、`specs/` | 版本化语义知识与可测试合约 |

当前执行接口是 CLI 与源码辅助脚本；skill 指导宿主调用它们。项目未提供迁移 MCP 服务或 Godot 编辑器插件。


| 命令 | 职责 | 输出 |
|---|---|---|
| `engines` / `engines --json` | 报告候选引擎及参考配置 | 文本或版本化 JSON |
| `migrate-sample cocos2dx-2048` | 核对固定源并准备参考移植 | Godot 工程、源许可与报告 |
| `run-sample cocos2dx-2048` | 准备固定适配，用新编译的原版逻辑检查，可选 Web 导出 | 干净工程、独立检查／Web 和阶段报告 |
| `inspect-creator` | 检查支持的 Creator 3.x/2.4.x 元数据与引用 | 版本化资产、脚本和文档清单 |
| `inspect-cocos2dx` | 整理原始限定方法／类上下文 | 原始源码、摘要、位置和限定上下文 |
| `draft-creator2d` | 生成支持的 Creator 2.4 静态场景 | 2D 场景、SpriteFrame 清单、映射和诊断 |
| `inspect-laya` / `draft-laya2d` | 整理 LayaAir 3.x 并生成限定静态 UI／2D 草稿 | 版本化文档、PNG、原生场景、映射和诊断 |
| `draft-laya-ui` | 适配 LayaAir 1.7.19.1beta .ui 格式 | 静态场景、原始 UI、源映射与诊断 |
| `inspect-egret` / `convert-egret-assets` | 整理 Egret 5.x 工程并转换支持的图片／图集 | 工程清单、Sprite2D／AtlasTexture 与报告 |
| `convert-egret-exml` | 转换支持的 EUI／EXML 静态皮肤和状态 | 可编辑 Control 场景、状态资产与源部件映射 |
| `inspect-unity` / `inspect-unreal` | 在临时副本中通过源编辑器提取选定场景／地图 | 脚本、组件、引用、默认类及依赖上下文 |
| `draft-unity-scene` | 根据匹配的原生上下文生成静态场景 | Sprite／UI 场景、资源映射及未转换组件诊断 |
| `skill install/update/check` | 为[支持的宿主](agent-skill.zh-CN.md#installation-and-invocation)管理一份共享 skill | JSON 文件状态与受管哈希记录；不调用宿主或模型 |

精确合约见 [CLI](cli.zh-CN.md) 与[规范](../specs/README.zh-CN.md)。准备参考配置不等于翻译任意 C++ 或声明引擎全面兼容。

扩展指南：[源引擎接入](../adapters/README.zh-CN.md)和[产品接口](../frontends/README.zh-CN.md)。它们说明扩展边界，不代表已安装的额外插件。

<a id="implementation-boundaries"></a>

## 实现边界

以下源码脚本提供外部依赖管理、资产导入及轨迹比较：

| 工具 | 职责 |
|---|---|
| `engine_tools.py` | 只读发现依赖，或获取并校验固定外部转换器，保留许可 |
| `collect_agent_trace.py` | 通过单独提供的 Godot Agent Engine 采集固定帧节点状态及可选离屏 PNG；采集与行为比较分别验收 |
| `run_validation_plan.py` | 执行可信检查阶段，校验结果回执，并复用通过内容检查的检查点 |
| `import_engine_assets.py` / `.gd` | 隔离调用 Unidot 或 UnrealToGodot，核对回执/错误并交付新资产输出 |
| `compare_gameplay_trace.py` | 对照独立有序观察，默认精确，仅显式数值字段可近似 |

原生检查由 `inspect_unity_context.py` 配合 `UnityMigrationContext.cs`，以及 `inspect_unreal_context.py` 配合 `export_unreal_context.py` 实现。它们需要可信工程及匹配的已安装编辑器，不翻译玩法、不编译缺失模块，也不解析所有运行时入口覆盖。Agent 将上下文与原源码及版本规则结合使用，参见[外部引擎合约](external-engine-assets.zh-CN.md)和[玩法验证](gameplay-traces.zh-CN.md)。

`src/anything_to_godot/cli.py` 处理参数、退出码和 JSON；`samples.py` 校验哈希并从外部配置准备输出。

`creator_inspection.py` 不执行源脚本，检查版本元数据及序列化引用。`creator2d.py` 依据清单生成静态场景和 frame 清单。Creator 3.3 的 prefab、网格、动画和场景工具使用另行导入的数据。可复用 Godot 适配器在 `src/anything_to_godot/runtime/`，由准备脚本结合源配置组装。

[迁移 skill（英文 agent 执行文件）](../skills/anything-to-godot/SKILL.md)指导现有 agent 使用实际命令和相关知识，附带资料提供合约及修正/验证流程。宿主按需读文件和执行工具；项目未提供自动上下文索引、检索服务或独立编排运行时。见[安装说明](agent-skill.zh-CN.md)。

`laya_inspection.py` 离线整理 LayaAir 3.x 元数据、UUID、场景文档及脚本文本提示；`laya2d.py` 从清单生成限定范围的 Godot 静态场景。已安装 CLI 的 `inspect-laya` 与 `draft-laya2d` 共用源／输出隔离和原子暂存约束，均不执行源玩法。

`laya_legacy_ui.py` 将限定版本的 .ui 格式适配到 `laya2d.py` 的共享静态生成器。`egret.py` 检查工程及 RES 资源并转换图片／图集；`egret_exml.py` 复用资源输出静态皮肤与状态，不生成自动状态控制器。`project_paths.py` 提供共享路径隔离与输入检查。

`sample_pipeline.py` 连接预制适配、包内原版逻辑提取／用例生成、headless 目标检查、错误对照及可选干净 Web 导出。wheel 从 `tests/engine` 中维护的脚本派生检查包。参见[参考工程流水线](sample-pipeline.zh-CN.md)。

`cocos_inspection.py` 提供有限词法屏蔽、限定方法／类证据及安全整数常量求值，保留原始源码、位置、摘要与源许可；不生成玩法代码，也不提供完整 C++ AST。

<a id="artifacts-and-verification"></a>

## 产物与验证

输出保留源引用、映射、不支持项和差异。`generated` 只表示草稿生成完成；Godot 解析、运行和行为比较单独检查。源或目标变化会使已有验证失效。

离线测试覆盖只读输入、输出隔离和资产生成合约；引擎检查独立比较原版逻辑与目标行为。局部逻辑不能证明完整游戏或视觉一致。

<a id="migration-knowledge-and-source-attribution"></a>

## 知识与来源

[迁移知识](migration/README.zh-CN.md)保留版本、源/目标位置、API 对应、实现、陷阱和覆盖范围。引擎 API 对照用于指导源码适配。

固定夹具保留上游许可及哈希；生成参考工程保留必要声明。见[第三方使用](third-party.zh-CN.md)与[测试](testing.zh-CN.md)。
