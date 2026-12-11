# Basic game migration coverage

English | [简体中文](foundations.zh-CN.md)

Start with the source family and version, then the subsystem and member. The documentation baselines are Cocos2d-x 3.17.2, Cocos Creator 3.3.2 and Godot 4.6/GDScript; existing engine checks used Godot 4.6.3. A major/minor manual is not a patch-specific guarantee. Platform, renderer, physics backend and project settings remain part of each rule's scope.

The foundation entries below are **document-derived proposals with runtime verification `unverified`**. They do not add executable converters. Existing narrower implementation and validation claims remain in their canonical API entries and are linked rather than upgraded. A minimum check describes a test to perform; it is not an executed result.

## Source navigation

| Capability | Cocos2d-x | Cocos Creator | Minimum check |
|---|---|---|---|
| Entry and scene changes | [Application / Director](cocos2dx-foundations.md#application-and-director) | [Director and component startup](cocos-creator-foundations.md#director-and-component-startup) | ENTRY |
| Game loop and scheduling | [Scheduler](cocos2dx-foundations.md#scheduler-and-updates) | [Component update and schedule](cocos-creator-foundations.md#component-update-and-schedule) | LOOP |
| Coordinates and units | [Node / View](cocos2dx-foundations.md#node-and-view-coordinates) | [Node / UITransform](cocos-creator-foundations.md#node-and-uitransform-coordinates) | SPACE |
| Hierarchy | [Node ownership and order](cocos2dx-foundations.md#node-hierarchy) | [Node and Prefab](cocos-creator-foundations.md#node-and-prefab-hierarchy) | TREE |
| 2D display | [Sprite / texture regions](cocos2dx-foundations.md#sprite-display) | [Sprite / SpriteFrame](cocos-creator-foundations.md#sprite-and-spriteframe) | DISPLAY |
| Text | [Label](cocos2dx-foundations.md#label) | [Label and RichText](cocos-creator-foundations.md#label-and-richtext) | TEXT |
| UI | [Widgets and layout](cocos2dx-foundations.md#widgets-and-layout) | [Canvas / Widget / Layout](cocos-creator-foundations.md#canvas-widget-and-layout) | UI |
| 3D | [Sprite3D](cocos2dx-foundations.md#sprite3d) | [MeshRenderer](cocos-creator-foundations.md#meshrenderer) | MODEL |
| Camera | [Camera](cocos2dx-foundations.md#camera) | [Camera](cocos-creator-foundations.md#camera) | CAMERA |
| Easing and animation | [Actions / Animate](cocos2dx-foundations.md#actions-and-animation) | [Tween / Animation](cocos-creator-foundations.md#tween-and-animation) | ANIMATION |
| Files and saves | [FileUtils / UserDefault](cocos2dx-foundations.md#fileutils-and-userdefault) | [sys.localStorage](cocos-creator-foundations.md#syslocalstorage-and-files) | SAVE |
| Network | [HttpClient / WebSocket](cocos2dx-foundations.md#httpclient-and-websocket) | [Platform network APIs](cocos-creator-foundations.md#platform-network-apis) | NETWORK |
| Memory | [Ref / C++ ownership](cocos2dx-foundations.md#ref-and-cpp-ownership) | [Node / component destruction](cocos-creator-foundations.md#node-and-component-destruction) | MEMORY |
| Asset load and unload | [TextureCache](cocos2dx-foundations.md#texturecache) | [Asset Manager](cocos-creator-foundations.md#asset-manager) | ASSET |
| Batching and basic performance | [SpriteBatchNode](cocos2dx-foundations.md#spritebatchnode-and-performance) | [UI batching / instancing](cocos-creator-foundations.md#batching-and-performance) | RENDER |
| Particles | [ParticleSystem](cocos2dx-foundations.md#particles) | [ParticleSystem modules](cocos-creator-foundations.md#particles) | PARTICLE |
| Physics | [PhysicsWorld / PhysicsBody](cocos2dx-foundations.md#physics) | [PhysicsSystem / colliders](cocos-creator-foundations.md#physics) | PHYSICS |
| Input | [EventDispatcher / Touch](cocos2dx-foundations.md#input) | [Input events](cocos-creator-foundations.md#input) | INPUT |

## Evidence and implementation

Use [the rule template](RULE_TEMPLATE.md). Keep these fields separate:

| Field | Meaning |
|---|---|
| Basis | `official-definition`, `document-derived`, `runtime-observed`; list all applicable bases and which claim each supports |
| Definition | What the versioned source and target references actually define; mark ambiguities or missing definitions |
| Mapping | The conversion inference and its preconditions; identify direct, configuration, composition or custom-adapter relations |
| Implementation | `proposed`, an actual implementation link with its subset, or explicitly unsupported behavior |
| Verification | Existing `unverified`, `partial`, `verified-in-scope`, `stale`, with exact claims and evidence |
| Dependencies | Coordinate, time, lifetime, import or rendering rules this mapping relies on |

A rule may have official definitions and a tested inference at the same time. A runtime observation without an official explanation remains an observation. Changes to a dependency, backend or version can invalidate downstream results. An error inside the existing scope first calls for checking configuration, implementation and the test itself; a minimal counterexample can then justify changing the rule. Keep historical results scoped to their actual versions.

## Minimum validation contracts

Use the same input and an explicit expected observation in source and target. Store temporary projects, probes and run output externally. Small formal synthetic regression fixtures may be maintained in `tests/fixtures/`.

| Check | Minimum cases and observations |
|---|---|
| ENTRY | Cold launch, scene A to B to A, persistent service and background/foreground; record initialization and cleanup counts |
| LOOP | Two dependent updates, one delayed and one recurring callback, pause/resume and two frame rates; record order and elapsed simulation time |
| SPACE | Origin, signed unit axes, non-square rectangle and anchor, transformed parent, local/world round trip, viewport corners; use asymmetric markers |
| TREE | Add/reparent/detach/free, sibling draw order and save/reinstantiate; check lifetime and serialized ownership independently |
| DISPLAY | Trimmed atlas region, pivot, flip, scaling, transparency, clipping and screen edges at equal viewport resolution |
| TEXT | Digits, multiline, wrapping, CJK/RTL as required, fallback and outline; compare string, bounds, baseline and pixels separately |
| UI | Two aspect ratios, anchor/resize, button press/release, clipping, focus and touch; inspect visual and hit rectangles |
| MODEL | Asymmetric mesh, material slots, normals/winding, scale and parent rotation; add bones/blend shapes only when used |
| CAMERA | Orthographic and perspective landmarks, aspect change, near/far clipping, layer mask and two cameras; compare projected points |
| ANIMATION | Absolute/relative changes, sequence/parallel, repeat 1/2, easing endpoints/midpoint, callback counts and owner removal |
| SAVE | Missing file/key, Unicode and numeric round trip, restart, old format, malformed data and write failure; specify required durability |
| NETWORK | Controlled local endpoint: success, HTTP error, transport error, timeout, cancellation, scene exit and text/binary messages |
| MEMORY | Repeated create/remove/destroy, pooled reuse, stale callback, shared resource and reference cycle; check retained owners, not only RSS |
| ASSET | Shared asset, async completion after owner exit, missing resource, reload and dropping the last owner; distinguish CPU/GPU release timing |
| RENDER | Compare image first; then draw calls/frame time at fixed settings with shared/split materials, clipping and overlapping transparency |
| PARTICLE | Birth, module curves and spaces, prewarm/resume, fixed random inputs, expiration, varied backgrounds and frustum edges |
| PHYSICS | Units, scaled shape, gravity, resting contact, bounce/friction, filters, continuous/discrete detection, contact skin/margins, solver correction, trigger/joint behavior and fixed-tick traces across repeated impacts |
| INPUT | Pointer IDs, press/move/release/cancel, focus loss, GUI consumption and viewport/camera conversion |

For physics comparisons, align whether each sample is taken before or after simulation. Compare event order, scores, velocities and positions independently, including moving-body impacts and simultaneous contacts. A short trace passing before later divergence establishes only that horizon. Extend it across repeated rebounds before claiming gameplay equivalence; retain longer-run failures. A matching library name does not establish the same collision-detection mode or solver settings.

These contracts are not a new automatic test runner. Execute only the checks relevant to the claim, record commands actually run and keep untested combinations explicit. Correctness precedes optimization; a lower draw-call count is not evidence of equivalent output or faster execution.

For isolated sparse effects, compare foreground overlap and foreground color error as well as scene-region measurements. Empty background can dilute a missing, displaced or misoriented effect until a broad region passes. Keep isolated and composite claims separate.

## Transparent sprite ordering

`unity.sprite.mesh` — basis: [Unity 2021.3 Sprite.vertices](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-vertices.html) and [Sprite.triangles](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Sprite-triangles.html); mapping: document-derived, general conversion runtime-unverified. A Sprite's rendered silhouette can come from importer mesh geometry even when every source PNG pixel is opaque. Preserve native vertices, indices and UVs alongside pivot, pixels-per-unit, material and transform. Image rectangle/pivot conversion alone cannot reproduce custom outlines. Convex constant-color contours can use Polygon2D after a scoped check; arbitrary textured meshes, holes and triangulation need their actual topology. Compare per-object silhouette overlap as well as bounds: a square and a circle can have identical bounds. The static Sprite draft currently emits rectangles and reports mesh topology as a gap.

`unity.2d.transparent-order` — basis: [Unity 2021.3 2D sorting](https://docs.unity3d.com/2021.3/Documentation/Manual/2DSorting.html); mapping: document-derived, general conversion runtime-unverified. Preserve sorting-layer value and order before resolving transparent camera distance; also retain render queue, SortingGroup, sort point and camera/project transparency-sort mode. In orthographic mode the distance criterion follows the camera view direction, so equally ranked sprites at different depths cannot be replaced by hierarchy order. A fixed +Z camera can use back-to-front Z ranks for a static snapshot only after excluding custom axes, groups and shader/depth overrides. Keep equal-distance ties explicitly unresolved unless independently verified. Reparenting or flattening must preserve the resulting draw order. Check an overlapping foreground/background pair and a deliberately reversed order; geometry and physics passing do not establish that gameplay objects remain visible.

<a id="physics-backend-semantics"></a>

## Physics backend semantics

`PHYSICS-SHAPE-FRAME` — basis: [Unity 2021.3 Collider2D.GetShapes](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Collider2D.GetShapes.html) and [GetShapeVertices](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/PhysicsShapeGroup2D.GetShapeVertices.html); mapping: proposed, runtime-unverified as a general converter. Export the physics shape's vertices, type/radius, attached-body identity and `PhysicsShapeGroup2D.localToWorldMatrix` together. Vertices belong to the attached Rigidbody2D's local frame; colliders without an attached body use world coordinates and an identity matrix. Do not apply the GameObject transform a second time to these static vertices. Iterate all returned shapes rather than assuming one shape per collider. Reconstructing from a world AABB or from size alone can discard the shape frame, offset and decomposition. Target primitives, polygons and collision margins still need independent contact checks; an exported radius is not proof that backend skin/slop settings match.

`PHYSICS-BOUNDS-FLOAT32` — basis: [Unity 2021.3 Collider2D.bounds](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Collider2D-bounds.html) defines world bounds; [Bounds.size](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Bounds-size.html) defines full dimensions. The explicit arithmetic mapping is runtime-observed, `verified-in-scope` for the twelve axis-aligned rectangle cases in [spec 0034](../../specs/0034-float32-bounds.md). World-space float32 corner subtraction can produce dimensions differing from the geometric size by one representable step. Preserve that arithmetic when bounds feed gameplay calculations; mathematically equivalent rectangle transformations need not round identically. The packaged `Float32Geometry.axis_aligned_bounds_size` helper rounds each source-space stage explicitly and returns nonfinite output for unsupported numeric input. It is opt-in: active unrotated rectangles, baked dimensions and consistent units. Disabled/inactive colliders, rotation, shear and collision margins require separate mappings. The native fixture and a geometry-size substitution negative passed on Unity 2021.3.45f2 / Godot 4.6.3; they do not validate an entire physics backend.

`PHYSICS-DAMPING-INITIALIZATION` — basis: [Unity 2021.3 angularDrag](https://docs.unity3d.com/2021.3/Documentation/ScriptReference/Rigidbody2D-angularDrag.html), [Godot 4.6 damping modes](https://docs.godotengine.org/en/4.6/classes/class_rigidbody2d.html#enum-rigidbody2d-dampmode) and the [pinned backend implementation](https://github.com/appsinacup/godot-box2d/blob/f717f7534da19fa2618b82fbcdafc040093aaafe/src/bodies/box2d_body_2d.cpp); verification: `verified-in-scope` for initialization, not a general drag-coefficient conversion. Compare effective linear and angular decay, including small collision-generated spin. Matching property getters do not prove that a backend applied the values. In this backend, space attachment applies cached damping only in COMBINE mode; configuring REPLACE before attachment can leave solver damping at zero. Its direct damping setters can also include space defaults. For a world that intentionally has no ambient damping, set both project defaults to zero and configure the body's REPLACE modes and coefficients after attachment. For a previously configured body, transition through COMBINE and back to REPLACE after attachment. Other worlds, areas, backends and space recreation require separate checks. Do not remove intentional ambient damping globally to fix one body.

The maintained four-trace check compares early configuration, late configuration, explicit reapplication and an undamped negative control. With Godot 4.6.3 and godot-box2d f717f753, early configuration misses decay; late configuration and reapplication agree. The check uses an externally supplied stock addon, records hashes and removes its temporary project:

```sh
python tests/check_damping_initialization.py --godot /path/to/godot-editor --box2d-addon /work/addons/godot-box2d --workspace /work/damping-initialization
```

`PHYSICS-STATIC-ISOLATION` — basis: pinned backend implementation and a synthetic runtime regression; verification: `verified-in-scope` for shared-wall isolation, not complete gameplay equivalence. Check the backend's actual body type as well as its exposed Godot mode. Box2D does not propagate solver islands across static bodies; kinematic bodies can connect them. Two dynamic bodies touching the same immovable-looking wall can therefore share position-convergence decisions when that wall is kinematic. See [Box2D island construction](https://github.com/erincatto/box2d/blob/v2.4.1/src/dynamics/b2_world.cpp).

In [godot-box2d commit f717f753](https://github.com/appsinacup/godot-box2d/blob/f717f7534da19fa2618b82fbcdafc040093aaafe/src/bodies/box2d_collision_object_2d.cpp), initial static-mode creation uses a kinematic body. For a genuinely stationary wall with no constant velocity, setting its PhysicsServer2D mode to KINEMATIC and then STATIC after entering the physics space selects the backend's static transition. The six-case shared-wall check detects the default coupling and verifies isolation after that transition; an explicit kinematic negative control must still differ. Revalidate after backend updates or body/space recreation. This is a version-scoped workaround, not a blanket change to all StaticBody2D nodes; moving surfaces and other backends need separate checks.

Run the maintained synthetic check with a trusted, externally installed addon. It records engine details, addon/check hashes and all six traces, and cleans its temporary project:

```sh
python tests/check_static_body_isolation.py --godot /path/to/godot-editor --box2d-addon /work/addons/godot-box2d --workspace /work/static-isolation
```

## Missing coverage and contributions

Also review [cross-cutting checks](cross-cutting.md) for audio, application/device lifecycle, asynchronous events, data/reference semantics, reproducible validation, import/export and external services. These extend the review scope without claiming source-specific mappings are already implemented or verified.

If a project uses an uncovered member or module combination, create a scoped entry or narrow an existing one. Start from official references, then derive and minimally test the change. Do not silently extend a sample-specific rule to the engine.

Use [migration issue reports](../../.github/ISSUE_TEMPLATE/migration_problem.md) for reproducible gaps and [rule contributions](../../.github/ISSUE_TEMPLATE/migration_rule.md) for reusable findings. The [contribution guide](../migration-contributions.md) describes the agent summary and maintainer checks. Documentation-only contributions are valid and must retain `unverified` runtime status.
