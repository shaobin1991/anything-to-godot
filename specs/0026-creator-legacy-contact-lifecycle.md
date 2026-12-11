# Legacy Creator contact, input and ownership probes

English | [简体中文](0026-creator-legacy-contact-lifecycle.zh-CN.md)

Status: source-observation helpers. The product does not install a target contact, controller or ownership adapter.

## Source fixture

Use the source/build revisions from [spec 0025](0025-chipmunk-motion-phase.md). Each case requires a fresh read-only published play page, fixed `Math.random=()=>0.5`, ready scene/space and clean browser errors.

## Contact observations

Run `tests/engine/creator1_chipmunk_contact_probe.js` with `floor`, `bullet-meteor`, `tangent` or `bullet-floor`. The probe advances actual source components for 60 steps at 1/60, records removal calls relative to Space.step and observes effect creation. Audio calls are intercepted for event recording; playback needs a separate check.

Capture callback tick, effect position, shape/body membership and the phase of each removal. The near-tangent fixture overlaps by 0.001 units and does not establish exact-touch or separated-boundary behavior.

A target adapter must preserve event timing, preceding-display-position dependencies and post-step deletion. Test persistent contact response independently from destructive events. Include near misses, simultaneous contacts, callback order, runtime insertion/removal and variable frame rates.

## Input and ownership observations

`tests/engine/creator1_input_lifetime_probe.js` records keyboard transitions, shot origin/velocity/body and sprite angles, and visual retirement versus independent-body presence. It resumes engine frames to observe deferred destruction.

The fixture covers last-pressed angular speed, either-key-release stopping, configured angle limits, the 9999/10000 millisecond lifetime boundary and a body retained after its node retires. A target comparison must also check later collisions and owner cleanup before claiming equivalence.

## Reports

Retain source identity, probe hashes, browser errors and actual observations with the migration output. Keep source-only results separate from target acceptance. Small image differences do not waive timing, collision or ownership failures.
