# Creator fixed-input particle births

English | [简体中文](0017-creator-particle-births.zh-CN.md)

Status: verified for 82 immediate post-emit cases across the pinned tutorial's 12 emitters; full lifetime/random-effect equivalence remains partial.

## Scope and native rules

For Creator 3.3.2, preparation records `source_creator_version` from hashed package metadata and the builder attaches it to particle emitters. The shared runtime also accepts 3.4.2 under the separately scoped [3.4 birth checks](../docs/validation/creator-projectile.md); this does not widen the pinned scene-preparation command. Uncalibrated or missing version metadata uses the fallback sampler and requires separate source comparisons. Ordinary playback uses native randomness; a diagnostic callable may supply uniform values in `[0,1)` to the bounded birth sampler. Equal engine RNG seeds are not assumed to produce equal sequences.

The observed birth selector is obtained by taking `floor(uniform * 2147483647)`, applying `(seed * 9301 + 49297) mod 233280`, and dividing by 233280. Use this ratio for the supported initial lifetime, size, rotation, speed and color parameters. Min/max start colors interpolate byte channels in source units and truncate before constructing a native color. Floating-point Color.lerp alone changes low channels that the source truncates to zero. This integer-seed helper does not claim the entire source math API, negative/fractional seeds or arbitrary RNG compatibility.

Preserve source draw order: initial selector, shape samples, an enabled texture-animation initialization draw, then the separate particle seed in `[0,233280)`. Retain that seed as diagnostic state. Matching it does not prove lifetime modules use the correct per-module selector; those bindings remain separate work.

For the tested local shapes, box points use three axis draws with authored scale and no unused arc draw. Circle/cone-base radii interpolate linearly between `radius*(1-radiusThickness)` and `radius`, rather than using a square root. Hemisphere births draw sphere Z first, azimuth second and radial position third; reflect Z into the negative hemisphere and interpolate radius linearly instead of using a cube root. Preserve the observed distribution, including its spatial bias. Other emitter transforms, align/random-direction options, arc modes, shapes, source versions and module combinations require their own validation. See the [Creator 3.3 ShapeModule reference](https://docs.cocos.com/creator/3.3/manual/en/particle-system/emitter.html).

Native CPUParticles3D still performs ordinary simulation and drawing. Birth diagnostics retain initial local position/velocity/Euler values separately from birth-step motion and preprocessing. They are parameter evidence, not rendered-position evidence.

## Headless comparison

`scripts/compare_creator_particle_births.py` takes `--web`, `--source`, `--browser`, `--target`, `--godot` and a fresh independent `--output`. It checks pinned source/target identity, records browser errors, runs a headless original browser and headless Godot, and retains source/native values, exact draw consumption, logs, script/web/runtime hashes and a comparison report. Playwright is optional verification infrastructure; the core CLI has no new dependency. Sources remain read-only.

The source init wrapper returns a tape value only inside the active probe scope. The probe clears/stops the selected emitter, disables prewarm and automatic rate emission, explicitly emits one particle and records its immediate state. It covers five constant uniform inputs plus a nonconstant tape for all twelve emitters (72 cases), then radius thickness zero/0.35 for five applicable emitters (10 cases). Compare lifetime, initial local position/velocity, XY size, effective initial Euler values, byte color, separate particle seed and exact draw order/count at numeric tolerance `2e-5`. An additional 108 nonnegative integer pseudo-random queries cross-check the selector arithmetic. This gives 1,584 checks. An incorrect birth point and incorrect draw order must fail.

No prewarm, motion, lifetime-module randomness, arbitrary seed distribution or image equivalence is established by these parameter checks. The separate native motion and image comparisons remain required. Release test callables and allow engine cleanup before exit; resource-leak warnings/errors are not accepted as clean runs.

## Fixed-input scene diagnostics

The scene comparator accepts `--mode live --particle-random VALUE`, with a finite `0 <= VALUE < 1`. It requires the source-versioned sampler. The original init wrapper limits fixed values to particle-system/shape/texture-animation call stacks, and gameplay decisions retain their separate recorded controls. Native scene-tree node attachment supplies the callable to existing and newly spawned emitters. Record the control and nonzero draw counts in both captures; reject silently unapplied controls.

Repeat fixed-input captures from fresh source and target scenes before interpreting cross-engine metrics. Preserve image failures independently of repeatability; matching random inputs and birth parameters do not establish complete effect fidelity.
