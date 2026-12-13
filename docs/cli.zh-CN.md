<a id="cli-reference"></a>

# CLI 参考

[English](cli.md) | 简体中文

当前开发版本：0.1.0。已安装时用 anything-to-godot；未安装时将其替换为 python scripts/dev.py。命令参数的 --help 是实际接口依据。

| 命令 | 输出与含义 |
|---|---|
| `anything-to-godot --help` | 现有子命令和帮助 |
| `anything-to-godot --version` | 工具名与开发版本 |
| `anything-to-godot engines` | 人类可读的候选状态列表 |
| `anything-to-godot engines --json` | 结构化候选状态报告 |
| `anything-to-godot migrate-sample cocos2dx-2048 --source DIR --output NEW_DIR` | 校验固定样例源码，生成已移植的代码模式 Godot 工程和报告 |
| `anything-to-godot run-sample cocos2dx-2048 --source DIR --output NEW_DIR --workspace DIR --godot EXE --cxx EXE [--export-web]` | 准备、新编译原版逻辑、检查目标及可选导出 Web；[范围](sample-pipeline.zh-CN.md) |
| `anything-to-godot inspect-creator --source DIR --output NEW_DIR` | 只读检查 Creator 3.x 或 2.4.x 工程，保留 UUID、序列化文档、源哈希和未解析引用 |
| `anything-to-godot draft-creator2d --source DIR --output NEW_DIR` | 从 Creator 2.4.x 生成静态 Godot 2D 场景草稿、资源和节点映射；不执行脚本或绑定玩法 |
| `anything-to-godot inspect-laya --source DIR --output NEW_DIR` | 离线 LayaAir 3.x 清点，不执行引擎 |
| `anything-to-godot inspect-egret --source DIR --output NEW_DIR` | 离线 Egret 5.x 入口／资源／分组及源码文本上下文 |
| `anything-to-godot convert-egret-assets --source DIR --output NEW_DIR` | 可编辑 PNG／JPEG Sprite2D 与使用 PNG 的未旋转 AtlasTexture 资产；[范围](egret-workflow.zh-CN.md) |
| `anything-to-godot convert-egret-exml --source DIR --exml resource/skins/View.exml --output NEW_DIR` | 静态 EUI 皮肤／UI 及状态场景，可用 --width／--height 指定宿主尺寸；[范围](egret-exml.zh-CN.md) |
| `anything-to-godot inspect-cocos2dx --source DIR --output NEW_DIR` | 离线源码／方法上下文，无需预制配置，不转换玩法；[指南](cocos-source-inspection.zh-CN.md) |
| `anything-to-godot draft-laya2d --source DIR --scene assets/Scene.ls --output NEW_DIR` | 原生静态 2D 场景及诊断，不转换玩法 |
| `anything-to-godot draft-laya-ui --source DIR --scene laya/pages/View.ui --source-version 1.7.19.1beta --output NEW_DIR` | 旧版 .ui 格式适配层，复用静态生成器；[范围](laya-legacy-ui.zh-CN.md) |
| `anything-to-godot skill install --agent codex --user` | 安装共享 skill；另有 update/check，支持 [支持的宿主](agent-skill.zh-CN.md#installation-and-invocation)、工作区／自定义目录及预览 |
| `anything-to-godot inspect-unity --source DIR --unity EXE --scene Assets/Main.unity --output NEW_DIR --workspace DIR` | 在一次性副本中通过本地 Unity 提取上下文；可重复 --scene，支持 --ui |
| `anything-to-godot draft-unity-scene --source DIR --context FILE --scene Assets/Main.unity --output NEW_DIR --workspace DIR` | 使用匹配源码哈希的上下文生成静态 Sprite 场景；支持 --camera、--ui，不转换玩法 |
| `anything-to-godot inspect-unreal --project FILE.uproject --unreal EXE --map /Game/Main --output NEW_DIR --workspace DIR` | 在一次性副本中通过本地 Unreal 提取选定地图上下文；可重复 --map |
| `anything-to-godot export --project DIR --workspace DIR --editor EXE --platform windows --debug` | 将 Godot 工程导出到[固定目录](workspace-cleanup.zh-CN.md#managed-exports)。支持 Windows、Web 和 Android，发布构建用 `--release` 替换 `--debug` |
| `anything-to-godot clean plan --root DIR --disposable PATH [--protect PATH] --report FILE` | 生成清理计划，不删除文件。可重复指定清理目标和保护路径 |
| `anything-to-godot clean apply --plan FILE --receipt FILE` | 按已审阅的计划复核并删除内容未变的文件或目录，写入清理回执 |

`draft-unity2d` 是 `draft-unity-scene` 的别名，参数和行为相同，均在已说明的范围内生成静态 Sprite／UI 场景。

JSON 顶层包含 schema_version=1 和 engines 数组；每项包含 id、name、status、conversion_available。当前 id 为 unity、unreal、cocos-creator、cocos2d-x、layaair、egret；六项均为 status=partial；cli_workflows 列出实际可用命令，conversion_available=false 仅表示通用整工程转换尚未实现。

Egret 列出 `inspect-egret`、`convert-egret-assets` 和 `convert-egret-exml`，提供离线上下文、图片资产及限定静态 EUI 皮肤，不翻译 TypeScript／玩法。见[资源](egret-workflow.zh-CN.md)及 [EXML](egret-exml.zh-CN.md)。

LayaAir 为 `partial`，`inspection_available=true`，`cli_workflows=["inspect-laya", "draft-laya2d", "draft-laya-ui"]` 分别提供 3.x 检查／静态草稿及限定旧版 UI 适配。见 [LayaAir 检查](laya-inspection.zh-CN.md)及[旧版 UI](laya-legacy-ui.zh-CN.md)。

报告另含 sample_profiles，列出可用的样例专用配置；这不改变通用引擎转换状态。机器调用应解析字段，不依赖排版或引擎列表顺序。--json 及 migrate-sample 成功时 stdout 仅包含 JSON，不混入进度日志。发生失败必须先检查退出码，不能把残缺输出当成功结果。

能力发现列出核心 CLI 命令；[外部 Unity/Unreal 资产辅助工具](external-engine-assets.zh-CN.md)是独立源码发行脚本，不作为核心整工程转换器展示。

核心 CLI 退出码：0 为完成，1 为输入／输出或执行错误，2 为用法错误。错误诊断写入 stderr；未知命令不生成输出。源码辅助工具遵循各自合约。

命令不调用模型。原生检查命令需要用户提供本地编辑器，并会在一次性副本中执行可信源工程的导入、包管理和编辑器代码；它们不自动安装编辑器，不保证离线。其他核心命令不联网或启动来源引擎。场景和资产生成命令只写入新目录。`run-sample` 调用指定的编译器和无界面 Godot，不运行原生 Cocos 引擎。`export` 调用指定的 Godot 编辑器，可替换内容未变的托管构建。见 [spec 0001](../specs/0001-cli-bootstrap.zh-CN.md)、[spec 0002](../specs/0002-cocos2dx-2048-code-mvp.zh-CN.md)及[样例说明](validation-inputs.zh-CN.md#cocos2dx-2048)。

Unity/Unreal 原生检查及 Unity 静态草稿随 wheel 安装。在源码目录中，也可通过 `scripts/inspect_unity_context.py`、`scripts/inspect_unreal_context.py` 和 `scripts/draft_unity_sprites.py` 使用这些工具。原生检查只适用于可信工程；输出目录必须是新目录，固定工作目录的临时 `work/` 会自动清理。

Skill 管理必须选择 `--user`、`--project DIR` 或 `--destination FULL_SKILL_DIR` 之一。安装／更新支持 `--dry-run`。文件状态与运行验证分开记录；JSON 状态、定制保护与退出码见 [skill 管理](agent-skill.zh-CN.md#updates-and-local-changes)。
