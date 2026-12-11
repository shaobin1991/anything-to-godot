<a id="contributing"></a>

# 贡献指南

[English](CONTRIBUTING.md) | 简体中文

<a id="repository-contents"></a>

## 仓库内容

遵循[文档维护合约](docs/documentation-maintenance.zh-CN.md)，区分人类指南、agent 指令、共享迁移规则与可执行接口事实。各入口见[文档索引](docs/README.zh-CN.md)。

仓库保留工具源码、技术合约、API 映射与可复用测试。小型合成夹具放 `tests/fixtures/`。源游戏、预备模板、参考工程、SDK、生成项目、构建产物、缓存、截图、日志、临时探针和设计讨论均放外部目录。输入配置见[外部验证输入](docs/validation-inputs.zh-CN.md)。

实现前先读相关 spec。CLI 提供限定范围的检查及场景／资源工具，玩法适配使用迁移 skill 和版本化规则。当前覆盖范围见[支持的工作流](docs/first-usable.zh-CN.md)。

<a id="deliver-one-reviewable-change"></a>

## 交付一个可审阅的改动

1. 阅读实际能力输出与对应规范/规则。修复应确定失败输入和预期行为；较大功能先定义输入、输出、不支持范围及验收。
2. 提交 PR 时，以目标仓库的 `main` 为基线，在自己的 fork 或贡献分支上准备改动；维护者另有指定时按其要求。每个 PR 聚焦一个独立问题，相关改动可一起提交，有依赖的 PR 说明先后关系。
3. 探索脚本、整游戏和原始证据外置；只有可复用实现、最小可分享夹具和可维护规则进入产品。
4. 修改负责该行为的最小层。先查引擎族规则，把版本/API 差异隔离成适配，避免到处加条件或复制流程；优先已有模块和简单实现。
5. 按行为运行检查，同步合约、报告与规范知识。注明跳过项和失效证据；代码存在不等于运行通过。
6. 审阅拟提交的差异，不将无关改动和生成物纳入提交。说明问题、最终行为、兼容性与验证；未完成部分保留为草稿或明确说明范围。

提交内容不保留废弃实现、临时调试输出或用于掩盖问题的占位代码；保留有用的诊断和符合语言约定的未使用参数。失败实验的原始记录外置；设计理由、必要署名及解释非直观行为的注释应保留在相关代码或文档中。

<a id="coordinate-work-and-leave-a-handoff"></a>

### 协作与交接

较大工作先在现有 Issue/spec 写清问题、范围、验收和依赖，检查重叠工作并说明将改动的共享合约或模块。小修复用简短 Issue/PR 说明即可，不强制第二份计划。本地工作在请求贡献前可外置记录。

在对应 Issue 或 PR 中集中更新进展、范围和依赖，链接相关分支、补丁或规范，不要求另建状态文档。遇到阻塞时说明缺少的输入或决策。范围变化时更新原记录，避免多处说明互相矛盾。

暂停/交接时记录版本或文件哈希、已实现行为、实际检查和结果、缺口及下一步。外部证据提供足够的命令与输入版本以便复现，不依赖私人绝对路径。不要为了干净工作区删除其他贡献者的改动；识别原有变更并保持本项贡献独立。

这些协调要求供人和 agent 共享，[agent 入口](docs/agents.zh-CN.md)引用此处，不另维护清单。

<a id="local-development"></a>

## 本地开发

<a id="before-requesting-review"></a>

### 请求审核前

1. 在本地检出的 anything-to-godot 仓库中，检查 `git status --short`、未暂存与已暂存差异，以及准备新增的文件。只将本次贡献相关的内容纳入提交；无关的本地文件或已有改动留在工作区，不为清理提交而删除或还原。
2. 运行相关检查及 `git diff --check`；PR 记录准确命令、结果、外部输入跳过项和未运行的引擎检查。
3. 对 Git 索引运行 `python scripts/check_repository.py`；未跟踪文件另查。`.gitignore` 不会移除已跟踪产物。
4. 检查文档链接，并与 CLI help 核对命令例子。更新权威合约，不到处复制规则。
5. 使用 [PR 模板（英文提交模板）](.github/PULL_REQUEST_TEMPLATE.md)。未解决项明确保留，草稿或跳过检查不能写成完成。

ZIP 快照不必为了检查而初始化 Git；提供已审阅的显式路径清单，并说明检查范围。分支、索引和 diff 检查需要真实 Git。CI 配置在 [checks.yml](.github/workflows/checks.yml)，本地通过不代表远程 CI 已执行。

离线核心需要 Python 3.11+ 和 Git：

```sh
python scripts/dev.py --help
python scripts/dev.py engines --json
python -m unittest discover -s tests -v
python scripts/check_repository.py
python scripts/check_documentation.py
```

可选可编辑安装：`python -m pip install -e .`，之后运行 `anything-to-godot` 或 `python -m anything_to_godot`。安装需要 setuptools 77.0.0+，可能下载构建工具；开发入口无需安装。不要把凭据放进参数、代码或夹具。

自写代码、接口、规范和公开贡献以英文为准，人类阅读文档提供翻译。保留上游夹具、声明和游戏文本，见[语言约定](docs/language-policy.zh-CN.md)。

仓库维护[迁移 skill（英文 agent 执行文件）](skills/anything-to-godot/SKILL.md)。命令说明在附带资料，API 知识统一放 `docs/migration/`；更新安装副本应显式进行，见[agent 安装](docs/agent-skill.zh-CN.md)。

<a id="scope-and-implementation"></a>

## 实现范围

新增代码按所在语言和模块命名：

| 内容 | 命名约定 |
|---|---|
| Python | 模块、函数与变量使用 `snake_case`，类使用 `PascalCase`，模块级常量使用 `UPPER_SNAKE_CASE`；测试文件使用 `test_*.py`。 |
| GDScript | 脚本文件、函数、变量与信号使用 `snake_case`，`class_name` 使用 `PascalCase`，常量与枚举成员使用 `UPPER_SNAKE_CASE`。 |
| Unity C# | 类型、方法与属性使用 `PascalCase`，参数与局部变量使用 `camelCase`；文件名与主要类型名一致。序列化字段按数据合约命名。 |
| C++ 与 SDK 接口 | 自写辅助代码遵循所在模块的现有风格；重写方法、回调及 SDK 接口保留其规定名称。 |
| 文档 | 普通主题文件使用 `lowercase-with-hyphens.md`；保留 `README.md`、`CONTRIBUTING.md` 等标准入口，译文使用 `.zh-CN.md` 后缀。 |

已有 CLI 命令、JSON 键、规则 ID、源 API 名和资源标识属于接口或数据合约，不因命名风格调整而改写。上游代码、源数据与测试快照保留原名；改动现有代码时不夹带无关改名。

优先标准库或成熟已有工具，避免推测性框架。`src/anything_to_godot/` 负责实现，`scripts/` 提供辅助入口，不另建一套转换核心。规范在 `specs/`，知识在 `docs/migration/`，小夹具在 `tests/fixtures/`，检查在 `tests/`；个人研究和大输入外置。

结构化 CLI 输出带 schema version；失败返回非零。源只读，输出隔离，明确不支持项和差异，保留目标人工改动，不能静默覆盖。

<a id="migration-knowledge-and-validation"></a>

## 迁移知识与验证

贡献应帮助后续项目复用已确认的方法。API 映射按“官方定义 → 最小示例验证 → 实际游戏集成验证”逐步完善；流程固定、可脚本化的操作提炼为工具。具体要求见[从移植发现到可复用能力](docs/migration-contributions.zh-CN.md#validate-and-generalize-findings)。

按[迁移贡献指南](docs/migration-contributions.zh-CN.md)提交人或 agent 的证据。先查官方定义，推导有范围的转换，再做最小验证。[基础模块索引](docs/migration/foundations.zh-CN.md)用于导航；仅文档推导的运行状态保持 `unverified`。

功能变更同步规范、映射、Godot 配方、陷阱、差异和验证范围。遵循[知识记录约定](docs/migration/README.zh-CN.md)，区分样例决策与通用规则、文档配方与自动转换。

链接源符号、目标实现及检查，注明保留的源特性和有意修复。新映射先明确版本/证据再扩大支持声明；行为变化同时更新报告、知识与测试。

API PR 链接双方官方版本文档，或明确标注官方源码替代；状态使用 `unverified`、`partial`、`verified-in-scope`、`stale`，准确说明哪项声明被验证。升级状态需可复现命令、版本、结果及日期/证据版本。遵循[API 与 PR 合约](docs/migration/README.zh-CN.md#api-reference-and-verification-contract)；实现状态和运行验证相互独立。

按改动选择[测试](docs/testing.zh-CN.md)，不因使用 agent 而增加无关检查，也不以模型的判断代替验证。文档改动核对事实、链接与示例；行为改动运行相关回归；声明引擎或设备兼容时提供对应运行证据。需要凭据、真实设备或付费服务的检查显式配置，核心检查不调用付费服务。检查通过不等于授权发布。

<a id="third-parties-and-review"></a>

## 第三方与审核

单元验证后及交接前执行[草稿清理规范](docs/workspace-cleanup.zh-CN.md)。必要产物落位并核对依赖后，删除已被替代的副本。

仓库检查会拒绝违规路径和大文件，但不证明许可合规、不保证找出所有秘密，也不能替代审核。无 Git 快照可用 `--paths-file` 指定 JSON 清单，检查仅覆盖该清单，不代表 Git 干净。文档/接口同步仍是手动流程，见[文档维护](docs/documentation-maintenance.zh-CN.md)。

对 anything-to-godot 的贡献采用 [MIT](LICENSE)。复用时记录固定来源/版本、范围、集成方法与声明；代码和资产分别核对，保留第三方条款，只使用许可明确的内容，见[第三方要求](docs/third-party.zh-CN.md)。

其他入口：[文档](docs/README.zh-CN.md)、[路线图](ROADMAP.zh-CN.md)、[规范模板](specs/TEMPLATE.zh-CN.md)和 [PR 要求](docs/pull-requests.zh-CN.md)。
