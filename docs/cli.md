<a id="cli-参考"></a>

# CLI reference

English | [简体中文](cli.zh-CN.md)

Version: `0.1.0`. Use installed `anything-to-godot`, or substitute `python scripts/dev.py` from the source distribution. Each command's `--help` defines its actual interface.

| Command | Output and meaning |
|---|---|
| `anything-to-godot --help` | Available commands and help |
| `anything-to-godot --version` | Tool name and version |
| `anything-to-godot engines` | Human-readable engine status and scoped workflows |
| `anything-to-godot engines --json` | Structured capability report |
| `anything-to-godot migrate-sample cocos2dx-2048 --source DIR --output NEW_DIR` | Verify pinned source, then materialize the prepared code-mode Godot project and report |
| `anything-to-godot run-sample cocos2dx-2048 --source DIR --output NEW_DIR --workspace DIR --godot EXE --cxx EXE [--export-web]` | Prepare, freshly compile source logic, check target and optionally export Web; [scope](sample-pipeline.md) |
| `anything-to-godot inspect-creator --source DIR --output NEW_DIR` | Read-only supported Creator 3.x/2.4.x inventory with UUIDs, serialized documents, source hashes and unresolved references |
| `anything-to-godot draft-creator2d --source DIR --output NEW_DIR` | Static Creator 2.4.x 2D scene draft, assets and node mappings; no script execution or gameplay binding |
| `anything-to-godot inspect-laya --source DIR --output NEW_DIR` | Offline LayaAir 3.x inventory; no engine execution |
| `anything-to-godot inspect-egret --source DIR --output NEW_DIR` | Offline Egret 5.x entry/resource/group and textual source context |
| `anything-to-godot convert-egret-assets --source DIR --output NEW_DIR` | Editable PNG/JPEG Sprite2D and unrotated PNG-backed AtlasTexture assets; [scope](egret-workflow.md) |
| `anything-to-godot convert-egret-exml --source DIR --exml resource/skins/View.exml --output NEW_DIR` | Static EUI skin/UI and state scenes; optional --width/--height for host dimensions; [scope](egret-exml.md) |
| `anything-to-godot inspect-cocos2dx --source DIR --output NEW_DIR` | Offline source/method context; no prepared profile or gameplay conversion; [guide](cocos-source-inspection.md) |
| `anything-to-godot draft-laya2d --source DIR --scene assets/Scene.ls --output NEW_DIR` | Native static 2D scene and diagnostics; no gameplay conversion |
| `anything-to-godot draft-laya-ui --source DIR --scene laya/pages/View.ui --source-version 1.7.19.1beta --output NEW_DIR` | Legacy .ui schema adapter with a shared static writer; [scope](laya-legacy-ui.md) |
| `anything-to-godot skill install --agent codex --user` | Install the shared skill; also supports update/check, [supported hosts](agent-skill.md#installation-and-invocation), project/custom destinations and dry-run |
| `anything-to-godot inspect-unity --source DIR --unity EXE --scene Assets/Main.unity --output NEW_DIR --workspace DIR` | Inspect selected saved scenes through an installed Unity editor in a disposable copy; repeat --scene, optionally --ui |
| `anything-to-godot draft-unity-scene --source DIR --context FILE --scene Assets/Main.unity --output NEW_DIR --workspace DIR` | Draft static Sprite scenes from matching native context and source hashes; optionally --camera/--ui, no gameplay translation |
| `anything-to-godot inspect-unreal --project FILE.uproject --unreal EXE --map /Game/Main --output NEW_DIR --workspace DIR` | Inspect selected maps through an installed Unreal editor in a disposable copy; repeat --map |
| `anything-to-godot export --project DIR --workspace DIR --editor EXE --platform windows --debug` | Export a Godot project to a [stable path](workspace-cleanup.md#managed-exports) for Windows, Web or Android. Use `--release` instead of `--debug` for release builds |
| `anything-to-godot clean plan --root DIR --disposable PATH [--protect PATH] --report FILE` | Preview cleanup without deleting files. Repeat `--disposable` and `--protect` for multiple paths |
| `anything-to-godot clean apply --plan FILE --receipt FILE` | Recheck the reviewed plan, delete unchanged files or directories and write a receipt |

`draft-unity2d` is an alias for `draft-unity-scene`, with identical arguments and behavior. Both produce static Sprite/UI scenes within the documented scope.

The engine report contains `schema_version=1` and an `engines` array with `id`, `name`, `status`, `conversion_available`, `inspection_available` and `cli_workflows`. IDs are `unity`, `unreal`, `cocos-creator`, `cocos2d-x`, `layaair` and `egret`. All six are `partial`. `cli_workflows` lists available commands. `conversion_available=false` refers to general whole-project conversion, not scoped drafting or inspection.

Egret lists `inspect-egret`, `convert-egret-assets` and `convert-egret-exml`; these provide offline context, image assets and bounded static EUI skins, not TypeScript/gameplay translation. See [resources](egret-workflow.md) and [EXML](egret-exml.md).

`sample_profiles` lists prepared sample-specific profiles without expanding general conversion coverage. Parse fields rather than display formatting or engine order. Successful `--json` and `migrate-sample` stdout contains JSON only. Always inspect the exit code before treating output as success.

Discovery lists core CLI commands. The [external Unity/Unreal asset helper](external-engine-assets.md) is a separate source-distribution script and is not advertised as a core project converter.

Core CLI exit codes are 0 for completion, 1 for input/output or execution errors, and 2 for usage errors. Diagnostics use stderr; unknown commands generate no output. Checkout helpers retain their own contracts.

Commands do not call a model. Native inspection requires a supplied editor and executes trusted source imports, package management and editor code in a disposable copy; it does not install editors or guarantee offline execution. `run-sample` explicitly invokes the supplied compiler and Godot headlessly; it does not execute the original Cocos engine. Other core commands do not use the network or launch source engines. Scene and asset generation require a new directory. `export` runs the supplied Godot editor and can replace an unchanged managed build. See [spec 0001](../specs/0001-cli-bootstrap.md), [spec 0002](../specs/0002-cocos2dx-2048-code-mvp.md) and [reference inputs](validation-inputs.md#cocos2dx-2048).

Native Unity/Unreal inspection and Unity static drafting ship in the wheel. From a source checkout, these tools are also available through `scripts/inspect_unity_context.py`, `scripts/inspect_unreal_context.py` and `scripts/draft_unity_sprites.py`. Inspect only trusted projects; outputs must be new directories, and temporary `work/` contents in the fixed workspace are cleaned automatically.

Skill management accepts exactly one target selector: `--user`, `--project DIR` or `--destination FULL_SKILL_DIR`. Install/update accept `--dry-run`. File status and runtime verification are distinct; see [skill management](agent-skill.md#updates-and-local-changes) for JSON statuses, customization protection and exit codes.
