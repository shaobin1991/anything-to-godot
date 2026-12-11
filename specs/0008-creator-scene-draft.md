# Creator scene draft

English | [简体中文](0008-creator-scene-draft.zh-CN.md)

Status: implemented locally for the stated subset; full playable migration remains in progress.

## Input and output

`scripts/prepare_creator_scene.py` accepts an imported Creator 3.3 project, a matching `inspect-creator` output, a scene UUID and a new independent output. The source project and its `library/` remain read-only. Creator import is a separate prerequisite; this helper does not run or redistribute the editor. The current target preview uses 720×1280; another viewport needs explicit layout verification.

The output contains `scene-data.json`, project settings, required image/audio files, available root license/NOTICE files under `source-notices/`, and a preparation report. The report binds the read serialized dependencies and copied resources to hashes, lists missing assets within the supported collection scope, and leaves gameplay conversion and runtime verification explicitly incomplete. A successful preparation does not resolve rights to the copied assets.

Particle components retain their expanded serialized configuration. Their referenced materials are collected separately under `particle_materials`, and their material/renderer texture references join the shared texture collection. This includes source hashes and copies needed image files, but does not create target particle behavior or translate particle shaders. Keeping them separate prevents the unlit mesh-material builder from interpreting particle materials as ordinary surfaces.

## Deterministic subset

- Expand local node/component references, prefab property overrides, nested instances and target overrides. Each instance has separate values. Ambiguous/missing targets, cycles and mounted/removed members are errors.
- Decode uncompressed static triangle meshes with supported float attributes and 8/16/32-bit indices; validate bounds, indices and finite values; reverse triangle winding for Godot.
- Prepare unweighted, clamped scalar channels for vector/color tracks. Linear and cubic Hermite channels retain source keys/derivatives for native Bezier tracks; channels containing constant segments use a 60 Hz value-track fallback. Unsupported easing, weights, binding and clip modes fail. Euler-animated Node3D transforms use YZX order. Continuous-time and playback equivalence require comparison.
- Keep expanded component data for agent-authored behavior work. A report with no missing mesh/material/sprite assets does not imply every particle or script reference was collected.

`scripts/build_creator_scene.gd` constructs editable Godot scenes and native ArrayMesh resources. The tested material subset is builtin-unlit opaque/alpha-blend; UI uses authored positions/anchors at the stated viewport. Native AnimationPlayer resources carry Bezier or fallback value channels and playback speed. Collider geometry is prepared as Area3D/BoxShape3D; collision layers/masks remain disabled until gameplay semantics are configured. This is not a general rigid-body conversion.

Existing generated scenes are rejected before construction; do not rerun into user-edited scenes. Use another prepared output for a changed builder. The [native particle adapter](0010-creator-native-particles.md) is constructed separately from mesh materials and remains pending fidelity verification. Unimplemented scripts, audio behavior, buttons and body/contact semantics remain in `scene-build-report.json`. Preserve diagnostics until implemented and verified.

## Evidence

Offline tests cover binary mesh boundaries, interpolation, prefab isolation/reference errors and output/source preservation. The [official tutorial validation record](../docs/validation-inputs.md#creator-airplane) describes the actual input and local scene checks. `tests/engine/validate_creator_scene.gd` checks hierarchy, geometry, orthographic projection, animation resource presence/speed and visible rendering. It previews the menu by explicitly initializing its visibility, freezes animations at time zero and reports its bounded render warmup. These checks do not exercise gameplay, prove animation equivalence or establish pixel equality with the source.
