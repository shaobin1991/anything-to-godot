# LayaAir inspection and static drafts

English | [简体中文](laya-inspection.zh-CN.md)

Use the offline tools to prepare a LayaAir 3.x migration. They inventory source evidence and draft supported static display structures; an agent adapts gameplay and unresolved features. Python 3.11+ is sufficient. These commands do not launch LayaAir, install an engine, access the network or call a model.

```sh
anything-to-godot inspect-laya --source /games/project --output /ports/inspection
anything-to-godot draft-laya2d --source /games/project --scene assets/Scene.ls --output /ports/static-draft
```

Outputs must be new and outside the source. The tools preserve source files and refuse existing outputs. Select a project containing one root `*.laya` metadata file, `assets/`, and optionally `src/` and `settings/`. LayaAir 1.x/2.x use different layouts and are not covered.

## Inspection evidence

`inspection-report.json` records the declared version, settings/startup scene, scripts, serialized types, resource references, unresolved UUIDs and source hashes. `assets.json` maps UUIDs to files and metadata, including script class IDs. Parsed scene/prefab documents are stored separately under `documents/`; fetch the relevant node or script instead of loading the entire project into the agent context. Script symbol lists are textual hints, not a parsed call graph.

An unresolved UUID may refer to an engine built-in or an external dependency. A metadata record does not prove the underlying file exists; check `file_exists`. The inventory does not expand prefab overrides, decode binary animation files or execute imported scripts. See [spec 0036](../specs/0036-laya-inspection.md).

## Static scene output

The draft includes native `Main.tscn`, `project.godot`, copied referenced PNGs, the inspection and `draft-report.json`. Its source-ID mapping provides target node/content paths and original properties. The target baseline is Godot 4.6.3. Transform wrappers preserve pivot/anchor offsets independently of painted geometry and child order.

Supported static representations include Scene/View/Box/Sprite containers, Image, Clip, initial Button skins, simple ProgressBar fills and plain Label/Text. Labels need font/baseline validation. Runtime scripts, animation, input callbacks, layout constraints, nine-slice rendering, custom nodes and prefab expansion remain diagnostics and adaptation work. A placeholder container preserves a location in the tree; it does not implement an uncovered node's behavior.

Clip rounding is version-specific: 3.1.4 uses ceiling division and 3.4.1 uses floor division for count-based frames. Edge padding preserves the logical size of an old-version frame extending beyond its atlas. Unverified versions with uneven frame grids are rejected rather than guessed. See [spec 0037](../specs/0037-laya-static-draft.md) and [LayaAir mappings](migration/layaair.md).

## Native builds and acceptance

Use independently installed official tooling when checking the original. [LayaAir CLI](https://github.com/layabox/layaair-cli) provides template creation, Web builds and preview commands. Keep its runtime and projects outside the tool checkout. Pin the CLI and engine separately: compiling an older project with a newer CLI does not establish old-engine compatibility.

After adapting a draft, check the source and target entry flow, interactions, state, timers and resource lifetime. Run logic headlessly and image checks through a verified non-displaying path. Generation, native import, execution and behavior comparison are separate results. Physical audio/devices and asset redistribution require their own acceptance; the tool's MIT license does not replace source and asset terms.

Before a native export, review `scene_open_candidates` and `unlisted_scene_candidates`: a literal scene transition can reference an asset omitted from BuildSettings. Review dynamic transitions separately. Static draft reports also retain duplicate exported variable bindings; resolve the actual winner against the selected runtime before connecting controls. Clip negative/out-of-range initial indices are outside the draft subset.
