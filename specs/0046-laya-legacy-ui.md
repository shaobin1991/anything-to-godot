# 0046: Legacy LayaAir UI drafts

English | [简体中文](0046-laya-legacy-ui.zh-CN.md)

## Interface and scope

`draft-laya-ui --source SOURCE --scene laya/pages/View.ui --source-version 1.7.19.1beta --output NEW` adapts one legacy .ui document into the shared static scene writer. It does not impersonate a LayaAir 3.x project or require its UUID metadata. Only the declared legacy version is currently accepted. When bin/libs/laya.core.js is present, its Laya.version must match; an absent core leaves the version explicitly user-declared. No source engine or scripts execute.

Read legacy type/props/child/compId, normalize known finite numeric strings, and preserve unique component IDs and exported variable bindings. Resolve local PNG skins under laya/assets, rejecting redirected or escaping paths. Duplicate IDs and malformed properties fail. Missing/unsupported assets and behaviors produce diagnostics. Preserve raw source-ui.json, source hashes and version evidence alongside the draft.

Reuse the current Laya 3.x static writer, including containers, supported skin visuals, Clip regions, source transforms and child order. Initial Button skin only: no callbacks, hover/pressed behavior or labels are implied. Legacy Clip uses ceiling division, retaining trailing padding with AtlasTexture margins. Calculate anchor offsets after skin/frame dimensions are resolved; explicit pixel pivots remain independent. Nine-slice, auto-layout, container auto-size, animation, scripts and complete font/layout equivalence are not provided. Animations remain in raw input and produce diagnostics.

## Output and protection

Produce Main.tscn, project.godot, copied PNGs, notices and schema_version 1 draft-report.json. The report retains source_version, source_schema=legacy-ui, target baseline 4.7.2, mappings, resolved sizes/pivots, variable bindings, diagnostics and runtime_verification=not_run. A static generated scene is not behavior acceptance. The viewport uses root declared width/height or explicit defaults, not a reconstructed game camera.

Source and output stay separate; existing output is refused. Stage output and publish only on success; invalid inputs return 1. Apply existing file/JSON limits, depth 64 and bounded node counts. Copy source notices only when present, with a separate tool notice. Do not include source engines or whole games in the tool distribution.

## Acceptance

Synthetic checks cover numeric normalization, uneven Clip slices, inferred-size anchors, explicit pivots, IDs/bindings, unsupported diagnostics, source immutability, existing output protection, version mismatch, invalid values and escaping paths. Retain modern Laya draft regressions for shared changes. Independent native comparison uses original View.createView and loaded Godot nodes at the same source initialization state; compare transforms, resolved size/pivot, visibility and alpha with declared numeric tolerances. Do not infer animation, button interaction or pixel equivalence. Full inputs and run history stay external.
