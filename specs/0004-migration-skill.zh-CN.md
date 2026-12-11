<a id="0004-migration-skill"></a>

# 0004 迁移 skill

[English](0004-migration-skill.md) | 简体中文

状态：已实现。使用现有 CLI 与仓库知识的可移植 skill，不增加转换器或模型循环。

<a id="problem-and-scope"></a>

## 问题与范围

提供小入口，将请求导航到实际工具与版本知识，覆盖限定源码检查、规则选择、资产转换、agent 玩法适配和独立验证。转换器未覆盖时，仍可在授权范围内依据源码适配，不假称通用自动转换。

<a id="inputs-and-behavior"></a>

## 输入与行为

需要工具仓库、源位置、迁移单元和独立输出。先从已给路径/环境发现，不把安装目录或源工程当工具库。

`skills/anything-to-godot/SKILL.md` 保持精简；附带资料按需读命令/执行，API/spec从目标仓库读。整个skill目录移出仓库后仍可用，无需外部skill、账号、付费API或MCP。

当前help/能力报告是依据；不调用规划命令，不改清单绕过源哈希。已授权手工工作可独立进行，但须明确范围、映射和验证，不算自动转换。

Skill指导行为，CLI强制参考工程路径隔离和哈希。生成、解析、执行、比较分别记录。重复失败没有新证据就停止盲目修正，保留诊断和缺少依赖/决策。

工程请求使用附带的 `references/project-migration.md`，选择可运行小流程，限定上下文，逐单元选择实现并独立检查，支持故障恢复和继续工作。`references/assets.md` 指导场景／Prefab／粒子清点、引用、已用属性及未支持数据处理。这些是宿主 agent 的执行指引，不增加自动编排器、完整字段审计器或检查点服务。agent 维护的迁移记录放在外部输出／证据旁，不改变已有工具报告格式。

<a id="implementation-and-reuse"></a>

## 实现与复用

主文件简短、细节按需加载，不依赖安装其他skill。复用CLI、知识和Godot检查，不加重复包装/规则。执行英文为准，人类安装说明可翻译。

<a id="managed-installation"></a>

## 受管安装

CLI 提供 `skill install/update/check`，读取源码目录或 wheel 中同一份可移植 skill。打包从 `skills/anything-to-godot/` 派生附带文件，不维护第二套实现。这些操作不需要宿主程序、网络、模型或账号。

要求 `--agent codex|codebuddy|gemini|grok|cursor|copilot|opencode|cline|roo|kiro|antigravity|windsurf`，并选择 `--user`、`--project DIR` 或 `--destination DIR` 之一。选定用户／工作区根目录下，Codex 使用 `.agents/skills/anything-to-godot`，CodeBuddy 使用 `.codebuddy/skills/anything-to-godot`，Gemini CLI 使用 `.gemini/skills/anything-to-godot`，Grok Build 使用 `.grok/skills/anything-to-godot`。其他宿主目录及项目／用户级差异见[宿主安装表](../docs/agent-skill.zh-CN.md#installation-and-invocation)。默认用户目录不推断客户端环境变量；自定义 home 和 XDG 路径通过明确的目标路径指定。明确的目标路径表示完整 skill 目录，也适用于自定义客户端 home。受保护的原游戏不能作为安装工作区。安装不授予工作区信任，客户端可能跳过不受信任的项目 skill。

`check` 和安装／更新的 `--dry-run` 只读。拒绝重定向路径及与维护源重叠的路径。安装不覆盖内容不同的已有目录。更新要求 schema-1 哈希记录，发现本地修改／额外文件时拒绝替换，可恢复缺失的受管文件。在目标旁暂存完整文件包，发布失败恢复旧目录；恢复失败时保留恢复目录。

成功输出 schema-1 JSON，包含操作、agent、目标、文件差异与 `runtime_verification: not_run`。`check` 只有 `current` 退出 0；`missing`、`outdated`、`modified` 和 `unmanaged` 退出 1。写入／预览成功退出 0，状态为 `installed`、`updated`、`planned` 或 `current`。输入／IO 错误退出 1，不输出成功报告；用法错误退出 2。安装记录仅证明文件管理，不证明宿主发现、权限或模型遵守。

测试包含未修改、定制、手动和缺失安装、更新计划、回滚失败及不安全目标。干净 wheel 检查必须脱离源码目录完成所有已声明宿主布局的安装与检查。宿主原生发现／重载、模型调用工具分别验收。新增宿主适配需提供官方依据与客户端证据。

<a id="resumable-task-ledger"></a>

## 可恢复任务记录

附带的[执行循环](../skills/anything-to-godot/references/execution-loop.md)用于游戏和可执行单元迁移，不要求宿主有 Goal 模式。宿主在外部维护 `migration-state.json`、`NEXT.md`，整理原版流程，按[源运行环境准备](../skills/anything-to-godot/references/source-runtime.md)处理缺失条件，并用有证据的小任务逐步执行。原版运行阻塞时可继续独立适配，但不能声称已验证一致。

`python SKILL/scripts/migration_state.py STATE` 是可移植、只读、schema-1 的记录检查器。`--stamp FILE ...` 输出真实文件路径／摘要。`--require-complete` 在声明的计划未完成时返回 1；普通检查对有效但未完成的计划返回 0。无效输入返回 1、`status=invalid`；命令用法错误返回 2。检查器不执行命令、引擎、下载或模型，不改写检查点；JSON 的 `verification` 只描述文件完整性与声明的任务。

记录包含非空请求／源引擎／目标版本信息、绝对且不重叠的源／目标根目录、`scope=game|unit` 及非空无环任务列表。记录须在两个工程外。任务具有唯一 ID、类型、目标、状态、依赖、下一步和输入／证据文件摘要。输入状态为 `todo`、`doing`、`blocked`、`done`、`stale`。检查器将无证据的完成声明派生为 `unverified`，并传播过期依赖，但不重写 agent 的记录。未知依赖或环无效；其他任务变化不使独立且未变更的任务证据作废。

| 任务类型 | 标为完成所需证据 |
|---|---|
| `prepare` | `environment` |
| `inspect` | `inspection` |
| `source` | `source-run` |
| `port` | `target-run` |
| `compare` | `source-run`、`target-run`、`comparison` |
| `export` | `exported-run` |

完成任务须有非空、当前有效的输入和证据。运行证据声明实际非空命令、整数退出码 0、`coverage=game|unit`；游戏级任务不能用单元运行替代。任务 `coverage` 默认为会话范围；整游戏计划内显式标为单元范围的任务可以先完成。比较中源运行与目标运行的证据路径必须不同。比较证据为 JSON，布尔 `passed=true`；若存在 `checks`，必须是正整数。缺失或变更的文件不证明成功。完成的单元计划须有 source、port、compare，游戏须有游戏级 inspect、source、port／集成、compare 和 export 任务。agent 还须核对流程覆盖：结构完整不证明计划覆盖用户整游戏，也不证明命令记录真实。

安装包包含执行流程、源运行环境准备资料及任务账本检查器。检查依赖失效、源阻塞时继续独立目标任务、缺失／失败／零检查证据、单元与游戏范围、独立运行和只读行为。真实 agent 恢复与文件完整性分别验收；安装成功不证明宿主实际遵守 skill。

<a id="acceptance"></a>

<a id="acceptance-checks"></a>

## 验收检查

1. 检查frontmatter、附带相对链接和仓库外安装副本。
2. 从明确工作目录运行能力发现及参考生成，检查报告method、不支持项和输出。
3. 运行离线检查；Godot与输入可用时验证新目标，产物隔离。
4. 检查改源/任意函数请求，使用诊断与限定上下文、不绕哈希，不可用检查不写通过。
5. 安装、README、架构和状态一致。安装不证明宿主重载或模型遵守。

6. 检查非预制参考配置的工程：选择源流程，记录缺少的运行条件并继续独立工作。不能将源码阅读描述成实测一致。
7. 检查含未支持行为的资产，以及输入变化后的恢复：保留诊断／映射，识别受影响且已过期的检查，保护无关输出。安装包须包含工程与资产执行指引。场景证据记录实际操作；静态链接检查不证明 agent 遵守。

<a id="limits"></a>

## 限制

宿主发现和agent遵守需在实际客户端检查，见[安装与复现](../docs/agent-skill.zh-CN.md)。

Skill 不提供模型或后台执行器。持久任务记录不恢复宿主聊天，也不安排下一轮运行。源环境准备由宿主按其权限执行，不是附带的通用 SDK 安装器；宿主须能读写外部会话文件并执行选定工具。
