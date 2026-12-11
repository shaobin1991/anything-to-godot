# Creator particle burst frame boundaries

English | [简体中文](0022-creator-particle-bursts.zh-CN.md)

Status: verified-in-scope for seven fresh single-group scheduler cases; activation phase and complete effect rendering have separate scopes.

## Scope and definition

Creator 3.3.2, the pinned tutorial's single burst group at time 0 with six repetitions at interval 0.12, and Godot 4.6.3 Compatibility native-particle adapter. The [official main-module reference](https://docs.cocos.com/creator/3.3/manual/en/particle-system/main-module.html) defines burst time, count, repeat count and interval. It does not define discrete frame-boundary or missed-event behavior. The following are version-scoped runtime observations, not universal particle rules.

In fresh isolated emitters with rate-over-time disabled, a burst is processed when its event time is in `[previous_time, current_time)`. It supplies `event_time - previous_time` as the initial lifetime extension. Particle age/motion still advances by the full update delta. An event exactly at the interval end waits until the next update. Large updates that skip the next pending repeat do not catch up the group. Source count/age/lifetime snapshots, not an assumed scheduler formula, define the comparison oracle.

## Implementation boundary

Use separate full birth delta and burst lifetime extension; direct emit and continuous-rate behavior remain unchanged. Preserve source-version gating. Keep groups independent and do not turn a missed event into extra particles. Loop wrap, start delay, multiple/interacting groups, count curves, capacity exhaustion and arbitrary frame sequences need separate source checks before claiming coverage. Hidden-to-active frame order is a separate lifecycle issue and must not be fixed with an unexplained burst offset.

## Verification

`scripts/compare_creator_particle_bursts.py` uses the existing pinned-source comparison harness. Each source case instantiates a fresh emitter, disables automatic playback/prewarm and motion/modules, and records actual emit arguments plus count/age/lifetime after explicit updates. Target checks the same dt sequence at 60/30 Hz, 0.07, exact interval 0.12, and large steps 0.35/0.5/1.0. A mismatch returns nonzero; retain the source reference, native results, hashes and logs externally. Corrupt an expected cohort as a negative control. Re-run affected birth, prewarm and scene checks after changing the adapter. This contract does not establish rendered image or whole-game parity.

The source reference carries each input delta as eight little-endian Float64 bytes, decoded on the tested Godot 4.6.3 Windows target. Approximate decimal equality is insufficient to establish exact event membership. This is a version/platform-scoped test transport, not a portable binary serialization guarantee. References: [JSON numeric parsing](https://docs.godotengine.org/en/4.6/classes/class_json.html), [PackedByteArray decoding](https://docs.godotengine.org/en/4.6/classes/class_packedbytearray.html#class-packedbytearray-method-decode-double).

The comparison must pass the supported sequences, reject a corrupted expected lifetime and fail against an adapter that does not preserve these boundaries. Birth, lifetime-selector, prewarm-cohort and conditioned-motion checks are separate regressions.

## Activation phase

For version-scoped automatic restart after hidden activation, initialize playback on discovery and begin simulation on the next process frame. Explicit restart followed by manual advance retains its explicit-step behavior. Refresh drawing/inherited-scale uniforms even on activation. Validate count, elapsed time, age and lifetime across activation; other scene-load and lifecycle orders require separate checks.
