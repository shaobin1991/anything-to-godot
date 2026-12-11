# Using the migration skill

English | [简体中文](agent-skill.zh-CN.md)

The shared [anything-to-godot skill](../skills/anything-to-godot/SKILL.md) guides an existing agent through capability discovery, relevant API mappings, tool-generated drafts, contextual corrections and verification. Supported coding-agent hosts use the same instructions and tools. The skill supplies no model, credentials or standalone orchestration runtime.

## Installation and invocation

Python 3.11+ is required. The wheel and source distribution both provide the portable skill bundle. From a checkout, substitute `python scripts/dev.py` for `anything-to-godot`.

Preview a user-level Codex installation, then install and check it:

```sh
anything-to-godot skill install --agent codex --user --dry-run
anything-to-godot skill install --agent codex --user
anything-to-godot skill check --agent codex --user
```

Choose a host identifier from the table below with `--agent`. For a workspace-scoped installation, replace `--user` with `--project /work/port-workspace`. Select the agent's working folder, not a protected original game. `--destination /absolute/path/anything-to-godot` selects the complete skill directory explicitly.

| Agent | Workspace location | User location |
|---|---|---|
| Codex | `.agents/skills/anything-to-godot/` | `~/.agents/skills/anything-to-godot/` |
| CodeBuddy | `.codebuddy/skills/anything-to-godot/` | `~/.codebuddy/skills/anything-to-godot/` |
| Gemini CLI | `.gemini/skills/anything-to-godot/` | `~/.gemini/skills/anything-to-godot/` |
| Grok Build | `.grok/skills/anything-to-godot/` | `~/.grok/skills/anything-to-godot/` |
| Cursor (`cursor`) | `.cursor/skills/anything-to-godot/` | `~/.cursor/skills/anything-to-godot/` |
| GitHub Copilot (`copilot`) | `.github/skills/anything-to-godot/` | `~/.copilot/skills/anything-to-godot/` |
| OpenCode (`opencode`) | `.opencode/skills/anything-to-godot/` | `~/.config/opencode/skills/anything-to-godot/` |
| Cline (`cline`) | `.cline/skills/anything-to-godot/` | `~/.cline/skills/anything-to-godot/` |
| Roo Code (`roo`) | `.roo/skills/anything-to-godot/` | `~/.roo/skills/anything-to-godot/` |
| Kiro (`kiro`) | `.kiro/skills/anything-to-godot/` | `~/.kiro/skills/anything-to-godot/` |
| Antigravity (`antigravity`) | `.agents/skills/anything-to-godot/` | `~/.gemini/config/skills/anything-to-godot/` |
| Windsurf / Devin compatibility (`windsurf`) | `.windsurf/skills/anything-to-godot/` | `~/.agents/skills/anything-to-godot/` |

Use the identifier in parentheses with `--agent`, for example `anything-to-godot skill install --agent cursor --project /work/port-workspace`. These targets share the same bundle and customization safeguards. They do not install an extension or enable a feature in the host. User paths above are default homes; for custom client homes or XDG locations, use `--destination` with the complete skill directory.

Layouts follow the official [Cursor](https://cursor.com/docs/skills), [Copilot](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills), [OpenCode](https://opencode.ai/docs/skills), [Cline](https://docs.cline.bot/customization/skills), [Roo Code](https://docs.roocode.com/features/skills), [Kiro](https://kiro.dev/docs/cli/skills/), [Antigravity](https://antigravity.google/docs/skills) and [Devin](https://docs.devin.ai/cli/extensibility/skills/overview) guides. The Windsurf target uses the documented compatibility project path and shared user path; it does not assume that legacy Windsurf and current Devin releases have identical native directories. Kiro Web/mobile do not use the local user directory. Reopen or refresh the host and check its skill list; client versions, workspace trust and enabled features can affect discovery.

Locations follow the [Codex skill guide](https://developers.openai.com/codex/skills/) and [CodeBuddy skill guide](https://www.codebuddy.cn/docs/cli/skills). To use `~/.codex/skills/`, select the complete skill directory with `--destination`. Keep one copy of the skill across the locations your client scans.

Gemini and Grok locations follow the [Gemini CLI guide](https://geminicli.com/docs/cli/skills/) and [Grok Build guide](https://docs.x.ai/build/features/skills-plugins-marketplaces). Both also discover shared `.agents` locations; avoid duplicate copies that override one another. For a custom client home, use `--destination` explicitly. The `grok` target refers to xAI Grok Build, not the Grok website or unrelated community CLIs. Likewise, `gemini` refers to Gemini CLI, not the Gemini web application.

The installer copies `SKILL.md`, bundled references/helpers, agent metadata and the MIT notice, and records managed file hashes in `.anything-to-godot-install.json`. It makes no network or model calls, does not install agent clients, and does not change their configuration or permissions. A dry run and `check` write no files. Redirected paths are rejected.

## Updates and local changes

```sh
anything-to-godot skill update --agent codex --user --dry-run
anything-to-godot skill update --agent codex --user
```

Install refuses a different existing directory. Update requires an installer receipt and refuses locally modified or extra files. It can restore missing managed files. Review customized or unmanaged installations manually; there is no force-overwrite option. A failed publication restores the old directory; if restoration is blocked, the error identifies the retained recovery directory.

`check` emits JSON with `status`, `managed`, file differences and `runtime_verification: not_run`. Statuses are `current`, `missing`, `outdated`, `modified` or `unmanaged`; exit 0 means `current`, otherwise 1. Installing or updating emits `installed`, `updated`, `planned` or `current` on success. Argument errors return 2; operation errors return 1 without a success report. File integrity does not prove that a host has discovered or followed the skill.

## Verify the host

For Copilot CLI use `copilot skill list`; for OpenCode use `opencode debug skill`. Confirm the skill name and installation source. For IDE clients, refresh the skill manager and check the installed source path. Use the controls of the actual client you run; IDE extensions and CLIs can load skills differently.

After installation, check the host's skill list for `anything-to-godot`. If Codex does not refresh, restart it. CodeBuddy exposes `/skills` in its CLI and skill management in its IDE. Verify the exact client you use rather than assuming IDE and CLI results are interchangeable.

For Gemini CLI run `gemini skills list`; for Grok Build run `grok inspect --json` and inspect the named skill's source path. Review workspace trust through the host's normal flow when project-level skills are not loaded. The installer does not grant trust. After discovery, invoke the skill in the client; refresh or start a new session if an existing session still uses an old skill list.

For a migration, supply the tool checkout or extracted source distribution, source project, requested function/module, Godot version and independent output. The wheel contains the skill and CLI but not the full API documentation or external game profiles. The skill locates that repository separately from its own installation.

A first check can stay read-only:

> Use the anything-to-godot skill. The tool checkout is /work/anything-to-godot. List its available workflows using the actual CLI, identify the mappings for my source engine, and report missing prerequisites. Do not modify the source game.

Next, choose a small source gameplay route or a supported asset conversion with independent output. Record host discovery, tool execution and migration behavior separately. Model-driven migration uses the host's model and account.

## Migrate a source project

Provide the source location, known engine/version, target Godot version, independent output and requested scope. Choose source-oriented or Godot-native organization if you have a preference. For example:

> Use anything-to-godot to migrate the game at /games/source into /ports/game for my installed Godot version. Preserve the original gameplay and layout. Use Godot-native scenes. Keep the session in /work/migration-session. Inventory the original routes, prepare the matching source runtime, and adapt/check bounded tasks from source. If a prerequisite remains unavailable, record it and continue independent work without replacing the game. Save progress and an exact next action before each turn ends. Keep generated evidence outside the tool checkout.

The [project procedure](../skills/anything-to-godot/references/project-migration.md) guides context selection, implementation, verification and recovery even without a gameplay converter. The [asset procedure](../skills/anything-to-godot/references/assets.md) covers scene/prefab references, particle properties and coverage gaps. These are agent instructions; current executable coverage remains in [supported workflows](first-usable.md).

The [resumable execution loop](../skills/anything-to-godot/references/execution-loop.md) maintains `migration-state.json` and a short `NEXT.md` outside both source and target projects. It preserves task dependencies, input/evidence hashes, blockers, source-to-target coverage and the next concrete action. The bundled read-only `scripts/migration_state.py` prints ready tasks and detects stale or missing declared evidence. Before declaring completion, `--require-complete` rejects an incomplete ledger. The checker does not run the engines or prove the plan includes every source behavior.

This workflow does not need Goal mode or a long-lived conversation. On the next invocation, ask the agent to read the skill and the saved session, then continue one ready task. The host still needs another user/host invocation after it ends a turn; the skill does not provide a background executor. The [source-runtime procedure](../skills/anything-to-godot/references/source-runtime.md) directs the agent to inspect local/official prerequisites and acquire permitted free components, while account, missing-asset or device requirements remain explicit. Engine source is fetched when needed, not assumed to have been supplied by the user.

For WorkBuddy or another client with a custom skill location, use `--agent codebuddy --destination /absolute/path/anything-to-godot` to install the shared bundle into the directory selected by that client's skill settings. This explicit destination overrides CodeBuddy's default `.codebuddy` location. Preview, install and check using the same destination, then refresh the client and invoke the skill. The installer does not configure the client's skill search paths.

When checks disagree with the source, use the [diagnostic recipes](../skills/anything-to-godot/references/workflow.md#diagnose-the-first-divergence). They distinguish build/test failures from migration errors, separate input and frame phases, and cover lifetime, composed effects and relocated exports. Load the relevant recipe on demand; subsystem definitions remain in the API mappings.

## Other agents

Copy the whole `skills/anything-to-godot/` folder to a location supported by the host, or point the agent at `SKILL.md` and its references. For a new client adapter, supply its directory/format references and the installation and invocation steps. Keep a shared skill and add host-specific behavior only for demonstrated differences.

## Maintaining the skill

The maintained source is `skills/anything-to-godot/`. Packaging includes that source in the wheel. API mappings remain in `docs/migration/`, and command details belong in bundled references. Follow [documentation maintenance](documentation-maintenance.md) and [spec 0004](../specs/0004-migration-skill.md). Installation updates are explicit and never overwrite user customizations silently.
