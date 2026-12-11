# Cocos Creator 3.4 adaptations

English | [简体中文](cocos-creator-34.zh-CN.md)

Use the [family rules](cocos-creator-family.md) and [3.3 reference](cocos-creator.md) as candidates, then verify the actual 3.4 configuration. Project inspection accepts supported 3.x metadata; the imported-scene preparation helper remains restricted to 3.3. These recipes do not establish a general 3.4 converter.

## Particles — ShapeModule

### Sphere volume and local transforms

ID: `cocos-creator.v3-4.particle.shape-birth`. Source: Creator 3.4.2 CPU particles; target: Godot 4.6.3 Compatibility. Implementation: [runtime adapter](../../src/anything_to_godot/runtime/creator_particles.gd). Verification: `verified-in-scope` for the controlled birth fields in the [reference acceptance record](../validation/creator-projectile.md); broader effect fidelity is `unverified`.

Official definitions: [ShapeModule](https://docs.cocos.com/creator/3.4/manual/en/particle-system/emitter.html), [versioned shape enum](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/enum.ts), and Godot [Basis.from_euler](https://docs.godotengine.org/en/4.6/classes/class_basis.html#class-basis-method-from-euler). The enum link is an official-source fallback for serialized shape IDs.

Sphere and hemisphere are separate shapes. In the checked CPU birth path, sample a signed full-sphere direction for sphere volume, retain the source's linear radius-thickness sampling and preserve random draw order/seed generation. Replacing it with a generic uniform-volume sampler changes the source distribution. Runtime observations, rather than geometric intuition alone, establish this sampling recipe.

Shape rotation/position are separate from the emitter node transform. Apply a degree-to-radian YZX basis to the sampled local position and direction, then translate position only. Preserve the existing box-size treatment; do not multiply its shape scale a second time. A single-axis example cannot establish Euler order: the controlled checks include a nonzero three-axis rotation and local translation. Inherited nonuniform scaling, align-to-direction and random direction/position modifiers require additional evidence.

The shared source probe supports 3.3.2 and 3.4.2. Set `window.portBirthShapeTransforms = true` to include the transform counterexample. The native birth checker accepts `--particle-scene res://effect.tscn` for a separately instantiated target effect. Original Web initialization, trusted source and target import remain caller responsibilities. The existing pinned 3.3 comparison wrapper retains its source/version checks.

### Builtin material technique 4

ID: `cocos-creator.v3-4.particle.premultiply`. Implementation: runtime/shader branch. Evidence basis: `official-definition` and `runtime-observed`; rendered verification: `verified-in-scope` for the controlled 3.4.2/4.6.3 RGB material fixture below.

Read the [versioned builtin effect](https://github.com/cocos/cocos-engine/blob/v3.4.2/editor/assets/effects/builtin-particle.effect) technique and blend state; a particle material name is insufficient. The checked source uses technique 4, premultiplied color with alpha blending. Its particle alpha affects the sampled RGBA before output conversion, including the alpha channel itself; tint properties are unused. Preserve this separately from ordinary additive and alpha techniques. Godot's [spatial shader blend modes](https://docs.godotengine.org/en/4.6/tutorials/shaders/shader_reference/spatial_shader.html#render-modes) describe the target blend stage. Local parameter and birth checks alone do not validate the final pixel composition; use the independently captured material fixture.

The technique still uses source-alpha/one-minus-source-alpha blending; its name does not select a target premultiplied-alpha blend mode. For white opaque texture, white particle RGB and particle alpha 128/255 on black, the checked source produces RGB `(32,32,32)`; omitting the extra particle-alpha factor produces `(128,128,128)` and fails the negative control.

The [material fixture contract](../../specs/0010-creator-native-particles.md#creator-342-technique-4-material-fixture) covers six synthetic RGBA cases and two using the reference's real texture. Native offscreen RGB MAE is zero for the synthetic cases and below 0.34/255 for the real-texture cases. A separate standard Godot 4.6.3 Web Release passes all eight cases below 0.67/255. Both use limit 2/255. This establishes only isolated camera-facing RGB composition on opaque black. Emission timing, lifetime motion, full effect images, framebuffer alpha, other backgrounds and HDR remain unverified.

## Particles — ParticleSystem and Burst

### Emission phases, counters and capacity

ID: `cocos-creator.v3-4.particle.emission-phase`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for 42 conditions, 1,080 observations and 8,440 checks on Godot 4.6.3; counts and accepted births match exactly, scalar tolerance is `1e-6` and maximum error is below `5.8e-8`. Three conditions additionally match 144 actual Director/Godot process frames after explicit play.

The [ParticleSystem update/emission path](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/particle-system.ts) emits before updating and removing particles. Capacity uses that pre-update cohort; an expiring particle still occupies a slot during emission. Advance a newborn only once, and remove it within that update if its extended lifetime has already elapsed. Stop non-looping emission when the new elapsed time exceeds duration, including an update that crosses the boundary.

Rate curves use elapsed time divided by duration without wrapping, and coefficient 1. Emit the floor of accumulated rate only when its remainder is strictly greater than one. Birth lifetime, speed, size and rotation use the wrapped cycle phase instead. Preserve that distinction across loops.

[Burst.update](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/burst.ts) uses a half-open interval derived from the wrapped clock, emits at most one repeat per group per update and evaluates count at scheduled time with coefficient 1. Positive fractional requested counts produce a ceiling number of attempts; capacity can discard attempts. Preserve the source lifetime extension and missed-repeat behavior rather than catching up every scheduled event.

The [source probe](../../tests/engine/creator_particle_emission_probe.js), [direct checker](../../tests/engine/compare_creator_particle_emission.gd) and [frame checker](../../tests/engine/compare_creator_particle_emission_frames.gd) use shared [synthetic cases](../../tests/fixtures/creator-particle-emission/cases.json). Compare cohorts as multisets of age/lifetime and tested birth parameters; pool and drawing order are separate. Preserve delta bits using the recorded little-endian float64 bytes, as in the [3.3 burst contract](../../specs/0022-creator-particle-bursts.md); JSON decimal parsing can change a strict counter boundary.

Scope includes nonnegative rate curves, positive lifetimes/durations, integer repeat counts, non-looping bursts, rate-only loops, capacity zero/saturation, clear/restart and birth lifetime/speed/size-X/rotation-Z curves. Negative controls cover threshold, fractional counts, rate/birth phase, emission order, duration crossing and wrong frame rate. Activation, pause/stop flags and clock reset, looping bursts, nonconstant random streams, prewarm, drawing order and complete effect pixels remain outside this result.

## Particles — VelocityOvertimeModule

### Local gravity, velocity and expiry order

ID: `cocos-creator.v3-4.particle.motion-order`. Source: Creator 3.4.2 CPU particles; target: the bounded Godot 4.6.3 position adapter. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for 68 conditions, 3,040 observations and 21,726 checks at tolerance `2e-5`; maximum error is below `5.4e-6`.

The [CPU update](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/renderer/particle-system-renderer-cpu.ts) decrements remaining lifetime and removes particles when it becomes negative; zero is still observable. Gravity accumulates into base velocity. The [velocity module](https://github.com/cocos/cocos-engine/blob/v3.4.2/cocos/particle/animator/velocity-overtime.ts) adds local module velocity, applies the speed modifier to the sum, then position advances. Sample curves at the updated age with the [shared key rules](cocos-creator.md#realcurve--key-lookup-and-step-boundaries). Read particle acceleration separately from physics-world gravity.

Time-varying velocity-axis curves use the position adapter even when gravity is zero; zero acceleration does not make its lifetime curves constant. Disable native CPU particle gravity and initial speed in this path so integration occurs once. Constant velocity axes with zero gravity retain the native path and its speed curve. The [source probe](../../tests/engine/creator_particle_motion_probe.js) and [target checker](../../tests/engine/compare_creator_particle_motion.gd) start from declared controls and original birth random draws, without copying source positions. They cover zero/positive/negative gravity, identity/three-axis rotation, 30/60 Hz, variable steps, exact expiry boundaries, ranged velocity/speed and linear/step/cubic curves. Wrong modifier order, frozen zero-gravity curves and early expiry are rejected. A maintained [synthetic reference](../../tests/fixtures/creator-particle-motion/reference.json) permits regression checks without a source game; setup is in [spec 0010](../../specs/0010-creator-native-particles.md#controlled-motion-and-scalar-curves).

Scope is one particle, local simulation/velocity, unit scale, identity ancestors and explicit updates without prewarm. Ordinary native-only motion, other ancestor transforms, time-varying gravity, burst scheduling, pooling, automatic playback and rendered-motion parity remain unverified.

## Input — EventMouse

### EventMouse wheel values

ID: `cocos-creator.v3-4.web.wheel`. Scope: Creator 3.4.2 Web and Godot 4.6.3 Web. Implementation: [opt-in runtime helper](../../src/anything_to_godot/runtime/creator_web_wheel.gd), [contract](../../specs/0040-creator-web-wheel.md). Verification is limited to the browser inputs recorded in the reference; native OS/device input remains unverified.

The official [Creator Web source](https://github.com/cocos/cocos-engine/blob/v3.4.2/pal/input/web/mouse-input.ts) reports `scrollY = -5 * deltaY` and does not convert delta mode. The [Godot Web source](https://github.com/godotengine/godot/blob/4.6.3-stable/platform/web/display_server_web.cpp) normalizes pixel, line and page inputs differently. These official-source fallbacks supply the units missing from a generic scroll API description. Copying the gameplay sensitivity alone changes behavior; multiplying every target factor by a constant also fails when delta mode changes.

Retain the raw DOM delta alongside the target event before applying the original gameplay sensitivity/clamp. Consume records in `_input`, including horizontal events and UI-consumed events; apply the result in the appropriate gameplay route. Do not trigger gameplay directly from the DOM callback. Attach/detach the helper with the owning scene, check queue failures and test consecutive/mixed-mode events. See the contract for installation and unsupported routes.

Check UI consumption separately. Godot's [Control.mouse_force_pass_scroll_events](https://docs.godotengine.org/en/4.6/classes/class_control.html#class-control-property-mouse-force-pass-scroll-events) defaults to true, so `MOUSE_FILTER_STOP` alone does not stop wheel propagation. Where the original panel blocks wheel input, disable this flag on the blocking control and retain the `_unhandled_input` gameplay route. The reference checks both a wheel over the open options panel and the next wheel over the game; a consumed UI event must not leave a stale DOM record.

## Physics — materials and body configuration

### Fixed dynamic material family

ID: `cocos-creator.v3-4.cannon.material-family`. Source: the checked Creator 3.4.2 Cannon.js setup; target: GodotPhysics3D in Godot 4.6.3. Evidence basis: `document-derived` with partial runtime observations. Verification: `partial`; collision trajectory equivalence is not established.

Start with the [source rigid-body contract](https://docs.cocos.com/creator/3.4/manual/en/physics/physics-rigidbody.html), the selected backend's material combination and [Godot PhysicsMaterial](https://docs.godotengine.org/en/4.6/classes/class_physicsmaterial.html). Creator 3.4.2 [pins @cocos/cannon 1.2.8](https://github.com/cocos/cocos-engine/blob/v3.4.2/package.json); its [fixed-revision narrowphase](https://github.com/cocos/cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/world/Narrowphase.js) defines the product-based coefficient path. Both the backend and effective per-shape/default materials must be identified; another Creator physics backend needs its own rule.

For a scene with one dynamic material family and otherwise static colliders, product-based source coefficients can be represented with GodotPhysics material flags. Let the source dynamic friction/restitution be `mu`/`e`, and each static material be `mu_s`/`e_s`:

| Target material | Friction | Bounce | Flags |
|---|---|---|---|
| Dynamic family | `mu * mu` | `e * e / 2` | `rough=false`, `absorbent=false` |
| Static surface | `mu * mu_s` | `abs(e * e_s - e * e / 2)` | `rough=true`; `absorbent` when the bounce difference is negative |

This parameter recipe assumes coefficients in `[0,1]`, no source pair-specific overrides, one material per target body and only dynamic/dynamic-family or dynamic/static contacts. It is not a general encoding for several dynamic material families or a Jolt recipe. It preserves the requested combination coefficients; it does not make contact solvers identical.

Also align shape dimensions/centers, collision masks, gravity, timestep, linear/angular damping and mass properties. Automatic center-of-mass placement may remove a source collider offset's torque. Inspect measured backend inertia before using a target's automatic value. Keep free-flight comparisons separate from first contact, callback phase, rebound and resting motion. The reference retains rebound/resting failures independently of publication timing.

### Physics snapshot publication

ID: `cocos-creator.v3-4.physics.snapshot-phase`. Evidence basis: official implementation and scoped runtime checks. Scope: GodotPhysics3D 4.6.3, 60 Hz, observations after `physics_frame` then `process_frame`; other sampling routes require their own phase definition.

The versioned [Godot main loop](https://github.com/godotengine/godot/blob/4.6.3-stable/main/main.cpp) synchronizes and flushes physics queries before physics processing, then steps the server. A post-step server snapshot and the node's published transform/velocity or contact callback can represent different completed steps. Compare server contacts/state separately from node/callback publication with explicit step identities.

The [isolated native check](../../tests/engine/validate_physics_snapshot_phase.gd) uses two spheres and a fresh GodotPhysics3D project at 60 Hz. Its 81 checks cover published transform/velocity against the preceding server snapshot, contact/callback phase and a wrong same-row comparison that differs at impact. It checks sampling, not Creator contact-response equivalence.

```sh
godot --headless --path /work/physics-fixture --script /work/anything-to-godot/tests/engine/validate_physics_snapshot_phase.gd -- --output /work/evidence/snapshot-phase.json
```

Use an existing output parent and a new absolute output filename. The four reference fixtures show matching first source/server contact steps; source callbacks and target publication phases remain separate observations. Rebound/resting differences still fail acceptance.

### Contact compliance and penetration correction

ID: `cocos-creator.v3-4.cannon.contact-softness`. Source: Creator 3.4.2 with the pinned Cannon.js backend; target: GodotPhysics3D 4.6.3. Evidence: official definitions and six original-runtime head-on conditions compared with native parameter controls. The diagnosis is verified in that scope; a compatible contact-response adapter is not implemented.

The source [contact equation](https://github.com/cocos-creator/cocos-cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/equations/ContactEquation.js) includes signed penetration, restitution and the [constraint coefficients](https://github.com/cocos-creator/cocos-cannon.js/blob/e706ab2fe4fac1f3f8009a66ab7d5690d678f3fc/src/equations/Equation.js). Its correction contributes to physical velocity. Godot's [rigid-body contact solver](https://github.com/godotengine/godot/blob/4.6.3-stable/modules/godot_physics_3d/godot_body_pair_3d.cpp) separates positional bias impulses from rebound. Equal material coefficients therefore do not guarantee equal post-impact velocity.

For an isolated head-on normal constraint with zero external force and negligible angular coupling, let `g` be signed contact separation, `uA/uB` pre-solve normal velocities, `wA/wB` inverse masses and `a/b/eps` the observed source constraint coefficients. The normal impulse magnitude is `q = (-a*g + b*(1+e)*(uA-uB)) / (wA+wB+eps)` and `uA_after = uA - q*wA`. This restricted diagnostic explains the six immediate source rebounds; it is not a general solver implementation, multi-contact or friction mapping.

Vary both impact speed and initial separation before fitting material values. The reference's fixed material has different effective rebound ratios at different penetrations. A native bounce fitted to one case fails another. Increasing the tested iteration count or reducing shape bias changes neither the native head-on restitution result nor this missing source coupling. Keep the failure explicit rather than changing tolerances or applying a universal bounce multiplier.

The maintained [native check](../../tests/engine/validate_physics_contact_response.gd), under [spec 0041](../../specs/0041-native-contact-response.md), covers 18 cases and a position control: explicit [shape bias](https://docs.godotengine.org/en/4.6/classes/class_shape3d.html#class-shape3d-property-custom-solver-bias) 0.2 changes positional correction while leaving rebound unchanged. Zero shape bias selects the default. In the pinned rigid-body path, changing the space default-bias parameter alone is an ineffective control: the implementation uses a fallback of 0.8. Verify observable effect as well as parameter readback.

```sh
godot --headless --path /work/physics-fixture --script /work/anything-to-godot/tests/engine/validate_physics_contact_response.gd -- --output /work/evidence/contact-response.json
```

The fixture project must explicitly select GodotPhysics3D at 60 Hz. Passing this native check establishes the tested target behavior, not source parity. Games depending on the source response remain unresolved until a separately verified implementation preserves it.
