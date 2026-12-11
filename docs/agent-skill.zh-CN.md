<a id="using-the-migration-skill"></a>

# 使用迁移 skill

[English](agent-skill.md) | 简体中文

共享的 [anything-to-godot skill](../skills/anything-to-godot/SKILL.md) 指导现有 agent 发现能力、查阅相关 API 对照、调用工具生成草稿、结合上下文修正并验证。支持的编程宿主使用相同指令与工具；skill 不提供模型、账号或独立编排运行时。

<a id="installation-and-invocation"></a>

## 安装与调用

需要 Python 3.11+。wheel 和源码发行包均包含可移植 skill；在源码目录可用 `python scripts/dev.py` 替代 `anything-to-godot`。

先预览 Codex 用户级安装，再安装和检查：

```sh
anything-to-godot skill install --agent codex --user --dry-run
anything-to-godot skill install --agent codex --user
anything-to-godot skill check --agent codex --user
```

其他客户端通过 `--agent` 选择下表中的宿主标识。安装到工作区时，将 `--user` 换为 `--project /work/port-workspace`，选择 agent 的工作目录，不要写入受保护的原游戏工程。`--destination /absolute/path/anything-to-godot` 可指定完整 skill 目录。

| Agent | 工作区目录 | 用户目录 |
|---|---|---|
| Codex | `.agents/skills/anything-to-godot/` | `~/.agents/skills/anything-to-godot/` |
| CodeBuddy | `.codebuddy/skills/anything-to-godot/` | `~/.codebuddy/skills/anything-to-godot/` |
| Gemini CLI | `.gemini/skills/anything-to-godot/` | `~/.gemini/skills/anything-to-godot/` |
| Grok Build | `.grok/skills/anything-to-godot/` | `~/.grok/skills/anything-to-godot/` |
| Cursor（`cursor`） | `.cursor/skills/anything-to-godot/` | `~/.cursor/skills/anything-to-godot/` |
| GitHub Copilot（`copilot`） | `.github/skills/anything-to-godot/` | `~/.copilot/skills/anything-to-godot/` |
| OpenCode（`opencode`） | `.opencode/skills/anything-to-godot/` | `~/.config/opencode/skills/anything-to-godot/` |
| Cline（`cline`） | `.cline/skills/anything-to-godot/` | `~/.cline/skills/anything-to-godot/` |
| Roo Code（`roo`） | `.roo/skills/anything-to-godot/` | `~/.roo/skills/anything-to-godot/` |
| Kiro（`kiro`） | `.kiro/skills/anything-to-godot/` | `~/.kiro/skills/anything-to-godot/` |
| Antigravity（`antigravity`） | `.agents/skills/anything-to-godot/` | `~/.gemini/config/skills/anything-to-godot/` |
| Windsurf／Devin 兼容（`windsurf`） | `.windsurf/skills/anything-to-godot/` | `~/.agents/skills/anything-to-godot/` |

将括号中的标识传给 `--agent`，例如 `anything-to-godot skill install --agent cursor --project /work/port-workspace`。所有目标共用一份 skill 和定制保护，不会安装扩展或替宿主开启功能。表中用户目录采用默认 home；自定义客户端 home 或 XDG 目录时，用 `--destination` 指定完整 skill 目录。

目录依据官方 [Cursor](https://cursor.com/docs/skills)、[Copilot](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills)、[OpenCode](https://opencode.ai/docs/skills)、[Cline](https://docs.cline.bot/customization/skills)、[Roo Code](https://docs.roocode.com/features/skills)、[Kiro](https://kiro.dev/docs/cli/skills/)、[Antigravity](https://antigravity.google/docs/skills) 和 [Devin](https://docs.devin.ai/cli/extensibility/skills/overview) 说明。Windsurf 目标使用已记录的兼容项目目录和共享用户目录，不假定旧 Windsurf 与当前 Devin 的原生目录完全相同。Kiro Web／移动端不使用本地用户目录。安装后重新打开或刷新宿主并检查 skill 列表；客户端版本、工作区信任和功能开关会影响发现。

目录依据 [Codex 官方说明](https://developers.openai.com/codex/skills/)和 [CodeBuddy 官方说明](https://www.codebuddy.cn/docs/cli/skills)。使用 `~/.codex/skills/` 时，通过 `--destination` 指定完整的 skill 目录。在客户端扫描的位置中保留一份 skill 即可。

新增目录依据 [Gemini CLI 官方说明](https://geminicli.com/docs/cli/skills/)和 [Grok Build 官方说明](https://docs.x.ai/build/features/skills-plugins-marketplaces)。两者也支持共享 `.agents` 目录，避免多份同名 skill 相互覆盖。自定义客户端 home 时，通过 `--destination` 明确指定。`grok` 指 xAI 的 Grok Build，不是 Grok 网页或同名社区 CLI；`gemini` 指 Gemini CLI，不是 Gemini 网页应用。

安装器复制 `SKILL.md`、附带参考资料／辅助脚本、agent 元数据和 MIT 声明，并在 `.anything-to-godot-install.json` 中记录受管文件哈希。不访问网络、不调用模型、不安装宿主，也不修改其配置或权限。预览和 `check` 不写文件；重定向路径会被拒绝。

<a id="updates-and-local-changes"></a>

## 更新与本地修改

```sh
anything-to-godot skill update --agent codex --user --dry-run
anything-to-godot skill update --agent codex --user
```

安装操作拒绝内容不同的已有目录。更新要求安装器记录，并拒绝覆盖本地修改或额外文件；缺失的受管文件可以恢复。定制或手动安装的内容需要自行审阅，没有强制覆盖选项。发布新目录失败时恢复旧目录；恢复受阻时，错误会指出保留的恢复目录。

`check` 输出 JSON，包含 `status`、`managed`、文件差异和 `runtime_verification: not_run`。状态为 `current`、`missing`、`outdated`、`modified` 或 `unmanaged`；`current` 退出 0，其余退出 1。安装／更新成功输出 `installed`、`updated`、`planned` 或 `current`。参数错误退出 2，操作错误退出 1，不输出成功报告。文件完整不代表宿主已发现或遵循 skill。

<a id="verify-the-host"></a>

## 验证宿主

Copilot CLI 使用 `copilot skill list`；OpenCode 使用 `opencode debug skill`，核对 skill 名称及安装来源。IDE 客户端刷新技能管理器后检查安装来源路径。使用实际客户端提供的操作入口，IDE 扩展和 CLI 的加载方式可能不同。

安装后，在宿主的 skill 列表中确认 `anything-to-godot`。Codex 未刷新时可重启；CodeBuddy CLI 提供 `/skills`，IDE 提供技能管理。验证实际使用的客户端，不把 IDE 和 CLI 的结果互相替代。

Gemini CLI 用 `gemini skills list` 检查；Grok Build 用 `grok inspect --json` 核对名称及来源路径。项目级 skill 未加载时，通过宿主正常流程检查工作区信任设置；安装器不授予信任。发现后在客户端调用 skill，已有会话仍使用旧列表时，刷新或新开会话。

迁移时提供工具源码目录或解压后的源码发行包、源工程、函数／模块范围、Godot 版本和独立输出。wheel 包含 skill 与 CLI，不包含完整 API 文档和外部游戏配置；skill 会将工具仓库与自身安装位置分开定位。

首次检查可保持只读：

> 使用 anything-to-godot skill。工具源码在 /work/anything-to-godot。通过实际 CLI 列出可用工作流，查找我的源引擎对应规则，报告缺少的前置条件。不要修改源游戏。

再选择源游戏的小流程或已支持的资产转换，使用独立输出并检查报告。宿主发现、工具执行与迁移行为分别记录。模型迁移使用宿主自己的模型和账号。

<a id="migrate-a-source-project"></a>

## 迁移源工程

提供源位置、已知的引擎／版本、目标 Godot 版本、独立输出和请求范围。有偏好时选择贴近源结构或 Godot 原生组织。例如：

> 使用 anything-to-godot，将 /games/source 的游戏迁移到 /ports/game，目标为本机已安装的 Godot 版本。保留原玩法和布局，使用 Godot 原生场景。会话记录放在 /work/migration-session。整理原版流程，准备匹配的源运行环境，依据源码逐个适配并验证小任务。必要条件仍缺失时，记录问题并继续独立任务，不替换原游戏。每次结束前保存进度及明确的下一步。生成证据放在工具仓库外。

[工程执行指引](../skills/anything-to-godot/references/project-migration.md)覆盖上下文选择、实现、验证和恢复，即使没有玩法转换器也可以使用。[资产执行指引](../skills/anything-to-godot/references/assets.md)覆盖场景／Prefab 引用、粒子属性和覆盖缺口。它们是 agent 指令，现有可执行范围仍以[支持的工作流](first-usable.zh-CN.md)为准。

[可恢复执行循环](../skills/anything-to-godot/references/execution-loop.md)在源、目标两个工程之外维护 `migration-state.json` 和简短的 `NEXT.md`，保存任务依赖、输入／证据摘要、阻塞、源目标覆盖及下一步操作。附带的只读 `scripts/migration_state.py` 输出可执行任务，并识别过期或缺失的声明证据。宣称完成前，`--require-complete` 拒绝未完成的记录。检查器不运行引擎，也不证明计划覆盖了全部源行为。

此流程不要求 Goal 模式或长期保留同一个会话。下一次调用时，让 agent 读取 skill 和保存的记录，再继续一个就绪任务。宿主结束一轮后，仍需要用户或宿主再次调用；skill 不提供后台执行器。[源环境指引](../skills/anything-to-godot/references/source-runtime.md)要求 agent 检查本地／官方前置条件并获取权限范围内的免费组件，账号、缺失资产、设备条件则明确记录。需要引擎源码时主动获取，不假定用户已提供。

WorkBuddy 或其他使用自定义 skill 目录的客户端，通过 `--agent codebuddy --destination /absolute/path/anything-to-godot` 将共享指令安装到客户端技能设置所指定的位置。显式目录会覆盖 CodeBuddy 默认的 `.codebuddy` 位置。预览、安装和检查使用同一目录，再刷新客户端并调用 skill；安装器不会修改客户端的技能搜索路径。

<a id="other-agents"></a>

检查结果与原工程不一致时，使用[诊断配方（英文 agent 指令）](../skills/anything-to-godot/references/workflow.md#diagnose-the-first-divergence)。它们区分构建、测试装置和移植错误，拆分输入与帧阶段证据，并覆盖生命周期、组合效果及搬到干净目录后的导出包。按问题加载相关配方，子系统定义仍以 API 对照文档为准。

## 其他 agent

可将整个 `skills/anything-to-godot/` 复制到宿主支持的位置，或让 agent 直接读取 `SKILL.md` 及其参考资料。新增客户端适配时，请提供目录／格式依据及安装、调用步骤。维护一份共享 skill，仅针对证实的差异增加宿主适配。

<a id="maintaining-the-skill"></a>

## 维护 skill

维护源为 `skills/anything-to-godot/`，打包时将其包含在 wheel 中。API 对照保留在 `docs/migration/`，命令细节放附带资料。遵循[文档维护](documentation-maintenance.zh-CN.md)和 [spec 0004](../specs/0004-migration-skill.zh-CN.md)。安装更新必须显式执行，不静默覆盖用户定制。
