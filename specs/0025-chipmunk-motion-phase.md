# No-contact Chipmunk motion phase

English | [简体中文](0025-chipmunk-motion-phase.zh-CN.md)

Status: verified-in-scope for the observed Creator 1.0.1 application's free-flight traces; contact handling remains unverified.

The source fixture uses The Cannon, application commit `2b1fb3b3b9ff1c25552f8ea62c3628f7a8e44054`, published build commit `35501be10ccfd02e64e1d68a868ae59454810fd5`. Observe its existing `game` and `bullet` components with `tests/engine/creator1_chipmunk_motion_probe.js` in a read-only, locally served published `play/` build. Wait for the scene and physics space, use a fresh page with `Math.random=()=>0.5`, collect browser errors and add an empty `browser_errors` list only when none occurred. Preserve source/build/probe hashes with the resulting JSON. The helper manually advances the source game component; it does not establish automatic frame-loop order or scheduler equivalence. No game assets or engine runtime are bundled.

`tests/engine/compare_chipmunk_motion_phase.gd` consumes that JSON through `--reference` and a fresh `--output`, using a caller-supplied independent Godot project. Run Godot 4.6.3 headlessly. Each case declares initial position/velocity, gravity, shape size, fixed dt and observed position/velocity samples. Convert source Y-up to Godot Y-down, use zero replacement damping, disable sleep and contacts. Require each position and velocity component within 0.002 source units. Reject unsupported source versions and nonreciprocal fixed steps. Output retains actual states and individual failures.

The default test uses native RigidBody2D with `custom_integrator=true`, applying gravity in `_integrate_forces` after the current step's positional advance. Native collision/position machinery remains in use; this is a bounded force-phase adapter. `--default-integrator` is a required negative control: aligned gravity and damping alone must fail the same positional threshold. Caller configuration must not contain another gravity override or interacting bodies.

The fixture compares three step sizes and twenty states per case, covering position and velocity XY. Require the corrected mode to pass, the default-integrator control to fail and both runs to have clean stderr. Scope excludes collisions, restitution/friction, callbacks, removal, variable dt, visual rotation and complete gameplay.
