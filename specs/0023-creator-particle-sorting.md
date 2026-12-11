# Creator particle batch sorting

English | [简体中文](0023-creator-particle-sorting.zh-CN.md)

Status: bounded alpha-particle sorting adapter and native positive/negative controls; full rendering acceptance remains separate.

## Definition and scope

Godot [VisualInstance3D](https://docs.godotengine.org/en/4.6/classes/class_visualinstance3d.html) distinguishes sorting by AABB center from sorting by node position. A higher sorting offset places otherwise colocated objects on top. Splitting one source particle batch into many CPUParticles3D nodes can introduce depth reordering by each particle system's moving bounds. An increasing offset of only 1e-5 cannot override a larger center-depth difference.

For the Creator 3.3.2 adapter's alpha-blended material technique 1, set `sorting_use_aabb_center=false` and retain bounded per-cohort offsets. Other source versions keep their prior path. This restores the tested explosion's batch order without moving geometry, changing colors, advancing frames differently or disabling depth testing. Node pivots at different depths, arbitrary source particle sorting, interacting transparent batches and death-reordered cohorts require separate evidence; do not infer engine-wide sorting equivalence.

## Explicit batch pivot and priority

For the supported Creator 3.3.2/3.4.2 alpha techniques 1/4, emitter metadata `creator_particle_batch_pivot=true` opts into sorting relative to the emitter's global pivot. Compensate each native node's camera-depth displacement through `sorting_offset`, retaining the existing cohort offset. This changes sorting only, not geometry, depth testing, color or simulation. With the flag absent, keep the existing behavior.

Use the view axis from [Camera3D.get_camera_transform](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html#class-camera3d-method-get-camera-transform), not an unadjusted scaled node basis. The [versioned implementation](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/3d/camera_3d.cpp) orthonormalizes the camera transform. The fixture explicitly allows scaled node bases with `set_disable_scale(false)`; default Camera3D suppresses node scale. Raw camera-scale depth compensation must fail this scaled-basis control.

Metadata `creator_particle_render_priority` is an optional integer in Godot's range `[-128,127]`. It overrides the mapped material priority before material duplication. Set it only from a verified source ordering policy; scene sibling indices are not a general source-to-target priority mapping. Native priority precedes depth, so assigning distinct priorities to batches at different depths can produce an incorrect result.

Encoding a source shader tie-break as a target priority is limited to isolated groups that stay at the same depth. Pooled or overlapping effect instances at different depths need the source priority/depth/tie order preserved across instances; do not assign global prefab ranks from one isolated capture.

The pivot option requires one active camera per viewport and a source batch depth defined by its emitter pivot. `refresh_particle_sorting()` updates offsets during normal processing; after direct manual emission or moving a camera in paused/manual playback, call it explicitly before rendering. Camera processing order, simultaneous views, source shader tie-breaking, arbitrary inter-batch transparency and death-reordered cohorts require separate validation. Do not enable this merely because a material fixture passed.

## Checks

The [batch fixture](../tests/engine/creator_particle_batch_fixture.gd) exercises the runtime's `refresh_particle_sorting()` with native half-alpha red/blue meshes. Copy it and the current runtime into an external Compatibility project and attach the fixture script to a Node3D root. Set `case_json` with `origin`, nonzero `direction`, `separate_batches`, `compensated` and optional `force_priority`/`camera_scale`; read `case_state` and capture a 128×128 viewport. Compare the central 32×32 RGB region. This is a native sorting control, not particle motion or original-engine parity.

For one batch, compensation must put later blue over red despite their moving pivots; without it, nearer red wins. For two batches with equal priorities and reversed particle depths, compensation must put the nearer red batch over blue. Forcing blue to a higher priority deliberately reverses this correct depth result. Across front/back/oblique directions, zero/translated origins and an additional nonuniform camera-scale control, all 35 controls pass in native offscreen Godot 4.6.3 and in a standard Godot 4.6.3 Web Release; the dominant channel exceeds the other by more than 20/255. Geometry and observation state stay unchanged by sorting. No source game assets are required; Agent Engine is optional.

`tests/engine/validate_creator_particle_sorting.gd` uses two native one-particle systems at the same node pivot, with opposite Z velocities, red/blue half-alpha quads, and a small higher offset on blue. On Godot 4.6.3 Compatibility, pivot sorting must put blue on top; enabling AABB-center sorting must put nearer red on top. The center pixel therefore has blue greater than red by 0.08 in the first case, and red greater than blue by 0.08 in the control. Require clean stderr. Run with `--resolution 180x180 --fixed-fps 60 --path TARGET --script ABSOLUTE_TEST_PATH -- --output NEW_JSON`; the unfocusable/non-topmost window renders internally at 128x128.

Use foreground-normalized checks for sparse transparent effects in addition to scene-region metrics. Native sorting controls do not establish texture, timing, prewarm or complete-scene equivalence. Canonical rule: `cocos-creator.v3.particle.batch-sorting`.
