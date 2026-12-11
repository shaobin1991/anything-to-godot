# External Unity and Unreal asset tools

English | [简体中文](external-engine-assets.zh-CN.md)

After character import, run [serialized character validation](character-validation.md) before pose and deformation acceptance.

The source-distribution helper `scripts/import_engine_assets.py` runs external tools in an isolated Godot project. Third-party code is copied into the generated target with its license, not embedded in anything-to-godot. Supply --tool-root to use an existing copy; otherwise the helper reuses or downloads the pinned converter into an external managed cache. Editors and SDKs are not automatically installed.

This workflow imports scene assets through external converters and provides source-to-target diagnostics. Unity C# and Unreal Blueprint/C++ gameplay adaptation is handled by the agent using source context and migration rules. The asset helper is a separate source-distribution script. Original converter notices and distribution boundaries are in [third-party notices](../THIRD_PARTY_NOTICES.md).

## Dependencies and input

| Backend | Required external tool | Input |
|---|---|---|
| `unity-unidot` | [Unidot](https://github.com/V-Sekai/unidot_importer/tree/9719eaa2c5ac10c6444800913a06f28934f4dc34), MIT | An already serialized Unity Assets directory containing scenes or prefabs and their metadata |
| `unreal-layout` | [UnrealToGodot](https://github.com/vortechU/UnrealToGodot/tree/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b), MIT | A complete schema-v2 bundle: layout.json, models/ with glTF dependencies, and textures/ when referenced |

The bounded baseline is Unity 2021.3.45f2 or Unreal 5.6.1, the pinned tools above and Godot 4.6.3 Compatibility. The Unreal tool's own advertised testing covers newer engine versions; this baseline establishes only the listed small-input checks, not compatibility for arbitrary projects. Supply tools from trusted origins: they execute code inside Godot or the source editor.

Asset import requires a Godot editor build. The helper checks advertised `--headless`, `--editor` and `--import` options before starting imports; export templates without those capabilities are rejected.

## Managed dependencies

The managed flow uses scripts/engine_tools.json, with exact commits and archive/tree/license SHA-256 values. It does not follow latest branches. Default storage is LOCALAPPDATA/anything-to-godot/engine-tools on Windows or XDG_CACHE_HOME/anything-to-godot/engine-tools elsewhere, falling back to ~/.cache/anything-to-godot/engine-tools. Use --cache to choose an independent empty/owned directory.

```sh
python scripts/engine_tools.py doctor --backend unity-unidot --cache /work/cache/engine-tools
python scripts/engine_tools.py setup --backend unity-unidot --cache /work/cache/engine-tools
python scripts/engine_tools.py setup --backend unreal-layout --cache /work/cache/engine-tools
```

doctor performs read-only file/license/provenance checks and reports ready, missing or modified; it does not download, execute an engine or prove native compatibility. setup obtains a missing pin from the recorded HTTPS GitHub archive, validates it, preserves original notices and publishes only a complete cache entry. Modified entries fail without replacement. Acquisition scratch is cleaned; installed tools stay in the external cache. No source-editor executable, activation or license entitlement is included.

Import without --tool-root uses the same acquisition path automatically. --offline forbids downloads and requires a verified entry. An explicit --tool-root takes precedence and never downloads; intentional custom variants retain their supplied license and recorded hashes. Changing a pin requires reviewing upstream code, notices and compatibility before updating the manifest.

## Import Unity assets

Use a Unity-generated, saved source snapshot; do not hand-write approximate Unity serialization for a production migration. Native batch preparation follows [Unity's command-line interface](https://docs.unity3d.com/2021.3/Documentation/Manual/EditorCommandLineArguments.html). The Godot-side import itself does not need Unity running.

```sh
python scripts/import_engine_assets.py --backend unity-unidot --source /source/Assets --cache /work/cache/engine-tools --godot /tools/godot --output /ports/unity-assets --workspace /work/checks/unity-import
```

Open one of the scenes listed in asset-import-report.json. Hierarchy, supported meshes/materials and components are handled by Unidot. C# files are listed as unconverted_scripts; inspect unsupported components and upstream diagnostics before adapting behavior. UI, custom shaders, humanoid animation and FBX conversion are not established by this helper's small primitive-scene checks.

The staging-only `unity.unidot.nested-sequence` patch supports compact nested Sprite outline/physicsShape sequences without changing the cache. This fixes metadata parsing only. The pinned backend does not implement 2D component conversion such as SpriteRenderer and Rigidbody2D; UGUI needs separate adaptation. An Assets-only snapshot can omit package-owned UI script GUIDs or references missing from the source itself. Import errors remain failures even with a successful upstream receipt; do not suppress errors or fabricate GUID targets to claim complete import. These backend coverage or source dependency gaps do not establish missing Godot capabilities.

## Inspect Unity gameplay context

Opt-in [reference UGUI layouts/text](migration/unity-ui.md) require `--ui` and the source project's existing UGUI package. This adds conditioned overlay geometry and properties at the requested dimensions, not player-rendered or runtime UI acceptance. Default inspection does not inject the UGUI-specific exporter.

For a bounded static 2D snapshot independent of Unidot, use the [Sprite draft helper](migration/unity-sprites.md) after native inspection. It optionally drafts a covered orthographic camera; UI, physics and gameplay remain unconverted. Inspection accepts `--width`/`--height` (default 1280×720) for native camera projection samples at an explicit reference aspect without rendering or play mode.

`scripts/inspect_unity_context.py` uses an installed Unity editor to inspect selected saved scenes. It copies Assets, Packages and ProjectSettings into fixed disposable scratch, then runs `UnityMigrationContext.cs`. The source remains untouched; Library is not copied. Use the matching editor and trusted source: package imports and scene loading can execute editor callbacks without play mode. Dependencies outside those three directories are not copied or installed.

```sh
python scripts/inspect_unity_context.py --source /source/unity-project --unity /tools/Unity --scene Assets/Main.unity --output /ports/unity-context --workspace /work/checks/unity-context
```

Repeat `--scene` for additional scenes. Output must be new and independent. `unity-context.json` records scene hashes, node/Transform global IDs, sibling-index hierarchy paths, attached MonoBehaviour types, script paths/hashes, enabled state, declared lifecycle/physics callback signatures and serialized properties, including hidden fields. Object references retain global IDs and available asset paths; the node table resolves scene GameObject/Transform references. Scalar values and object references are supported; other property kinds have `value_supported=false`, with nested properties inspected where exposed. Values are strings with invariant numeric formatting. Missing scripts are explicit gaps.

Each scene also has `audio_sources`, separate from MonoBehaviours: component identity/enabled state and selected serialized clip, output-mixer-group, playback, gain, pan and bypass fields. References use the same resolved/null/missing contract. These records expose routing dependencies for agent inspection; they do not translate AudioMixer effects, snapshots or audio output. The native Sprite fixture also checks a saved AudioSource with nondefault gain/pitch/loop and null clip/mixer routes.

Use `--audio-pcm` to export readable main AudioClip dependencies as interleaved little-endian float32, with effective importer settings, native rate/channels and hashes in `audio_clips`. The option requires the source Audio module. It does not change importer load modes, copy mixer output or establish player equivalence. Unavailable reads remain explicit. See [the PCM inspection contract](../specs/0035-unity-audio-pcm.md).

Nodes also list every attached component type. Each scene has `dependencies` from Unity?s native recursive serialized dependency query, including asset GUIDs, available source hashes and package name/version. Sub-assets include type and string `local_id` values to preserve 64-bit identity in JSON consumers. Sprite records include pixels-per-unit, pixel rect/pivot and physics contours; these are source metadata, not converted Godot resources. Native APIs identify and hash package scripts without copying/translating source or exporting package installation paths. The query does not prove dynamic-loading coverage or that every reference is valid.

`source-inventory.json` records copied-input hashes; the launcher checks the original again before publication. Editor/compile failure, changed source, missing receipts and existing output cannot publish a result. The latest `unity-context.log` stays in the workspace; disposable files are cleaned.

Use this context with the asset import report and original declarations to select an agent migration unit. Check callback timing, field references and ownership using the [foundation rules](migration/foundations.md), fetching callers and dependencies as needed. Declarations do not establish execution order or a call graph. Prefab-only logic, runtime-created objects, nonserialized state, ScriptableObject contents and package-only logic require separate inspection. No source-to-target node correspondence or C# behavior conversion is claimed; `behavior_verified` remains false. Native acceptance is bounded to Unity 2021.3.45f2.

The read contract follows official Unity 2021.3 [SerializedProperty.Next](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SerializedProperty.Next.html), [SerializedObject.GetIterator](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/SerializedObject.GetIterator.html) and [GlobalObjectId](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/GlobalObjectId.html) definitions. Exported declarations and values are editor observations, not validated Godot mapping rules.

## Export and import Unreal assets

Run the pinned exporter inside a disposable copy of the source project with Python Editor Script, Editor Scripting Utilities and glTF Exporter enabled. Unreal creates editor/build state, so do not run this stage directly against the protected original. Use [Epic's Python command-line interface](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python?application_version=5.6), explicitly loading the intended map before export.

The upstream callable entrypoints are export_all_level_meshes and export_level_to_json in UnrealToGodot/Content/Python. Pass explicit export paths, show_dialogs=False and godot_project_dir pointing to a new bundle directory. Disable landscape, foliage, navigation, decals and post-processing for this bounded helper. Export meshes and layout together; preserve models/ and textures/ relative paths. A layout alone is not a complete input.

```sh
python scripts/import_engine_assets.py --backend unreal-layout --source /exports/ue-bundle --cache /work/cache/engine-tools --godot /tools/godot --output /ports/unreal-assets --workspace /work/checks/unreal-import
```

Open ImportedLevel.tscn. This path invokes the upstream Godot importer; the upstream direct-.tscn writer is a separate route. The wrapper rejects unsupported nonempty environment/terrain/foliage/navigation/decal sections, escaped or missing textual-glTF dependencies, and reported importer errors. Upstream warnings remain in the result. Complex materials, animation, collision fidelity and gameplay require independent acceptance.

The pinned importer's audit also rejects a scene when no material has an albedo texture, even for intentionally untextured materials. This wrapper retains that failure rather than assuming it is harmless. Such inputs remain outside its accepted subset; do not add a dummy texture or suppress audit errors to claim source-material equivalence.

After publishing or moving a generated project, open it in the editor or run Godot with --headless --editor --path TARGET --import before a headless scene check. Import caches are intentionally not distributed. A runtime launch without rebuilding glTF/texture imports can produce missing geometry despite the serialized scene existing.

## Inspect Unreal migration context

Use the source-distribution helper with a matching installed Unreal editor and trusted project:

```sh
python scripts/inspect_unreal_context.py --project /source/Probe.uproject --unreal /tools/UnrealEditor-Cmd --map /Game/Main --output /ports/unreal-context --workspace /work/checks/unreal-context
```

Repeat `--map` for more saved `/Game` map packages, without `.umap`. The launcher copies Content, Config, Plugins, Source, Binaries and the selected project descriptor to owned disposable scratch. It enables PythonScriptPlugin and EditorScriptingUtilities only in that copy, installs nothing and does not compile native modules. Native projects need compatible prebuilt binaries; external plugin/code dependencies need separate preparation. Loading a map can execute construction/editor code, so trusted input is required even without play mode. The inspection runs unattended with null RHI and no sound.

`unreal-context.json` records loaded actor object paths, labels, classes (including generated Blueprint classes), parent attachments, world location in centimeters, rotation in pitch/yaw/roll degrees, scale, tags and component paths/classes. The component subset includes attachment parent, static mesh, material slots, light intensity and point-light attenuation radius. This is not a complete property export. Actor labels are not identities: use object paths within the selected saved map. Direct on-disk hard/soft package dependencies come from the asset registry; they are not a transitive dependency or runtime call graph. `native_sources` lists copied C/C++ headers/sources and C# build files; source hashes are in `source-inventory.json`.

The launcher rejects existing/overlapping output, escaped maps, redirected input entries, editor failure, missing receipts and changed source. Scratch is cleaned after success/failure and the latest editor log remains in the workspace. Saved source files are hashed again before publication. Not all actors are necessarily loaded: streaming levels, World Partition external actors, package-only logic, Blueprint graphs/events, C++ bodies and gameplay timing remain explicit gaps. No target correspondence, gameplay conversion or behavior equivalence is established; `behavior_verified=false`.

This contract uses official UE 5.6 [EditorActorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/EditorActorSubsystem?application_version=5.6), [LevelEditorSubsystem](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/LevelEditorSubsystem?application_version=5.6) and [AssetRegistry](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AssetRegistry?application_version=5.6) APIs. The bounded native acceptance uses UE 5.6.1 with an editor-created Blueprint actor and attached light; it verifies class linkage, distinct object paths for duplicate labels, attachment, position, tags, light values and a saved-map package dependency. This source context supplements the asset import report for agent adaptation; it does not replace independent Godot behavior checks.

### Game entry is separate from placed actors

The context exporter also records the map's WorldSettings GameMode override and the native [GameMapsSettings](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/GameMapsSettings?application_version=5.6) project default. For the selected candidate it reads default HUD, PlayerController, Pawn and GameState class references through the native class default object. These classes can implement the entire game without being placed in the saved level. Read their original declarations even when the actor list appears empty. URL options, aliases, map prefixes and dedicated-server overrides are not resolved; this candidate is not a universal runtime GameMode selection result. Native defaults, rather than a similarly named key in an arbitrary INI file, define the observed project fallback.

## Output, diagnostics and cleanup

The destination must not exist and must not overlap source, dependency, product or scratch directories. The helper hashes source files before and after a successful import, records dependency and integration hashes, and publishes the target only after a fresh engine receipt and generated scenes exist. It does not reimport over a user's edited project.

The fixed owned workspace retains report.json and stage logs; generated staging and import caches are cleaned. Generated targets retain external-tool notices and the project license. The automation plugin is not enabled or shipped as part of ordinary target startup.

status=asset_imported establishes asset generation only. behavior_verified remains false. diagnostics_present and importer_diagnostics must be reviewed even when generation completes. Godot 4.6.3 headless runs can emit upstream shutdown/resource-leak diagnostics; these remain visible and are not a clean runtime or release-acceptance claim. See [testing](testing.md) and [specification 0029](../specs/0029-external-engine-assets.md).

## Version-scoped rules

### Unreal scene-instance overrides

ID: `unreal.layout.scene-instance-overrides`. Verification: bounded native save/reload check in Godot 4.6.3.

The pinned importer stops owner traversal at imported scene instances. Child material overrides, visibility ranges and shadow settings are omitted on save unless that instance is editable. The wrapper marks it editable only in staging, requires the recognized original helper block and records source/patched hashes. An unknown or already-patched helper fails before import; the dependency cache is unchanged. This does not update the pinned exporter/importer pair or enable newer features.

Unreal input validation accepts the pinned root fields for version, level/project metadata, counts, meshes, actors and lights. Any other nonempty top-level field is rejected before engine launch, including cameras, audio, reflection probes, cables and future extensions. Empty/null feature sections remain allowed. Matching schema-v2 alone does not establish feature support; this check is not a complete validator for nested materials or gameplay.

```sh
python -B tests/check_unreal_scene_owners.py --tool-root /cache/unreal-to-godot --godot /tools/godot --workspace /work/checks/unreal-owners
```

The original synthetic model is edited through the real owner helper, saved and reloaded in a fresh process. The original must lose the three declared child settings; the staged patch must preserve them. Require exit 0 and report `passed=true`; logs remain external. Headless editor shutdown warnings remain visible. This proves property persistence, not clean shutdown, full gameplay or GPU rendering. See [Godot editable scene instances](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-set-editable-instance).

### Unity Camera.orthographicSize

ID: `unity.unidot.camera-size`. Evidence: official-definition, document-derived and bounded runtime-observed. Verification: partial.

[Unity](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Camera-orthographicSize.html) defines half the vertical viewing size. [Godot Camera3D.size](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html#class-camera3d-property-size) is the full size of the preserved axis. With KEEP_HEIGHT and matching units, use target size = 2 * source orthographicSize. Lens shift, physical cameras, viewport rectangles and other aspect modes require separate mappings.

The [pinned Unidot adapter](https://github.com/V-Sekai/unidot_importer/blob/9719eaa2c5ac10c6444800913a06f28934f4dc34/object_adapter.gd#L6118) applies an upper clamp that collapses ordinary sizes. The helper modifies only its staging copy to apply the full-height mapping with a positive lower bound. It requires the exact recognized camera expression and refuses an unrecognized expression rather than guessing. Original dependency hashes and the patched-file hash are recorded; the cache is unchanged. This is a local compatibility adaptation, not an upstream fix claim.

### Coordinate conventions belong to the backend

ID: `unity.unidot.space`. Verification: partial. The pinned Unidot path reflects X for source positions; the bounded translation/scale hierarchy checks use (-x,y,z). Do not apply a second generic Z reflection to its generated scenes.

ID: `unreal.layout.space`. Verification: partial. The pinned exporter maps actor locations in centimeters to Godot meters as (y,z,-x)*0.01. Mesh-local glTF axes and collision-local axes are a separate convention. Validate composed world geometry, not only actor origins or a naive scale-component reorder. Definitions and implementation are in the pinned tool's [shared transform helper](https://github.com/vortechU/UnrealToGodot/blob/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b/UnrealToGodot/Content/Python/ue2g_common.py) and [Godot importer](https://github.com/vortechU/UnrealToGodot/blob/fb4f8cf1fe1021ae3762762f8ad68f36b0228d3b/addons/unreal_importer/import_unreal_layout.gd).

These rules cover simple serialized hierarchy, nonuniform scale, static mesh bounds, a basic material/texture and light range. Rotated hierarchies, mirrored winding, complex colliders, full rendering and complete games remain separate tests. Actual run inputs, versions, observations and negative controls belong in validation reports.

### Unity WaitForSeconds and cancellation

ID: `unity.wait.callback-phase`. Basis: official-definition, document-derived and bounded runtime-observed. Verification: partial; native Unity 6000.3.18f1 and Godot 4.6.3, fixed 50 Hz callback observations.

[WaitForSeconds](https://docs.unity3d.com/6000.3/Documentation/ScriptReference/WaitForSeconds.html) uses scaled time, begins its wait relative to frame end and resumes on a later eligible frame. [SceneTreeTimer](https://docs.godotengine.org/en/4.6/classes/class_scenetreetimer.html) is processed after the current frame's nodes. Match scheduling origin, pause/time-scale policy, observation phase and cancellation separately. A countdown in `_process` is not automatically the same coroutine contract.

The bounded gameplay check detected an AI move one observation frame early despite matching final outcomes. Aligning the source wait origin/phase resolved the recorded checkpoints; this does not justify adding a fixed frame to every timer or claiming variable-framerate equivalence. Record intermediate waiting states and event frames, not only results after a long wait. Reset must invalidate pending callbacks and stale model references. Preserve random decisions consumed before cancellation; choosing them only when the delayed action executes changes subsequent behavior. Candidate implementations include a correctly phased timer/coroutine scheduler and explicit cancellation tokens; this entry does not add a general executable coroutine converter.

### Unreal AHUD screen coordinates

ID: `unreal.hud.screen-space`. Basis: official-definition and document-derived; bounded runtime-observed in UE 5.6.1/Godot 4.6.3. Verification: partial.

[AHUD drawing](https://dev.epicgames.com/documentation/en-us/unreal-engine/API/Runtime/Engine/GameFramework/AHUD?application_version=5.6) uses screen coordinates; [DrawRect](https://dev.epicgames.com/documentation/en-us/unreal-engine/BlueprintAPI/HUD/DrawRect?application_version=5.6) takes an upper-left position and pixel dimensions. Godot CanvasItem drawing is a candidate for matching an explicit HUD projection. Do not apply the 3D centimeter-to-meter mapping to screen pixels or to a game's own normalized state. Preserve its projection, aspect fitting, draw order and input sign separately. A game can be entirely HUD-drawn, with no mesh export to perform.

Verify primitive/blend behavior in the selected renderer. The bounded native comparison observed opaque scan lines despite a translucent source line color; the port matches that observed output. This is not a universal rule that all Unreal line drawing ignores alpha. Rasterization, font rendering and other render passes need their own visual evidence. Use [independent gameplay traces](gameplay-traces.md) for logic rather than accepting matching screenshots as behavior equivalence.

Minimal parser check (requires the pinned external Unidot and Godot):

```sh
python -B tests/check_unidot_sequences.py --tool-root /cache/unidot --godot /tools/godot --workspace /work/parser-check
```

Checks multiple outlines, physicsShape and subsequent sibling fields, with a failing unmodified-parser control. Keeps latest reports/logs and cleans disposable projects.

Native query references (Unity 2021.3): [GetDependencies](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AssetDatabase.GetDependencies.html), [TryGetGUIDAndLocalFileIdentifier](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/AssetDatabase.TryGetGUIDAndLocalFileIdentifier.html), [PackageInfo](https://docs.unity.cn/2021.3/Documentation/ScriptReference/PackageManager.PackageInfo.html), [Sprite.pivot](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-pivot.html).
