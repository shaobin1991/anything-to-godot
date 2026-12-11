# Creator native particle adapter

English | [简体中文](0010-creator-native-particles.zh-CN.md)

Status: implemented bounded adapter for Creator 3.3.2 and Godot 4.6.3 Compatibility. Complete effect fidelity requires source/target comparison.

The runtime also has a scoped Creator 3.4.2 CPU birth adaptation for cone-base/sphere-volume configurations, including local shape rotation and translation. Separate fixtures check combined local gravity/velocity motion and isolated material RGB composition. This does not extend the 3.3 scene-preparation command's version gate. See [3.4 adaptation boundaries](../docs/migration/cocos-creator-34.md); birth, controlled motion and material checks each retain their own scope.

## Inputs and output

The Creator 3.3 scene preparer installs the runtime/shader, source configuration and particle material/texture dependencies beneath each source emitter. Source input is read-only; target output must be new.

Read and hash project physics gravity separately from particle acceleration. The pinned source defaults are `(0,-10,0)` and `(0,-9.8,0)` respectively; they are different contracts.

## Supported runtime behavior

Optional emitter-level batch-pivot sorting and explicit render-priority overrides are defined in [spec 0023](0023-creator-particle-sorting.md#explicit-batch-pivot-and-priority). They require a verified source ordering policy; the adapter does not infer it from scene sibling order.

The adapter schedules constant-rate emission, repeated bursts, capacity, non-looping duration, visibility restart and loop prewarm. Each birth creates a one-shot native CPUParticles3D node.

Godot handles ordinary particle motion and rendering. With the velocity module enabled, nonzero gravity or time-varying velocity-axis curves use a bounded position adapter that accumulates base velocity, adds module velocity and applies the speed modifier. Evaluate these axis curves every update even with zero gravity. Constant axes with zero gravity retain native motion and its speed curve. Disable native velocity/gravity in the position-adapter path to prevent double integration.

The supported configuration includes constant/min-max/unweighted scalar curves, constant/min-max start colors, linear lifetime gradients, local simulation/scale, box-volume/circle/cone-base/hemisphere-volume shapes and the profile's material techniques. Curves delegated to native size/speed parameters use 129 samples and baking at resolution 1000; the position adapter evaluates scalar curves directly. Image verification must account for native curve approximation.

Enabled force, velocity limiting, trails, separate lifetime size/rotation axes, nonzero emission delay/distance and unsupported materials/interpolation produce explicit failures.

Sphere volume follows the pinned source's signed full-sphere direction and linear radius-thickness sampling, with separate random draws for direction, radius and seed. Hemisphere sampling remains distinct. Apply shape-local rotation using a YZX basis in degrees, then local translation, to positions; rotate directions without translating them. Keep this transform separate from the emitter's inherited transform and rendering scale.

Builtin particle technique 4 has an implemented premultiplied-color branch using alpha blending. Multiply the sampled particle/texture color by the particle alpha before the existing color-output conversion; this technique ignores tint properties. Techniques 0 and 1 retain their existing paths. Technique 4 has scoped RGB-composition checks under the controlled material fixture below; complete effect rendering remains unverified.

Related contracts:

- [Birth sampling](0017-creator-particle-births.md) and [lifetime selectors](0018-creator-particle-lifetime-selectors.md)
- [Burst boundaries](0022-creator-particle-bursts.md)
- [Sorting](0023-creator-particle-sorting.md) and [stretched geometry](0024-creator-stretched-particles.md)

## Rendering and birth age

Drawing scale uses the emitter's own scale separately from inherited position transforms. Camera-facing billboards use a per-birth YZX basis in camera space, followed by native Z-angle changes. Horizontal billboards retain only Z.

The source advances particles during the birth tick. Offset native curves, gradients, angle and texture frame by birth age, and subtract that offset when replaying an observed age through native preprocessing. Set preprocessing before restart.

Native `anim_speed` is cycles per particle lifetime; map the supported source cycle count directly. The linear 0-to-1 animated frame path is supported; nonlinear frame-over-time curves require separate adaptation.

## Color and texture

Preserve source byte-channel lifetime interpolation and instance-color multiplication separately. Source instance operations include `255*255 -> 254`, `1*255 -> 0` and `60*120 -> 28`; static Color.multiply is a different operation.

Use a 4096-sample HDR GradientTexture1D for the lifetime gradient, then apply the byte operations. Sampling and renderer quantization still require image checks.

The Godot 4.6.3 Compatibility color correction is version/renderer-gated and retains [Godot's MIT notice](../src/anything_to_godot/runtime/GODOT_LICENSE.txt). Other renderers, exposure settings and HDR colors need their own validation.

## Prewarm and activation

For the pinned source, loop prewarm uses `ceil(duration)` one-second updates independently of simulationSpeed. Birth lifetime includes the update delta; age already includes that update. Retain an emission remainder exactly equal to one until a later update exceeds it. Expire a particle only when remaining lifetime is negative.

For ordinary constant-gravity motion, compensate the source/native replay-step difference once with `gravity * replay_age * (birth_delta - 1/60) / 2` before native replay. The combined-motion path already advances at source steps and must not receive this correction.

During prewarm restart, freeze native playback to avoid an extra automatic angular update, then restore configured speed. Account for native startup motion when replaying birth displacement. Preserve bounded live-cohort ordering for overlapping alpha particles.

## Verification contract

`scripts/compare_creator_particle_render.py` requires original Web/source paths, a supplied browser, target/Godot paths and a fresh output. It checks source identity and retains state, images, hashes and metrics. Playwright and Pillow are optional verification dependencies.

| Suite | Checks |
|---|---|
| `rotations` | Camera-facing/horizontal initial poses with lifecycle modules disabled |
| `birth`, `clock` | Actual birth and automatic fixed-step curve/texture progression |
| `lifetime` | Requested-age snapshots through native preprocessing |
| `prewarm`, `prewarm-clock` | Initial and resumed stationary cohorts |
| `prewarm-motion`, `prewarm-gravity` | Constant-speed and gravity replay |

Require foreground IoU >=0.97 and union-foreground RGB MAE <=2/255. Foreground is any RGB channel above 8. Reject empty captures, resolution mismatches, wrong rotation and wrong color. Rendering uses a 720x1280 viewport independently of the small unfocusable test window.

Run scheduler/cohort checks separately from image tests. Compare conditioned motion only against the same observed initial state; uncontrolled random trajectories cannot establish matched birth generation. Verify activation, capacity, reuse and expiry.

Variable frame rates, wider module combinations, death-reordered cohorts, alternate textures/materials and complete-game images require separate acceptance. Preserve failed checks in the migration report.

### Creator 3.4.2 technique-4 material fixture

[Source probe](../tests/engine/creator_particle_blend_probe.js), [target fixture](../tests/engine/creator_particle_blend_fixture.gd) and [cases](../tests/fixtures/creator-particle-blend/cases.json) isolate one camera-facing particle on opaque black at 400 × 400. The source caller supplies initialized `window.portCC` and `window.portBlendSystem`; the probe installs async `portParticleBlendCase(test)`. For generated textures, pass a data URL in `test.url`. The target root supplies metadata `particle_scene` and `emitter_path` for a separately provided converted preset; set its `case_json` property and verify `case_state` reports one particle and technique 4. Advance two frames before capturing. Either an Agent session or a standard exported fixture can drive these properties; the fixture has no Agent dependency.

Compare the central `(140,140)–(260,260)` RGB region at an unchanged MAE limit of 2/255. Require a nonblank opaque positive control. Six cases vary synthetic texture/particle RGBA; two retain the actual preset texture. The target-only `negative_skip_premultiply` mutation must exceed the same limit for half particle alpha. Keep source/target images, texture/settings identity, runtime versions, errors and the mutation result with the external harness. A successful script exit alone is insufficient.

This checks sampled RGB composition, including the particle-alpha factor in both shader RGB and alpha before blending. It does not validate framebuffer alpha, nonblack backgrounds, HDR, other techniques, draw ordering, emission timing, lifetime motion, edge coverage or whole-effect/game fidelity. The source game, prepared target, browser harness and captures remain external.

### Controlled motion and scalar curves

For a source-game-free motion regression, use the [synthetic reference](../tests/fixtures/creator-particle-motion/reference.json): three zero-gravity axis-curve configurations and 136 birth-to-expiry observations. Copy the emission fixture's `preset.tscn` and `white.svg`, plus the current runtime/shader and notice, into an external Compatibility project and import it. Run the motion checker with `--particle-scene res://preset.tscn --emitter-path Particles`, this reference and a new output. Freezing zero-gravity axis evaluation at phase zero must fail. Empty case arrays are invalid.

The [motion source probe](../tests/engine/creator_particle_motion_probe.js) requires initialized Creator 3.4.2 as `window.portCC`, an emitter as `window.portMotionSystem` and the existing birth-random wrapper. It records actual original updates from controlled birth through expiry, including random consumption and explicit delta sequences. The [native checker](../tests/engine/compare_creator_particle_motion.gd) takes `--reference`, a new `--output`, `--particle-scene` and `--emitter-path`. It instantiates that emitter in an isolated holder, configures declared controls and compares counts exactly and state components at `2e-5`. No source position/velocity snapshots are assigned into the target. Keep native gravity/speed disabled in the combined-motion branch. Mutating modifier order or removing at zero remaining lifetime must fail.

The [scalar source probe](../tests/engine/creator_particle_curve_probe.js) accepts Creator 3.3.2/3.4.2 and a supplied `window.portCurveRange`. The [scalar checker](../tests/engine/compare_creator_particle_curves.gd) takes `--reference` and a new `--output`, and loads the runtime from `res://creator_particles.gd`. The maintained [synthetic reference](../tests/fixtures/creator-particle-curves/reference.json) contains no game assets and has matching observations from both source versions. It permits a target regression without a source game; use the source probe again when revising the rule. Clamped scalar key lookup preserves the original binary-search matching band before interval interpolation, including constant-segment transitions and tightly spaced keys. This is not native baked-curve or rendered-animation acceptance.

Both checkers run with ordinary Godot `--headless` in a disposable project; Agent Engine is optional. Keep prepared emitters, original builds, reference traces, negative variants and browser harnesses external. These checks do not certify automatic emission, prewarm, pooling, arbitrary ancestors, other lifetime modules or complete effect images.

### Emission and frame fixtures

[Source probe](../tests/engine/creator_particle_emission_probe.js) takes initialized Creator 3.4.2 in `window.portCC`, an emitter in `window.portEmissionSystem`, the birth-random wrapper and the [cases](../tests/fixtures/creator-particle-emission/cases.json) array in `window.portEmissionCases`. It records actual accepted births and cohort parameters. Cases marked `drive=director` use real Director ticks; other cases call the original component update. Fixed uniforms, explicit play and disabled prewarm are declared controls. The reference preserves each delta as little-endian float64 bytes; the native checker decodes those bytes instead of re-parsing decimal time.

The [direct checker](../tests/engine/compare_creator_particle_emission.gd) accepts `--reference`, new `--output`, `--particle-scene` and `--emitter-path`. It compares counts/accepted births exactly and cohort multisets at `1e-6`. [Frame fixture](../tests/engine/creator_particle_emission_fixture.gd) uses root metadata `particle_scene` and `emitter_path`; set `case_json` to explicitly play the configured emitter and read `case_state`. The [frame checker](../tests/engine/compare_creator_particle_emission_frames.gd) loads it as `res://emission-fixture.tscn` under ordinary Godot `--headless --fixed-fps 60`. It compares the Director cases through actual `_process` callbacks and rejects references containing no frame cases. A wrong frame rate must fail. Neither checker certifies pixel output or automatic activation/pause/stop flags.

For a regression without a source game, copy the maintained [preset](../tests/fixtures/creator-particle-emission/preset.tscn) and [white texture](../tests/fixtures/creator-particle-emission/white.svg), plus the current runtime/shader and its notice, into an external Compatibility project. The preset is a synthetic single emitter, not a converted game. Import its assets, then run the direct checker against [the numeric reference](../tests/fixtures/creator-particle-emission/reference.json) using `--particle-scene res://preset.tscn --emitter-path Particles`. The reference contains fourteen synthetic conditions and 168 observations; it includes three short Director cases for frame checks. Full original builds and the 42-condition capture remain external. Regenerate independent original observations when revising a rule rather than editing expected values to accept a target change.
