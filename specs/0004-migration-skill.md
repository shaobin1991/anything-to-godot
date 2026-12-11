# 0004 Migration skill

English | [简体中文](0004-migration-skill.zh-CN.md)

Status: Implemented. Scope: a portable agent skill using the existing CLI and repository knowledge; no new converter or model loop.

## Problem and scope

Provide a small entrypoint that routes a migration request to the actual available tools and the relevant version-scoped knowledge. Support a source-project workflow through scoped source inspection, rule selection, asset conversion, agent gameplay adaptation and independent verification. Missing converter coverage does not prevent authorized source-based adaptation.

## Inputs and behavior

The agent needs the anything-to-godot repository location, source location, requested unit and a separate output location. Discover supplied paths and current workspace context before asking for missing facts. Do not confuse the tool repository with the source game or assume an installed skill's parent is the repository.

Keep `skills/anything-to-godot/SKILL.md` concise. Load bundled references only for command contracts and migration execution; read canonical API mappings/specs from the selected repository as needed. The whole skill folder must work after copying it outside the repository. No external skill, account, paid model API or MCP connection is required.

Use current CLI help and support reporting to distinguish a prepared sample from general conversion. Do not invoke proposed commands. Changed sample input must not be accepted by modifying its pinned manifest. An authorized manual migration can proceed separately with explicit scope, independent output, mapping and verification; do not report it as automatic conversion.

The skill guides behavior; filesystem isolation and source hash enforcement for sample generation remain in the CLI. Record generation, parsing, execution and behavioral comparison separately. Stop correction loops when failures repeat without new evidence; retain diagnostics and explain the missing dependency or decision.

For project requests, the bundled `references/project-migration.md` defines runnable-slice selection, bounded context, per-unit implementation choices, independent checks and recovery/resume. `references/assets.md` covers scene/prefab/particle inventory, references, used properties and unsupported-data handling. These procedures guide the host agent; they do not add an automatic orchestrator, exhaustive field auditor or checkpoint service. An agent-maintained migration record belongs beside external output/evidence and must preserve existing tool-report schemas.

## Implementation and reuse

Keep the main skill concise and load detailed references on demand. No external skill installation is required. Reuse the existing Python CLI, migration knowledge and Godot checks rather than adding wrappers or duplicate mappings. English skill instructions are canonical; human-facing setup guidance may be translated.

## Managed installation

`skill install/update/check` ships in the CLI and reads the same portable skill from a checkout or its wheel bundle. Packaging derives the bundled files from `skills/anything-to-godot/`; no second implementation is maintained. No agent client, network, model or credentials are needed for these operations.

Require `--agent codex|codebuddy|gemini|grok|cursor|copilot|opencode|cline|roo|kiro|antigravity|windsurf` and exactly one of `--user`, `--project DIR` or `--destination DIR`. Relative to the selected user/workspace root, Codex uses `.agents/skills/anything-to-godot`, CodeBuddy `.codebuddy/skills/anything-to-godot`, Gemini CLI `.gemini/skills/anything-to-godot`, and Grok Build `.grok/skills/anything-to-godot`. Additional host layouts and project/user differences are specified in [agent setup](../docs/agent-skill.md#installation-and-invocation). Default user homes do not infer client-specific environment overrides; use an explicit destination for custom homes and XDG paths. An explicit destination is the complete skill directory, including for custom client homes. Protected original games are not installation workspaces. Installation does not grant workspace trust; clients may skip untrusted project skills.

`check` and install/update `--dry-run` are read-only. Reject redirected paths and overlap with the maintained bundle. Install cannot overwrite a different existing directory. Update requires a schema-1 hash receipt, preserves local modifications/extra files by refusing replacement, and can repair missing managed files. Stage a complete bundle beside the destination and restore the old directory on publication failure; retain a recovery directory if restoration fails.

Successful operations emit schema-1 JSON with action, agent, destination, file changes and `runtime_verification: not_run`. `check` returns 0 only for `current`; `missing`, `outdated`, `modified` and `unmanaged` return 1. Successful writes/previews return 0 with `installed`, `updated`, `planned` or `current`. Input/I/O failures return 1 with no success report; usage errors return 2. A receipt establishes file management, not host discovery, permissions or agent adherence.

Installer tests include untouched/customized/unmanaged/missing installations, update plans, rollback failures and unsafe destinations. Clean-wheel checks must install and check every declared host layout without accessing the checkout. Host-native discovery/reload and model-invoked tool execution are separate acceptance layers. Additional host adapters require official references and client evidence.

## Resumable task ledger

The bundled [execution loop](../skills/anything-to-godot/references/execution-loop.md) applies to game and executable-unit migrations without requiring a host Goal mode. The host maintains external `migration-state.json` and `NEXT.md`, inventories original routes, prepares missing source prerequisites using [source runtime preparation](../skills/anything-to-godot/references/source-runtime.md), and executes bounded tasks with saved evidence. A blocked original runtime permits independent adaptation, not a completed parity claim.

`python SKILL/scripts/migration_state.py STATE` is a portable, read-only schema-1 ledger check. `--stamp FILE ...` emits actual file paths/hashes. `--require-complete` returns 1 unless the declared plan is complete; ordinary inspection returns 0 for a valid incomplete plan. Invalid input returns 1 with `status=invalid`; command usage errors return 2. The helper executes no commands, engines, downloads or models and never edits a checkpoint. Its JSON `verification` describes artifact integrity and declared tasks only.

State records nonempty request/source-engine/target-version context, absolute non-overlapping source/target roots, `scope=game|unit` and a nonempty acyclic task list. Keep the state outside both projects. Each task has a unique ID, kind, goal, status, dependencies, next action and input/evidence file fingerprints. Input statuses are `todo`, `doing`, `blocked`, `done`, `stale`. The checker derives `unverified` for unsupported done claims and propagates stale dependencies; it does not rewrite the agent's ledger. Unknown dependencies and cycles are invalid. An unchanged independent task retains its evidence when another task changes.

| Task kind | Evidence required for done |
|---|---|
| `prepare` | `environment` |
| `inspect` | `inspection` |
| `source` | `source-run` |
| `port` | `target-run` |
| `compare` | `source-run`, `target-run`, `comparison` |
| `export` | `exported-run` |

Done tasks require nonempty current inputs and current evidence. Run evidence declares its actual nonempty command, integer exit code 0 and `coverage=game|unit`; game-coverage tasks reject unit-only runs. Task `coverage` defaults to session scope; explicitly unit-scoped tasks may finish within an incomplete game plan. Source and target run artifacts in a comparison must have distinct paths. Comparison evidence is JSON with boolean `passed=true`; when `checks` is present it must be a positive integer. Missing or modified artifacts do not prove success. A complete unit plan includes source, port and compare tasks; a game requires game-coverage inspect, source, port/integration, compare and export tasks. The agent must additionally review route coverage: a structurally complete ledger does not prove the plan covers the user's whole game or that commands were truthfully recorded.

The installed bundle includes execution and source-runtime preparation references and the ledger checker. Test dependency invalidation, blocked-source/independent-target progress, missing/failed/zero-check evidence, unit-versus-game claims, portable execution and read-only behavior. Test actual agent recovery separately from file integrity; installation success does not establish that a host follows the skill.

<a id="acceptance"></a>

## Acceptance checks

1. Validate skill frontmatter and relative bundled references, including a copy installed outside the repository.
2. Run documented capability discovery and prepared-sample generation against the repository from an explicit working directory; inspect report method, unsupported items and output.
3. Run the existing offline tests; when the local pinned Godot and reference cases are available, validate a newly generated output with isolated validation artifacts.
4. Walk through changed-source and arbitrary-function requests: use source diagnostics and bounded context, do not bypass hashes, do not claim unavailable checks passed.
5. Keep installation, README, architecture and support status accurate. Installing a skill is not proof that a client has reloaded it or that model behavior is guaranteed.

6. Exercise a project outside prepared profiles: select a source route, record missing runtime prerequisites and continue independent work. Do not claim observed parity from source reading alone.
7. Exercise an asset with unsupported behavior and a resume after an input change. Keep diagnostics/mappings, identify the affected stale checks, and preserve unrelated output. Validate installed bundles include both project and asset procedures. Scenario evidence records actual actions; static link checks do not establish agent adherence.

## Limits

Host discovery and agent adherence require validation in the chosen client. Reproduction and installation requirements are in [skill setup](../docs/agent-skill.md).

The skill supplies no model or background executor. Its durable task ledger does not restore a host conversation or schedule another turn. Source-runtime preparation is performed by the host within its permissions, not by a universal bundled SDK installer. It requires a host able to read/write the external session and execute the selected tools.
