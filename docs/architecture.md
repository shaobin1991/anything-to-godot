# Architecture

English | [简体中文](architecture.zh-CN.md)

Anything to Godot provides a Python CLI and a migration skill for source game projects. Generation keeps inputs read-only and writes independent output. The CLI has no runtime dependencies or model calls.

Migration skills and versioned semantic mappings guide gameplay adaptation. Deterministic converters handle their documented asset scope, and validation checks source/target behavior.

<a id="technology"></a>

## Technology

[Repeatable validation plans](validation-workflows.md) combine declared checks, preserve failure logs and reuse unchanged successful stages.

- **Python 3.11+** for the CLI, project inspection and deterministic generation. Core commands use the standard library.
- **Godot, GDScript and native scenes** for editable output and runtime adapters.
- **Unidot and UnrealToGodot adapters** for optional external asset conversion, with pinned downloads, integrity checks and preserved licenses.
- **Native Unity C# editor APIs and Unreal Python APIs** for source scene, component, reference and entry-point context in disposable copies.
- **Portable agent skills** for task routing, context selection and guided adaptation using the user's existing coding agent.

## Implemented commands

| Location | Responsibility |
|---|---|
| `src/anything_to_godot/` | CLI, format inspection and scoped conversion core |
| `src/anything_to_godot/runtime/` | Reusable Godot runtime modules for generated targets |
| `scripts/` | Source-distribution preparation, external-tool integration and validation helpers |
| `skills/anything-to-godot/` | Installable agent entry and on-demand execution references |
| `tests/` | Regression fixtures, unit checks and explicit engine checks |
| `docs/migration/`, `specs/` | Versioned semantic knowledge and testable contracts |

Current execution interfaces are the CLI and source helpers; the skill guides its host in calling them. No migration MCP service or Godot editor plugin is provided.


| Command | Responsibility | Output |
|---|---|---|
| `engines` / `engines --json` | Report engine candidates and prepared sample profiles | Human-readable or versioned JSON status |
| `migrate-sample cocos2dx-2048` | Verify pinned source files and materialize the prepared port | Godot project, source license and migration report |
| `run-sample cocos2dx-2048` | Prepare and check the pinned adaptation with a fresh source oracle; optional Web export | Clean project, separate checks/Web and stage report |
| `inspect-creator` | Read supported Creator 3.x/2.4.x metadata and references | Versioned asset/script/document inventory |
| `inspect-cocos2dx` | Inspect raw qualified method/class context | Source text, hashes, locations and bounded context |
| `draft-creator2d` | Draft supported Creator 2.4 static scenes | Godot 2D scenes, SpriteFrame manifest, source mappings and diagnostics |
| `inspect-laya` / `draft-laya2d` | Inventory LayaAir 3.x and draft covered static UI/2D scenes | Versioned documents, PNGs, native scene, mappings and diagnostics |
| `draft-laya-ui` | Adapt LayaAir 1.7.19.1beta .ui documents | Static scenes, raw UI, source mappings and diagnostics |
| `inspect-egret` / `convert-egret-assets` | Inventory Egret 5.x and convert supported images/sheets | Project inventory, Sprite2D/AtlasTexture assets and reports |
| `convert-egret-exml` | Convert supported static EUI/EXML skins and states | Editable Control scenes, state assets and source-part mappings |
| `inspect-unity` / `inspect-unreal` | Inspect selected scenes/maps through source editors in disposable copies | Script, component, reference, default-class and dependency context |
| `draft-unity-scene` | Draft static scenes from matching native context | Sprite/UI scenes, asset mappings and unconverted-component diagnostics |
| `skill install/update/check` | Manage one shared portable skill across [supported hosts](agent-skill.md#installation-and-invocation) | JSON file status and managed-hash receipt; no host/model invocation |

See the [CLI reference](cli.md) and corresponding [specifications](../specs/README.md) for exact contracts. Prepared sample generation does not translate arbitrary C++ or establish general engine compatibility.

Extension guides: [source engine integration](../adapters/README.md) and [product interfaces](../frontends/README.md). These describe extension boundaries, not additional installed plugins.

## Implementation boundaries

Source-checkout scripts handle external dependencies, asset import and trace comparison:

| Helper | Responsibility |
|---|---|
| `engine_tools.py` | Read-only dependency discovery or verified pinned external converter acquisition; preserve licenses |
| `import_engine_assets.py` / `.gd` | Isolate and invoke Unidot or UnrealToGodot; check receipts/errors and publish new asset output |
| `compare_gameplay_trace.py` | Compare independent ordered observations; exact by default, with explicit approximate numeric fields |
| `collect_agent_trace.py` | Collect fixed-step node state and optional offscreen PNGs through a separately supplied Godot Agent Engine; collection and behavior comparison remain separate |
| `run_validation_plan.py` | Execute trusted check stages, validate result receipts and reuse matching content-checked checkpoints |

Native inspection uses `inspect_unity_context.py` with `UnityMigrationContext.cs`, and `inspect_unreal_context.py` with `export_unreal_context.py`. These helpers require trusted projects and installed matching editors. They do not translate gameplay, compile missing modules or resolve every runtime entry override. Agents combine the context with original source and versioned rules; see [external engine contracts](external-engine-assets.md) and [gameplay validation](gameplay-traces.md).

`src/anything_to_godot/cli.py` handles command arguments, exit codes and JSON delivery. `samples.py` verifies source hashes and stages prepared output from explicitly configured external profiles.

`creator_inspection.py` inventories versioned metadata and serialized references without executing source scripts. `creator2d.py` consumes that inventory to draft static 2D scenes and frame manifests. The Creator 3.3 prefab, mesh, animation and scene helpers operate on separately imported source data. Reusable Godot adapters live in `src/anything_to_godot/runtime/`; preparation scripts assemble them with the selected source configuration.

The [migration skill](../skills/anything-to-godot/SKILL.md) routes an existing agent to current commands and relevant repository knowledge. Its bundled references describe command contracts and correction/validation procedures. The host agent reads additional context and runs tools; no automatic context index, retrieval service or standalone orchestration runtime is provided. See [skill setup](agent-skill.md).

`laya_inspection.py` inventories LayaAir 3.x metadata, UUIDs, scene documents and textual script hints offline. `laya2d.py` produces bounded static Godot scenes from that inventory. The installed `inspect-laya` and `draft-laya2d` commands share source/output isolation and atomic staging; neither executes source gameplay.

`laya_legacy_ui.py` adapts a version-scoped .ui schema to the shared static writer in `laya2d.py`. `egret.py` inspects projects and RES resources and converts images/sheets; `egret_exml.py` reuses those assets for static skins and states without generating an automatic state controller. `project_paths.py` provides shared path isolation and input checks.

`sample_pipeline.py` connects prepared adaptation, packaged source-logic extraction/case generation, headless target checks, a failing control and optional clean Web export. The wheel derives its check bundle from the canonical `tests/engine` scripts. See [the sample pipeline](sample-pipeline.md).

`cocos_inspection.py` provides bounded lexical masking, qualified method/class evidence and safe integer-constant evaluation. It preserves source text, locations, hashes and supplied notices; it emits no gameplay code and is not a complete C++ AST.

## Artifacts and verification

Outputs preserve source references, mappings, unsupported items and differences. `generated` means draft generation completed; Godot parsing, execution and behavior comparison are separate checks. Source or target changes can invalidate prior verification.

Offline tests cover source preservation, output isolation and asset-generation contracts. Engine checks independently compare source logic and target behavior; isolated checks do not establish full-game or visual parity.

## Migration knowledge and source attribution

[Migration knowledge](migration/README.md) records version scope, source/target locations, API correspondences, implementation details, pitfalls and verification coverage. Engine API tables guide source-based adaptation.

Pinned source fixtures retain their upstream licenses and hashes. Required source notices accompany generated reference projects. See [third-party reuse](third-party.md) and [testing](testing.md).
