# 0047: Egret EUI/EXML assets

English | [简体中文](0047-egret-exml-assets.zh-CN.md)

## Interface

`convert-egret-exml --source SOURCE --exml resource/skins/View.exml --output NEW [--width N --height N]` reads a conventional Egret 5.x project and one source-contained UTF-8 EXML file. Width/height specify the reference host size when the root has no explicit dimensions. Sources are read-only; existing output, links, escaping paths, DTD/entities and oversized/deep XML are rejected. No EXML/TypeScript executes.

Reuse spec 0045 for named PNG/JPEG and sheet resources. Generate editable Control/TextureRect/Label hierarchy, source-ID paths, raw EXML, native resources, Main.tscn, project.godot and schema_version 1 exml-report.json. A Skin is a reusable static scene asset, not a Godot script or EUI runtime. Preserve source order, reference geometry, alpha/visibility and known properties; report unknown properties and components explicitly.

## Bounded semantics

Support EUI Skin/Group/Component wrappers, Image, Label and static wrappers for Button/ToggleButton/CheckBox. Images resolve manifest keys; resource paths and theme lookups are not guessed. Retain original atlas trim metadata. For known-size untrimmed images, integer scale9Grid rectangles become editable NinePatchRect borders; trimmed/unknown-size sources and targets smaller than fixed borders remain diagnostics. BasicLayout supports numeric x/y/size, edge/center constraints and percent sizes at a fixed reference size. Constrained transformed children, non-Basic layouts, automatic text/container measurement and unsupported scale modes remain diagnostics. Do not claim responsive layout or font/pixel equivalence.

Export named static state variants using root states, state-suffixed attributes, includeIn and excludeFrom; each state has its own scene. State-driven behavior, transitions, bindings, custom components, external/nested skinName and theme defaults require adaptation. Preserve unknown input and diagnostics instead of inventing appearance or behavior. Include/exclude variants omit nodes but preserve their source metadata in the raw document. No automatic button-state controller is generated.

## Acceptance

Synthetic tests cover hierarchy/IDs, resource reuse, atlas margins, text escaping, BasicLayout geometry, states/inclusion, unsupported diagnostics, missing dimensions/resources, duplicate IDs, invalid XML, bounds and output/source protection. Independently parse trusted fixture EXML in the pinned original EUI runtime and compare actual source/Godot reference geometry and state outcomes. Include a real mutated-asset negative control. Godot import and native resource/node observations are separate from full rendering or gameplay acceptance. Keep engines and raw run evidence external.
