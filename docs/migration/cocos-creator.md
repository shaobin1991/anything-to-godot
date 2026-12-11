# Cocos Creator to Godot API and data mappings

English | [简体中文](cocos-creator.zh-CN.md)

Scope: Creator 3.3.2 serialized data and Godot 4.6.3. These are bounded recipes with separate verification states, not engine-wide conversion support. Source input includes imported metadata; it is not a built-game extraction workflow.

See [Creator foundations](cocos-creator-foundations.md) for subsystem-level document-derived recipes. Those runtime-unverified proposals do not upgrade the bounded implementation evidence below.

## Scene graph — Node and Prefab

### Local transforms and instantiated property overrides

ID: `cocos-creator.v3.node.prefab`. Implementation: [prefab expansion](../../src/anything_to_godot/creator_prefabs.py). Verification: `partial`.

Use source local position, quaternion and scale for Node3D hierarchy. Resolve PrefabInfo/PrefabInstance inheritance before reading authored component values. Distinguish scalar property overrides from node/component target overrides. Missing or ambiguous targets must fail rather than retaining a default. The tested subset excludes mounted and removed members. See the [Creator 3.3 prefab guide](https://docs.cocos.com/creator/3.3/manual/en/asset/prefab.html) and [Godot PackedScene](https://docs.godotengine.org/en/4.6/classes/class_packedscene.html).

### Node.position — repeated numeric accumulation

ID: `cocos-creator.v3.node.position-accumulation`. Verification: `verified-in-scope` for the opening, 480-frame combat and 1500-frame progression actor/background traces, including background wrapping; arbitrary transforms and longer sessions remain unchecked.

Creator's observed JavaScript background coordinates accumulate in double precision. Godot's default [Vector3](https://docs.godotengine.org/en/4.6/classes/class_vector3.html) components use 32-bit values, while scalar GDScript floats are 64-bit. Repeatedly updating `position.z` rounds every step. Where source behavior depends on repeated accumulation, keep the authoritative scalar in a float and write the resulting vector once per frame; retain source wrap conditions and order. Double-precision Godot builds need their own check. In the bounded trace this reduces maximum background error from about 0.00012207 to 0.00000254 world units without increasing tolerance.

## Rendering — Mesh and material


### Vertex bundles and triangle primitives

ID: `cocos-creator.v3.mesh.arrays`. Implementation: [mesh decoder](../../src/anything_to_godot/creator_mesh.py), [scene builder](../../scripts/build_creator_scene.gd). Verification: `partial`.

Imported Creator mesh metadata describes interleaved vertex views, formats and index views. Decode explicit stride/offset/count and validate each index. Preserve imported coordinates and node scale instead of guessing FBX units. Reverse triangle winding for [Godot ArrayMesh](https://docs.godotengine.org/en/4.6/classes/class_arraymesh.html), whose front faces use clockwise winding. The current decoder supports uncompressed float static geometry only; skinning, morphs, compressed/normalized and multiple-stream layouts need separate rules. Official-source reference: [Creator 3.3.2 GFX definitions](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/gfx/base/define.ts).

### builtin-unlit

ID: `cocos-creator.v3.material.unlit`. Verification: `partial`.

Use unshaded StandardMaterial3D with the source texture as the default; alpha-blend disables culling as in the source technique. The tested Godot 4.6.3 Compatibility white/opaque textures use the scoped color adapter below. Native transparency, depth, color space and blend rules still need comparison for each technique; material names do not prove equivalence. Other effects and custom source shader code remain unresolved. References: [Creator 3.3.2 unlit effect source](https://github.com/cocos/cocos-engine/blob/v3.3.2/editor/assets/effects/builtin-unlit.effect) (official-source fallback; the manual effect page could not be fetched), [Godot BaseMaterial3D](https://docs.godotengine.org/en/4.6/classes/class_basematerial3d.html).

### Opaque unlit color — Compatibility round trip

ID: `cocos-creator.v3.material.opaque-compat-color`. Verification: `verified-in-scope` for eight white-tinted opaque materials in the pinned tutorial and four controlled images; other techniques/pipelines remain partial.

The default material path had systematic red-channel errors of roughly 2–7/255 over sampled background pixels. On Godot 4.6.3 Compatibility only, retain the original texture/UVs and use [a small native unshaded spatial shader](../../src/anything_to_godot/runtime/creator_unlit.gdshader) with the existing particle color-roundtrip LUT. Native geometry, culling and opaque depth behavior remain in use. Eight alpha materials retain StandardMaterial3D; non-white tint, other engine versions and rendering methods retain the default path. Original material UUID metadata remains attached to both paths for inspection. The reused native coefficients keep [their Godot MIT notice](../../src/anything_to_godot/runtime/GODOT_LICENSE.txt). Default exposure/tonemapping is assumed; this is not an arbitrary HDR or color-management adapter. Shader behavior reference: [Godot spatial shaders](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html).

### Antialiasing — align source samples before diagnosing edge geometry

ID: `cocos-creator.v3.render.msaa`. Verification: `verified-in-scope` for the pinned WebGL baseline and configured native 4x 3D MSAA.

Read the source context's attributes and sample count. This original Web build reports antialias=true and four samples; the playable profile persists Viewport.MSAA_4X. Its enum index is 2, which is not a sample count. Record the native configured count separately from an actual source GPU query. [Godot MSAA](https://docs.godotengine.org/en/4.6/tutorials/3d/3d_antialiasing.html) addresses geometry edges; 3D and 2D settings are separate. Do not offset UI or alter collider/model geometry merely because source and target edge pixels differ. Native 4x MSAA alone resolves the prior settlement edge gate; the separate opaque color adapter resolves the digit region's background-dominated color error. All sixteen regional checks across menu/opening/digit-fixture/settlement pass with unchanged thresholds. This is not proof of natural particle/animation clocks, arbitrary devices or full-game equivalence; see [spec 0014](../../specs/0014-creator-render-baseline.md).

## Camera — orthographic projection

### orthoHeight

ID: `cocos-creator.v3.camera.ortho`. Verification: `partial`.

Creator 3.3's orthographic half-height maps to twice that value for the full vertical size of [Godot Camera3D](https://docs.godotengine.org/en/4.6/classes/class_camera3d.html), preserving the aspect convention. Preserve camera rotation and clipping distances. A 45 source half-height is 90 target units; at 720×1280 the tested player's `(0,0,15)` projects to `(360,853.3333)`. Other aspect policies and perspective cameras remain unchecked. Source reference: [Creator 3.3.2 camera component](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/components/camera-component.ts) (official-source fallback; the versioned API page could not be fetched).

## Animation — scalar curve channels

### VectorTrack / ColorTrack

ID: `cocos-creator.v3.animation.curve`. Implementation: [curve preparation](../../src/anything_to_godot/creator_animation.py), [native track construction](../../scripts/build_creator_scene.gd). Verification: `verified-in-scope` for explicit clip-time samples; full playback remains `partial`.

Convert linear and unweighted cubic Hermite scalar channels to native [Godot Animation Bezier tracks](https://docs.godotengine.org/en/4.6/classes/class_animation.html#class-animation-method-bezier-track-insert-key). For a segment of duration `dt`, use handle X offsets `±dt/3`; handle Y offsets are the source derivatives times those X offsets. Linear segments use their secant slope. Apply unit, UI-axis and color normalization factors to both values and derivatives. Preserve clip speed and looping independently of key times. Channels containing constant segments still use a 60 Hz value-track fallback, which approximates discontinuities. Weighted tangents, easing, unsupported bindings and clip modes fail. Source references: [Creator 3.3.2 curve parameters](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/curves/real-curve-param.ts), [animation guide](https://docs.cocos.com/creator/3.3/manual/en/animation/).

For Euler-animated Node3D nodes, set `rotation_order = EULER_ORDER_YZX` before assigning the source quaternion. Static quaternion transforms do not depend on Euler order, but subsequent writes to `rotation_degrees` do. The source runtime's public `Quat.fromEuler(20,30,40)` probe and sampled animated quaternions agree with YZX; Godot's default YXZ produces different rotations. Target reference: [Node3D.rotation_order](https://docs.godotengine.org/en/4.6/classes/class_node3d.html#class-node3d-property-rotation-order). Recheck other source versions.

The [animation comparator](../../tests/engine/compare_creator_animation.gd) matches 20 explicit clip-time samples / 200 local node poses against the pinned original runtime. Maximum errors: position `7.463e-5`, scale `2.065e-7`, sign-invariant quaternion component distance `2.594e-7`, color approximately one 8-bit step. Tolerances are `2e-4`, `2e-4`, `1e-5` and `1/255 + 1e-6`, respectively. The tutorial uses 162 native Bezier channels across the scene and prefabs, with no sampled fallback channels. This does not establish equivalence at every time, full world transforms, automatic frame ordering, screenshots or particles.

### Animation.play — first update and initial pose

ID: `cocos-creator.v3.animation.start-clock`. Implementation: [native player adapter](../../src/anything_to_godot/runtime/creator_animation_player.gd). Verification: `verified-in-scope` for three pinned clips, 13 active playback-clock checks and five automatic-animation images/20 regions; arbitrary animation APIs and complete game playback remain `partial`.

The observed Creator 3.3.2 first update samples time zero before accumulating delta. Only that exact source version, read from hashed `package.json`, enables this policy; missing/other versions retain the default native clock pending comparison. Attach a small script to native AnimationPlayer, use manual callback mode, apply `advance(0)` on animation start, hold the first process update and then advance native playback with delta. This preserves native tracks/interpolation and avoids the first-frame settlement banner/mask mismatch. [Godot play()](https://docs.godotengine.org/en/4.6/classes/class_animationplayer.html#class-animationplayer-method-play) normally applies changes on processing; [manual callback mode](https://docs.godotengine.org/en/4.6/classes/class_animationmixer.html#enum-animationmixer-animationcallbackmodeprocess) allows explicit advancement. Other source versions, blends/queues, reverse playback, pause/resume and variable-rate behavior need separate verification.

Use the scene comparator's `--mode animation` to check ordinary clip advancement after visual restart, with particles disabled, or `--mode live` for full particle diagnostics. Compare looping source time modulo duration. The existing default `controlled` mode seeks prescribed poses and cannot prove this timing behavior. Keep uncontrolled particle-image failures separate from passing animation-only checks; see [spec 0016](../../specs/0016-creator-animation-clock.md).

## Effects — ParticleSystem

### Material and texture dependencies

ID: `cocos-creator.v3.particle.dependencies`. Verification: `verified-in-scope` for the dependency collection fixture and pinned tutorial; target effect fidelity is `partial`.

Collect each ParticleSystem's `_materials` and `renderer._mainTexture` references, including textures referenced by material properties. Keep particle material configuration separate from the mesh unlit-material collection: shared texture identity does not imply shared shader behavior. The expanded component already preserves emitter/module settings. The current preparation helper copies these dependencies and hashes serialized materials; it does not translate particle shaders or create target emitters. The tutorial dependency check finds 11 particle materials and increases the shared texture collection from 22 to 33, with no missing references in this scope.

### Texture import — PNG pixels

ID: `cocos-creator.v3.particle.texture-import`. Implementation: [scene preparation](../../src/anything_to_godot/creator_scene.py). Verification: `verified-in-scope` for decoded RGBA8 equality of the pinned tutorial's 11 particle PNGs; complete rendering remains `partial`.

For PNGs referenced by particle materials or `renderer._mainTexture`, declare lossless import, disable automatic 3D compression, `process/fix_alpha_border` and `process/premult_alpha`. Godot's default alpha-border repair changes RGB near transparent edges, including some nonzero-alpha pixels. An identical copied file can therefore yield different runtime texture pixels. Keep the source resource shared if other materials reference it; do not duplicate or repaint the texture to hide a rendering mismatch. See [Godot 4.6 texture import parameters](https://docs.godotengine.org/en/4.6/classes/class_resourceimportertexture.html#class-resourceimportertexture-property-process-fix-alpha-border) and [spec 0015](../../specs/0015-creator-texture-pixels.md).

Validate both declared settings and the imported texture's RGBA8 readback against source pixels. The image comparator checks hashes from actual emitter textures as well as its image thresholds. These settings preserve PNG pixels, not arbitrary source preprocessing, compression, mipmaps or sampler behavior. Use ordinary imported textures at runtime so export does not depend on raw image files.

### MainModule / ShapeModule — birth random parameters

ID: `cocos-creator.v3.particle.birth-parameters`. Implementation: [native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd). Verification: `verified-in-scope` for 82 immediate birth cases / 1,584 checks across 12 pinned emitters; lifetime-module randomness and full effects remain `partial`.

For Creator 3.3.2 only, sample initial parameters with the observed integer-seed selector: `floor(U*2147483647)`, followed by `(seed*9301+49297)%233280 / 233280`. Preserve min/max start-color interpolation in byte units with truncation. Keep the later particle seed separate from the birth selector. A shared seed value or a correctly evaluated scalar curve does not prove correct per-module random binding. Uncalibrated or missing source-version metadata uses native sampling without a source-equivalence claim.

Circle/cone-base and hemisphere radii use linear interpolation of radius bounds in this source version. Replacing it with square/cube roots changes the observed spatial distribution. Preserve box axis-draw order without an extra angle draw; hemisphere Z precedes azimuth and radius. Radius thickness 0, 0.35 and 1 is covered for the applicable pinned shapes. Other shape transforms, align/random-direction options and arc modes need separate evidence. Source context: [Creator 3.3 ShapeModule](https://docs.cocos.com/creator/3.3/manual/en/particle-system/emitter.html). The exact numerical rules are checked against the pinned original runtime, not inferred from another engine version.

Use `compare_creator_particle_births.py` for headless parameter/draw-order checks, then `compare_creator_scene_render.py --mode live --particle-random 0.5` for repeatable full-scene diagnosis. Fixed uniforms are diagnostic inputs, not portable RNG seeds. Two source runs are pixel-identical at this setting, but cross-engine full images still fail. Do not promote birth-parameter evidence to lifetime, motion or image equivalence; see [spec 0017](../../specs/0017-creator-particle-births.md).

### RealCurve — key lookup and step boundaries

ID: `cocos-creator.v3.particle.curve-keys`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for the shared particle sampler against Creator 3.3.2 and 3.4.2, with clamped extrapolation and unweighted linear, constant and cubic scalar curves.

[RealCurve.evaluate](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/curves/curve.ts) resolves a key before interval interpolation. Its [versioned search](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/algorithm/binary-search.ts) uses a `1e-6` time band. With closely spaced keys, preserve the key selected by binary search; it need not be the nearest key. Outside the curve range, extrapolation precedes key lookup; the checked adapter scope is clamping. The source lookup band and trace-comparison tolerances are separate constraints.

A step curve uses the matched key's value at a transition. Using the previous segment changes velocity and subsequent positions. The [source probe](../../tests/engine/creator_particle_curve_probe.js) and [native checker](../../tests/engine/compare_creator_particle_curves.gd) cover nine configurations and 108 times per version, including exact, nearby and tightly spaced keys; maximum scalar error is below `3e-16`. Baked native curves, weighted/eased interpolation and other extrapolation modes need separate acceptance.

### Emission, simulation and drawing scale

ID: `cocos-creator.v3.particle.native-cpu`. Implementation: [runtime adapter](../../src/anything_to_godot/runtime/creator_particles.gd), [independent billboard shader](../../src/anything_to_godot/runtime/creator_particle.gdshader). Verification: `partial`; see [spec 0010](../../specs/0010-creator-native-particles.md).

The scene builder installs a source emission scheduler with one native CPUParticles3D per birth. This preserves rate independently of randomized lifetime rather than rounding the native `amount/lifetime` relationship to a different rate. Godot handles ordinary particle simulation and lifetime resources; shader code maps billboards and sheet UVs. Loop prewarm, repeated bursts, capacity, visibility restart and pool detachment are included in the scoped adapter. Physics world gravity is recorded separately from particle acceleration: the original world reports `(0,-10,0)`, but successive particle velocities show `(0,-9.8,0)` after transforming from local space. Read physics settings are hashed, but do not override the pinned particle acceleration. Recheck this distinction for other source versions.

Native absolute-speed curves do not directly represent a source modifier applied after accumulating gravity. For this combination only, keep base velocity in a small position adapter: add gravity each tick, add lifetime module velocity, multiply by the lifetime speed modifier, then advance position. The native node has zero gravity and speed so it does not integrate twice. Other particles retain native motion. Two original traces with different random births each pass 226 assertions, including 59 successive conditioned-motion steps. Maximum position error is below `1e-6` and base-velocity error below `2.9e-6`, within `2e-5` tolerance. The replay starts from the original first observed position, velocity and lifetime; it does not establish identical random generation or arbitrary-frame-rate behavior.

Actual OpenGL captures show flame, portal/background and explosion particles with empty engine stderr. Shape distributions, stretched dimensions, other color/material cases, sheet animation and prewarm/angular phase still require source comparison. Lifetime curves currently use 129 sampled points with native bake resolution 1000. These limits remain in generated migration reports; visible particles are not evidence of image equivalence.

### startRotation3D and renderer mode

ID: `cocos-creator.v3.particle.start-rotation`. Verification: `verified-in-scope` for 16 controlled initial-render cases in modes 0/2; automatic angular phase remains `unverified`.

The pinned runtime applies X/Y/Z initial rotation for camera-facing billboards (mode 0), but ignores X/Y for horizontal billboards (mode 2), even with `startRotation3D` enabled. Preserve that difference. For mode 0, use a per-particle YZX initial rotation basis on the quad in camera space; compose subsequent native Z rotation after that basis. A shared emitter material cannot hold distinct random per-birth rotation bases, so duplicate it only for particles needing those uniforms. Target reference: [Basis.from_euler](https://docs.godotengine.org/en/4.6/classes/class_basis.html#class-basis-method-from-euler).

The [isolated image comparator](../../scripts/compare_creator_particle_render.py) retains the original asymmetric flame texture and compares both modes at zero, single-axis, mixed, negative and greater-than-180-degree angles. All 16 cases pass: minimum foreground IoU approximately `0.9884`, maximum foreground RGB MAE `1.099/255`; thresholds are `0.97` and `2/255`, respectively. The foreground cutoff is any channel above 8. Blank/wrong-resolution captures fail, and negative controls reject wrong rotation, color and missing particles. This does not establish complete particle/game image equivalence. See [spec 0010](../../specs/0010-creator-native-particles.md) for controls and reproduction.

### Particle material depth testing

ID: `cocos-creator.v3.particle.strict-depth`. Verification: `verified-in-scope` for front/equal/behind opaque-quad controls and the pinned tutorial's coplanar portal diagnosis; full images remain `partial`.

The observed source particle pass uses strict `LESS`. Godot 4.6.3 Compatibility accepts equal depth by default; the background and portal can be coplanar. Apply the bounded shader opaque-depth comparison in [spec 0019](../../specs/0019-creator-particle-depth.md), preserving scene coordinates and ordinary native depth testing. The native fixture includes an equal-depth control with the comparison disabled. Other renderers, depth-writing transparency, projections and subpixel precision require separate checks. See [Creator pass parameters](https://docs.cocos.com/creator/3.3/manual/en/material-system/pass-parameter-list.html) and [Godot shader depth modes](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html).

### Shader billboard bounds

ID: `cocos-creator.v3.particle.billboard-bounds`. Implementation: `update_billboard_bounds` in the [particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd). Basis: `official-definition`, `document-derived` conservative radius, `runtime-observed` isolated culling controls. Verification: `partial`; four edge controls and fixed-input menu/opening images pass on Godot 4.6.3 Compatibility. Three settlement snapshots still fail player-region gates; other adapter regressions remain separate.

Shader billboard orientation can extend vertices beyond the native unrotated QuadMesh AABB. For modes 0 and 2, retain native bounds and add a conservative [GeometryInstance3D.extra_cull_margin](https://docs.godotengine.org/en/4.6/classes/class_geometryinstance3d.html#class-geometryinstance3d-property-extra-cull-margin), derived from half the mesh diagonal, the maximum absolute size-curve range and the local drawing/inherited scale compensation. Initialize at birth and refresh with parent scale. Test a particle whose center is outside the camera but whose geometry intersects it, with a zero-margin negative control. Stretched billboards, shear and arbitrary projection/scale combinations require separate bounds validation.

Use the maintained [bounds check](../../tests/engine/validate_creator_particle_bounds.gd) and [spec 0020](../../specs/0020-creator-particle-bounds.md). The isolated horizontal billboard produces visible intersecting/inside cases and empty zero-margin/fully-outside cases; this does not establish full particle fidelity.

### Lifetime module random selectors

See also `cocos-creator.v3.particle.burst-boundaries`, `cocos-creator.v3.particle.activation-phase` and `cocos-creator.v3.particle.batch-sorting` below; matching initial selectors does not validate event timing or transparent ordering.

ID: `cocos-creator.v3.particle.lifetime-selectors`. Implementation: [native particle adapter](../../src/anything_to_godot/runtime/creator_particles.gd). Verification: `verified-in-scope` for all 233280 integer particle seeds in isolated rotation-Z, uniform-size, frame-over-time and velocity XYZ/speed unit ranges, plus 644 native parameter bindings. Full randomized effects remain `partial`.

Use the separate particle seed, not the birth ratio. Modules select different additive or XOR seed mixes before the source pseudo-random function; see the exact table and comparison command in [spec 0018](../../specs/0018-creator-particle-lifetime-selectors.md). Bind the resulting values to native CPU parameters/curves and the existing combined-motion adapter. Preserve original uniform draw order. Matching the selector domain does not verify random start frames, arbitrary module combinations, trajectories or rendered pixels.

### TextureAnimationModule.cycleCount and lifetime curves

ID: `cocos-creator.v3.particle.lifetime-render`. Verification: `verified-in-scope` for 12 requested-age alpha, sheet and size/angular snapshots; automatic clock alignment remains `unverified`.

Map the source cycle count directly to native CPU particle animation speed: it counts cycles over normalized particle lifetime. Do not divide by lifetime as though it were a per-second rate. The current animated path covers the tutorial's linear 0-to-1 frame-over-time curve and random static frame ranges; nonlinear animated frame curves are not implemented. The image helper's `--suite lifetime` advances the original by explicit 60 Hz steps and restarts frozen native particles with preprocessing to the same observed age. Preprocessing must be configured before restart, since assigning it after an emitter has advanced does not seek it.

The controlled flame alpha, lightning sheet and portal size/angular images pass at steps 6/18/39/54: minimum foreground IoU approximately `0.9935`, maximum RGB MAE approximately `0.831/255`. Native unshaded color in Godot 4.6.3 Compatibility uses an approximate sRGB round trip; a renderer/version-gated inverse lookup preserves dark source details under default tonemapping. The [native coefficient reference](https://github.com/godotengine/godot/blob/4.6.3-stable/drivers/gles3/shaders/tonemap_inc.glsl) is MIT-licensed; the [notice](../../src/anything_to_godot/runtime/GODOT_LICENSE.txt) is copied to generated projects. Other pipelines, exposure, HDR and material cases need independent checks. Requested-age agreement does not prove automatic birth/prewarm/runtime phase or complete effect parity.

### ParticleSystem.bursts — event boundary and birth lifetime

ID: `cocos-creator.v3.particle.burst-boundaries`. Basis: official main-module definitions plus `runtime-observed` discrete boundaries. Verification: `verified-in-scope` for seven fresh Creator 3.3.2 single-group cases and 1,698 target checks on Godot 4.6.3 Windows. See [spec 0022](../../specs/0022-creator-particle-bursts.md) for the oracle and exact input transport.

The source event time is tested in `[previous_time,current_time)`. Extend initial lifetime by `event_time-previous_time`, while particle age/motion advances by the full update delta. Do not reuse the full birth delta as lifetime extension, move an end-boundary event into the earlier frame, or catch up a repeat skipped by a large step. Direct emit and continuous-rate behavior retain their separate contracts. Looping bursts remain rejected; other groups, delay, count curves and capacity cases need additional checks.

### ParticleSystem.play — hidden activation phase

ID: `cocos-creator.v3.particle.activation-phase`. Basis: `runtime-observed`. Verification: `partial` for the pinned tutorial combat activation and three settlement snapshots. Playback activation precedes the next particle update in the observed source trace. Initialize automatic playback on newly visible activation, refresh draw settings, and advance from the next process frame. Explicit manual restart/advance remains explicit. All 15 explosion-emitter snapshot groups match count, elapsed, age and lifetime; other startup/activation combinations remain unchecked. See [spec 0022](../../specs/0022-creator-particle-bursts.md#activation-phase).

### ParticleSystemRenderer — transparent batch sorting

ID: `cocos-creator.v3.particle.batch-sorting`. Basis: `official-definition`, document-derived batch mapping and `runtime-observed` controls. Verification: `partial`. For the scoped Creator 3.3.2 alpha technique, disable each native particle node's AABB-center sorting so moving bounds do not defeat cohort offsets. Retain depth testing and geometry. Native red/blue controls distinguish pivot order from bound-center depth order, and the isolated explosion image passes. Arbitrary pivot depths, death-reordered cohorts and cross-batch sorting remain outside this result. See [spec 0023](../../specs/0023-creator-particle-sorting.md) and the [Godot sorting definition](https://docs.godotengine.org/en/4.6/classes/class_visualinstance3d.html).

For Creator 3.4.2, the official-source [culling definition](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/pipeline/scene-culling.ts) uses the model node's pivot for batch depth; the [transparent queue](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/core/pipeline/render-queue.ts) also compares priority and shader identity. Disabling target AABB sorting still leaves each native node's moving pivot. The explicit options in spec 0023 compensate that displacement and permit a separately verified priority policy. Thirty-five native controls cover front/back/oblique cameras, translated origins, same/different batch depths and an incorrect forced-priority control. This verifies the bounded target ordering, not automatic source shader-ID translation, simultaneous views or full particle-image parity.

### ParticleSystemRenderer.StretchedBillboard — geometry and world velocity

ID: `cocos-creator.v3.particle.stretched-geometry`. Basis: official renderer definitions and `runtime-observed` controlled geometry. Verification: `verified-in-scope` for eight static, camera-facing planar white-quad cases on Creator 3.3.2 and Godot 4.6.3 Compatibility; real textured effects remain `partial`.

The [renderer reference](https://docs.cocos.com/creator/3.3/manual/en/particle-system/renderer.html) separates lengthScale and velocityScale. Width uses size X and drawing scale X. Length adds size Y times drawing scale Y times lengthScale to world-speed magnitude times velocityScale. U=1 is the front anchor at particle position; U=0 extends opposite projected world velocity. Rotate local velocity with the emitter basis, including the checked node scale; do not multiply it by the native instance's size curve. Bind velocity per particle after lifetime modifiers, and preserve separate geometry and motion evidence. See [spec 0024](../../specs/0024-creator-stretched-particles.md) and the rendered-source/native comparator. Camera-parallel velocity, shear, negative scales, gravity and broader module combinations require separate checks.

### ParticleSystem.prewarm, duration and simulationSpeed

ID: `cocos-creator.v3.particle.prewarm`. Verification: `verified-in-scope` for stationary constant-rate cohorts and 18 controlled alpha/sheet/size/angular images on Creator 3.3.2 and Godot 4.6.3 Compatibility; moving/random prewarm and resumed playback remain `unverified`.

The [main-module documentation](https://docs.cocos.com/creator/3.3/manual/en/particle-system/main-module.html) describes prewarm as starting after a completed loop and requires looping. Original-runtime observations additionally establish one-second prewarm updates rounded up to duration, independent of playback speed. Preserve that coarse timing rather than substituting 60 Hz. Each birth includes the update delta in its start lifetime and has already advanced by that delta. The source emits the integer part of its accumulated rate only when the remainder is strictly greater than one, and retires particles only below zero remaining lifetime. Short-lived and fractional-rate controls are necessary to detect these boundary differences.

Map visual state using native preprocessing with the existing birth-phase offset removed. The [Godot 4.6.3 native update path](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/3d/cpu_particles_3d.cpp) processes preprocessing independently of playback speed, then performs a normal update; restart can execute this immediately. Freeze speed during the restart and restore it afterward so the prewarm pose does not acquire an extra angular step. Use the image helper's `--suite prewarm` and the cohort validator in [spec 0010](../../specs/0010-creator-native-particles.md). These checks do not validate moving prewarm or full effect parity.

### ParticleSystem.gravityModifier — loop prewarm

ID: `cocos-creator.v3.particle.prewarm-gravity`. Verification: `verified-in-scope` for 36 front-camera constant-gravity/start-speed images, including 0/18 resumed frames at three playback speeds. The pinned source's one-second prewarm and native 60 Hz replay reach the same velocity but different positions. Before ordinary native replay, add `gravity * replay_age * (birth_delta - 1/60) / 2`; the combined gravity/velocity position adapter already uses source steps and must not receive this correction again. Changing the camera makes world-Y acceleration visible without changing gravity or source materials. Arbitrary forces, time-varying gravity, randomized birth and full physics equivalence remain unverified.

### ParticleSystem.play — resumed motion and draw order

The comparator exposes `prewarm-clock` and `prewarm-motion`. In fixed-60-Hz constant-speed controls, ordinary native birth motion accounts for one native step already; add only `birth_velocity * (source_birth_delta - native_step)`, with replay correcting its unit-speed step separately. A direct full source-delta offset moves every particle too far. Preserve reverse cohort order for alpha-blended source particles: independent native nodes otherwise choose a different overlapping draw order even when their ages and silhouettes match. Live-index sorting offsets stay bounded as the emitter runs. These rules do not establish arbitrary force/random-motion or complete scene parity.

ID: `cocos-creator.v3.particle.prewarm-motion`. Verification: `verified-in-scope` for 36 constant-speed images at durations 0.5/2.5, playback speeds 0.5/1/2 and immediate/18-frame captures. The separate stationary resumed-clock matrix is `partial`: with pixel-preserving PNG import, 53/54 images meet the unchanged thresholds; flame at duration 2.5, speed 2 and step 18 has IoU approximately 0.962107 (required 0.97), despite RGB MAE approximately 0.342815/255 (required at most 2/255). Particle count/age/lifetime and imported pixel assertions pass. Keep this known dark-edge failure visible; do not classify the matrix or complete particle migration as verified.

### ColorOvertimeModule.color — byte operations

Observed Creator 3.3.2 instance multiplication uses byte operations (`255*255 -> 254`), which differ from both normalized floating multiplication and the static Color operation. Keep the source gradient in an HDR [GradientTexture1D](https://docs.godotengine.org/en/4.6/classes/class_gradienttexture1d.html#class-gradienttexture1d-property-use-hdr), sampled by native lifetime phase, and quantize/interpolate source channels before multiplying by each birth's start color. Recovering a gradient from the combined native color does not explicitly preserve those separate source operations; output pixels alone do not locate renderer quantization. Sampling at 4096 points is still a checked approximation, not an exact representation of every authored gradient.

### Birth tick and native particle age

ID: `cocos-creator.v3.particle.birth-clock`. Verification: `verified-in-scope` for two immediate-birth images and 12 fixed-60-Hz native-clock images; prewarm and variable-rate clocks remain `unverified`.

The source advances newborn particles during their birth tick; native CPU particle curves initially use age zero. Offset native lifetime curves/gradient, initial angular value and animated frame offset by `birth_delta / lifetime`. Retain the corresponding birth age in scheduler state and expiry. For ordinary motion initialize the birth velocity with that tick's gravity/speed modifier; the combined-motion adapter already integrates its birth tick. Avoid adding native preprocessing after activating the emitter, since activation may immediately advance it.

The image helper's `birth` suite freezes directly after emission; its `clock` suite advances native particles through actual fixed-60-Hz engine frames without a seeking restart. Both suites pass within the existing image thresholds. The `lifetime` suite remains a separate requested-age check and subtracts the birth offset before seeking. This does not validate randomized birth streams, variable frame rates or prewarm.

Use native [CPUParticles3D](https://docs.godotengine.org/en/4.6/classes/class_cpuparticles3d.html) or [GPUParticles3D](https://docs.godotengine.org/en/4.6/classes/class_gpuparticles3d.html) where the selected renderer and behavior fit. Preserve emission rate separately from particle lifetime, burst timing, simulation space and drawing scale. A source local-scale setting must not be replaced with inherited world scale without checking it: a controlled original-runtime probe reports drawing scale `(1,1,1)` for an emitter beneath a scaled parent, while the tail emitter reports its own `(6,6,6)`. These observations are version- and sample-scoped; no target particle parity has been established. The source oracle records explicit stepping with prewarm disabled and uncontrolled random values, so its sampled particle trajectories are diagnostic evidence rather than deterministic cross-engine comparisons.

## Runtime — Director and frame scheduling

### Director.tick and cached game delta

ID: `cocos-creator.v3.director.initial-frames`. Verification: `verified-in-scope` for 48 original director ticks and automatic Godot process frames, before random enemy encounters; later gameplay has separate combat/progression evidence, while device input and image equivalence remain unverified.

Use the [frame-loop comparator](../../scripts/compare_creator_frame_loop.py) and [spec 0011](../../specs/0011-creator-frame-loop.md), separately from individual-method oracles. Repeat the original in fresh browser pages, compare ordered snapshots and verify actual update counts. In the pinned runtime, `director.getDeltaTime()` retains cached game time even when explicit `director.tick(1/60)` advances component timers by 1/60. Retain that diagnostic field, but do not compare it as the manual simulation step or silently replace the actual component trace. The target uses normal automatic `_process`, not direct calls to individual updates. The bounded opening run passes 2,197 field/structure checks including HUD state; deliberately corrupted position, boolean-type and bullet-count references fail.

### GameManager random decisions — controlled verification

ID: `cocos-creator.v3.gameplay.random-replay`. Verification: `verified-in-scope` for the 480-frame center-lane combat and 1500-frame formation/prop scenarios, not arbitrary gameplay seeds.

`--scenario combat` repeats the original trace in fresh pages, then feeds its 14 recorded uniform ratios to the target and requires exact tape consumption. The source math namespace is read-only in this build. A test wrapper installed before engine loading controls only direct randomRangeInt calls inside GameManager.createEnemyPlane; particle and other random calls retain their original behavior. The observed call-stack pattern and exactly two calls per spawn are pinned-build guards, not a general engine API. An unexpected call pattern must fail rather than silently fall back to uncontrolled gameplay. The 480-frame trace covers actual contact-driven score, five hits, settlement, restart, HUD text and blood/explosion state; 25,747 field/structure checks pass at 2e-5 numeric tolerance.

### Component.scheduleOnce — pooled owner lifecycle

ID: `cocos-creator.v3.schedule.pool-delay`. Verification: `verified-in-scope` for the tutorial's one-second explosion cleanup in the controlled combat trace.

A newly scheduled callback initializes on its first scheduler tick, while an incomplete timer is paused when its owner leaves the tree. The source effect schedules the same callback on re-enable; an interrupted pending delay can resume its previous elapsed time. Preserve initialized/pending state separately from elapsed time. Mark a naturally completed one-shot as complete before pooling so its next activation starts fresh. Resetting every reused effect to a new one-second delay or treating the first scheduler tick as elapsed time changes the observed cleanup frame. This is a version/profile-scoped adapter, not a generic scheduler implementation.

### Component.schedule — recurring callback phase

ID: `cocos-creator.v3.schedule.recurring-phase`. Verification: `verified-in-scope` for two ten-second mode callbacks in the 1500-frame fixed-60-Hz progression trace.

The original runtime initializes the scheduled timer on its first tick and invokes mode callbacks after component updates. Keep initialized state separate from elapsed time, subtract the interval on each callback and reset initialization when starting a new round. The tested callbacks occur at zero-based frames 600 and 1200; a prop created there first moves in the following frame. Advancing the timer during its initialization tick changes the enemy mode and consumes the wrong random decision before the expected spawn. The [Creator scheduler guide](https://docs.cocos.com/creator/3.3/manual/en/scripting/scheduler.html) documents scheduling, while these precise phase/boundary rules come from the pinned runtime trace. Arbitrary intervals, time scales and variable-rate scheduling need separate evidence.

## Input — Touch and viewport events


### getDelta / touch start and end

ID: `cocos-creator.v3.input.touch`. Verification: `partial`.

Keep the source authored gain; a gain of `0.01 * 5` maps a 100-unit design-space horizontal delta to 5 world units in the tested viewport. Check source `getDelta` versus `getUIDelta` before applying a design-resolution conversion. For this 3D top-down camera, screen-down movement increases world Z, while source touch Y is up. Keep first-press startup separate from subsequent shooting. When handling both Godot mouse and touch events, exclude [InputEvent.DEVICE_ID_EMULATION](https://docs.godotengine.org/en/4.6/classes/class_inputevent.html#class-inputevent-constant-device-id-emulation) in gameplay handlers to avoid processing the same gesture twice. Native GUI controls still receive their emulated mouse events. Reference: [Creator 3.3.2 Touch source](https://github.com/cocos/cocos-engine/blob/v3.3.2/cocos/core/platform/event-manager/touch.ts) (official-source fallback; event guide could not be fetched). Synthetic viewport inputs and method-level source outputs are checked; other viewport scaling and real-device touch remain unverified.

## Physics — Collider and trigger events

### BoxCollider / onTriggerEnter

ID: `cocos-creator.v3.physics.trigger`. Verification: `partial`.

For source kinematic actors whose gameplay only needs overlap notifications, use native [Godot Area3D](https://docs.godotengine.org/en/4.6/classes/class_area3d.html) and primitive shapes rather than porting PhysX. Preserve dimensions, local offsets, node scale and collision groups/masks. Both engines' 3D world Y is up; the UI conversion is not a reason to invert these body coordinates. Reference: [Creator collider guide](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-collider.html).

Inspect source backend workarounds before copying colliders literally. The tutorial's code comments describe a PhysX duplicate-callback workaround using duplicate trigger/non-trigger colliders and a friction value of 100. The actual verified Web build reports `BuiltInWorld`, so this evidence does not establish PhysX equivalence. See the [Creator 3.3 physics choices](https://docs.cocos.com/creator/3.3/manual/en/physics/physics-item.html). Its target represents the intended logical contact with one Area3D and handles both actors' outcomes once. Do not treat 100 as a meaningful Godot friction mapping or generalize this to arbitrary multi-collider bodies. General rigid-body and fast-moving collision equivalence remain unchecked.

### Trigger phase — native shape queries after movement

ID: `cocos-creator.v3.physics.contact-phase`. Verification: `verified-in-scope` for the 480-frame BuiltInWorld combat trace at fixed 60 Hz.

Deferring Area3D contact handling allowed another actor update before damage/removal, shifting score, death and explosion positions. After movement, force the native area transforms current and call [PhysicsDirectSpaceState3D.intersect_shape](https://docs.godotengine.org/en/4.6/classes/class_physicsdirectspacestate3d.html#class-physicsdirectspacestate3d-method-intersect-shape) using the existing native shapes, global transforms, masks and self exclusions. Retain active/generation guards to reject duplicate/stale notifications. Native physics still performs the overlap tests; do not inject collision outcomes or port a solver for this timing gap. This profile requires main-thread 3D physics and 60 Hz, enforced at startup; [separate-thread physics](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-physics-3d-run-on-separate-thread) restricts direct API access to the physics process. Reports record the source backend and target backend setting; `DEFAULT` is a configured selection, not a resolved solver name.

### BoxCollider — coordinate rounding at a touching boundary

ID: `cocos-creator.v3.physics.box-candidate-precision`. Verification: `verified-in-scope` for identity-basis boxes beneath identity parents in the controlled progression trace, plus eight native boundary checks.

At original prop Z `8.49999999999988`, a player at Z 15 remains separated with half-extents 1.5 and 5. Native [Vector3](https://docs.godotengine.org/en/4.6/classes/class_vector3.html) rounds that position to 8.5, producing a touching candidate one frame early. Keep native collision enumeration and filtering; reject a native candidate only when original scalar coordinates and serialized box center/size still show axis separation. Apply this check to native query/signal candidates, not synthetic callback-only method comparisons. Exact touching and genuine overlap are retained. The adapter declines transformed boxes; native false negatives, rotations/scales, arbitrary input precision and other backends are not established. Do not shrink all shapes, increase trace tolerance or translate a physics solver to hide this precision difference.

The progression scenario compares 1500 original/native frames, both five- and seven-enemy formations, H pickup at frame 796 and M pickup at frame 1396. It retains the source's duplicate-H branch, so this does not claim a randomly dropped S prop. Source input events and all 27 controlled gameplay decisions repeat in fresh browser pages; particle randomness remains uncontrolled. This is bounded gameplay evidence, not full visual or arbitrary-random equivalence.

## UI — Label

### System font, line box and glyph rasterization

ID: `cocos-creator.v3.label.system-linebox`. Verification: `partial`; menu text fails controlled image gates on the tested Windows font environment.

Preserve FontFamily, FontSize, horizontal/vertical alignment, UITransform content size and anchor. A native SystemFont with the same family name does not establish equal layout: browser and native fallback glyph metrics can differ. The tested source `40px Arial` Chinese label uses a 240x50 raster canvas and a 240x50.4 content box, with alphabetic baseline 40. Native Label expands to a minimum line height of 54; its bright glyph bounds appear about three pixels lower. Font rasterization differences remain after a line-box-only experiment. Do not apply an unexplained per-text offset or mark this mapping verified merely because the font family matches.

Start with the original project's licensed font asset when present; otherwise retain explicit system-family selection and verify the actual platform fallback, baseline, line box and wrapping. Native metric/variation changes alone have not resolved this default-path mismatch. The optional captured-glyph/static-raster implementation below has separate bounded evidence. Static text raster assets require their own source/rights and dynamic-text plan. See [Creator Label reference](https://docs.cocos.com/creator/3.3/manual/en/ui-system/components/editor/label.html), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html) and [FontFile metrics](https://docs.godotengine.org/en/4.6/classes/class_fontfile.html). Multiline, overflow, font styles, other platforms and exact glyph pixels remain unchecked.

### Browser host and controlled scene images

ID: `cocos-creator.v3.render.host-baseline`. Verification: `verified-in-scope` for the pinned desktop HTML normalization; scene visual acceptance is `partial`.

Normalize the original host to 720x1280 before engine initialization, preserving input files and recording the served HTML. A post-pause resize left missing or misplaced UI in diagnostic captures. Compare equal state before pixels, disable particles and sample default animations at time zero only as declared scene-isolation controls. In [spec 0012](../../specs/0012-creator-scene-images.md), opening frame 47 passes all four image regions (RGB MAE <=2/255 and <=1% pixels exceeding 16 in any channel), while the default system-font menu text region fails. The captured-label path with the matched MSAA/color baseline passes all four controlled images. Repeated original controlled PNGs are byte-identical across independent browser runs. This does not establish natural particle/animation clocks, later gameplay images or full-game visual equivalence.

### Optional captured glyphs and static label rasters

ID: `cocos-creator.v3.label.captured-glyphs`. Verification: `partial`; all four controlled image gates pass with the optional bundle and matched render baseline; arbitrary typography remains unverified.

The [capture helper](../../scripts/capture_creator_label_fonts.py) records six pinned labels through the original runtime and standard Canvas2D. Pass its hash-checked bundle to `prepare_creator_airplane.py --label-fonts BUNDLE`; omitting it keeps SystemFont. Preserve original characters plus decimal digits, fractional advances, baseline and raster-to-content height scale. Four constant strings use a native TextureRect of their whole-text raster; editing text switches back to native captured glyphs and restoring it restores the raster. This is a scoped source-fidelity option, not a generic engine/migration-mode selector. It copies no font binary or SDK implementation; glyph/font redistribution rights still need review.

Native bitmap rounding needs fixed-point units for the observed fractional advances: store metrics at 1024 units with TextServer fractional fixed-size scaling, retaining texture rectangles before resizing the font cache. Save the normalized [FontFile](https://docs.godotengine.org/en/4.6/classes/class_fontfile.html) as a separate resource so runtime does not reload unnormalized .fnt metrics. Separate source line height from raster canvas height. Disable [control vertex snapping](https://docs.godotengine.org/en/4.6/classes/class_projectsettings.html#class-projectsettings-property-gui-common-snap-controls-to-pixels) for this option. Runtime cache metrics and glyph atlas rectangles are checked; visible white-text ink is also required because correct string/metrics alone can coexist with blank glyphs.

For CLAMP+wrapping, a native child Label centers the complete text block before the parent clips it to source bounds; centering only fully visible lines changes partial-line output. The ten-digit fixture and settlement image pass their regional gates after matching MSAA and opaque color conversion; see spec 0014. See [spec 0013](../../specs/0013-creator-label-fonts.md). Uncaptured characters, general shaping/kerning, styles, arbitrary scales and platforms remain unsupported/unverified; use another font capture or the system-font option rather than claiming equivalent typography.

## Utilities — NodePool

### put / get and lifecycle

ID: `cocos-creator.v3.pool.lifecycle`. Verification: `partial`.

Creator's [pooling guide](https://docs.cocos.com/creator/3.3/manual/en/scripting/pooling.html) describes detached node storage; inspect the actual version and custom pool callbacks before transferring state. Use `remove_child` to leave the scene and keep detached nodes in per-prefab pools, then `add_child` on reuse. Free detached nodes explicitly when their owning scene exits. Godot node names may be changed to ensure sibling uniqueness, so retain source identity separately from runtime names.

Preserve fields that the source does not reset. The tested enemy's firing timer persists across `show`/reuse. Deferred contact handling checks activation generation and active state. In the tested Godot version, toggling monitoring/layers off during detachment produced missing notifications on subsequent reuse; retaining the native area configuration while detaching/reinserting passed repeated-contact checks. This is a scoped lifecycle recipe, not a claim that all monitoring changes are invalid. Keep pending and duplicate events in the regression scope.

## Validation evidence

The [official tutorial record](../validation-inputs.md#creator-airplane) documents the pinned source, commands, native scene/gameplay checks and remaining acceptance work. Scene preparation, generation, rendering and full behavior comparison are separate milestones. See [spec 0008](../../specs/0008-creator-scene-draft.md) for the deterministic subset and [spec 0009](../../specs/0009-creator-tutorial-gameplay.md) for the agent-authored playable profile.
