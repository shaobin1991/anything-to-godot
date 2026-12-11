# 0006 — Official rigid-body physics scene migration

English | [简体中文](0006-official-physics.zh-CN.md)

External input contract: configure `ANYTHING_TO_GODOT_VALIDATION_ROOT` as described in [external validation inputs](../docs/validation-inputs.md). Reference games and prepared gameplay templates are not bundled.

Status: Implemented, for the interactive scene and bounded checks. Full player-experience equivalence is not established; see [evidence and limits](../docs/validation-inputs.md#official-physics).

## Scope and inputs

Port the official Cocos2d-x 3.17.2 `PhysicsDemoOneWayPlatform` scene and its required helpers from `tests/cpp-tests/Classes/PhysicsTest`. This is a complete interactive scene within the official test application, not a port of the entire test suite. Source tag, file hashes, selected assets and notices must be pinned. Godot target: 4.6.3 / GDScript.

## Behavior contract

Preserve the source-space 960x640 layout, downward gravity of 98 units/s², a horizontal floor at y=50, a centered 200x50 static platform, and the initial ball at center minus (0,50), moving upward at 150 units/s. The ball passes through the platform from below and collides from above. Preserve source sprite scaling, body dimensions and material intent; provide pointer dragging and debug visibility. The standalone host replaces test-suite navigation only; document any changes to that host separately.

Keep source and outputs separate. Generation validates source hashes, writes a new independent output and reports unsupported behavior and physics-backend differences. An existing output must be rejected. Prepared output is agent-authored migration material, not an automatic C++ converter. Do not claim dual migration-mode support from a single template.

## Acceptance and evidence

Run the original scene with the actual Cocos engine, retaining extracted original methods and explicit harness changes. Run Godot import and interactive/automated flow checks. Record initial geometry, fixed-step trajectories, pass-through, landing, drag cleanup and screenshots when rendering is available. Compare results instead of assuming the two physics solvers are interchangeable. Source contact-normal filtering and Godot one-way collision are a scoped alternative requiring evidence.

Implemented checks use a 361-record fixed-step script, including pointer-down/move/release. The source-position regression has an explicit half-pixel bound; all position checks pass after scoped native-backend adaptations. This narrower regression does not replace the full acceptance goal. The strict velocity comparison and broader device/interaction coverage remain unresolved and must remain visible in reports. See [physics mappings](../docs/migration/cocos2dx-physics.md).

A runnable target or a qualitative landing check alone does not establish player-experience equivalence. Quantify known differences; visual and real-device/manual checks remain explicitly pending if not performed. Test-suite navigation is outside this scene's scope, but gameplay, layout and physical interaction are not silently omitted.
