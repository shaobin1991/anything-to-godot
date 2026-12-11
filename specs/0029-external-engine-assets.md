# 0029: External engine asset imports

English | [简体中文](0029-external-engine-assets.zh-CN.md)

The read-only `scripts/check_character_assets.gd` contract and native save/reload acceptance are specified in [character validation](../docs/character-validation.md). Structural success must retain behavior/deformation verification as false.

Status: experimental, for two explicitly supplied external Godot backends. See [usage and rules](../docs/external-engine-assets.md).

## Contract

- Accept a serialized Unity Assets directory for unity-unidot, or a schema-v2 Unreal layout bundle with relative model/texture dependencies for unreal-layout.
- Require a Godot path; use an explicit tool path or acquire the pinned converter in an external managed cache. Verify archive, tree and license hashes; preserve source inputs, original dependency files and required notices. Do not execute source gameplay, install editors or modify the original Unity/Unreal project.
- Read-only doctor must not download or change files. Offline acquisition requires a ready cache entry. Modified or redirected managed entries fail without replacement; download/hash/license/archive failures must not publish a tool. Preserve original licenses and record acquired revision and local patches in generated targets.
- Reject existing/overlapping output, redirected input files, incompatible known camera-patch input, unsupported Unreal sections and textual glTF dependencies outside the supplied bundle.
- Execute the importer in owned scratch, require a fresh positive receipt and scenes, retain failures and diagnostics, and publish a new independent target. Exit 0 means asset_imported, not behavior equivalence; errors return nonzero.
- Engine/script errors in either output stream must fail even with an upstream completed=true receipt. Only explicitly recognized editor shutdown RID/resource/PagedAllocator leak diagnostics remain nonfatal and visible; they do not establish clean runtime acceptance.
- Record source/dependency/integration hashes, source-script omissions, the applied compatibility patch, engine identity, generated scenes and available diagnostics. Keep behavior_verified=false.
- Preserve notices in the target; keep downloads, real source projects, editor caches and run artifacts outside the product.

Before importing, check the option column of Godot `--help` for `--headless`, `--editor` and `--import`. Missing options fail before importer execution; mentions in descriptions do not establish support.

## Acceptance

For the pinned Unreal helper, patch only the recognized scene-instance owner branch in staging to mark the instance editable. Record original/patched hashes and fail unknown or already-patched implementations without writing them. Require a synthetic original-failure/patched-success check of child material override, visibility range and shadow settings after saving and fresh-process reload. The dependency cache must remain unchanged. Before launch, reject any nonempty top-level field outside version, level/project metadata, counts, meshes, actors and lights; allow empty inactive feature sections. Keep scene-instance persistence distinct from rendering and gameplay acceptance.

Run each real backend on source-editor-generated minimal inputs and load the output in Godot. Compare observed source/target hierarchy, transforms, mesh bounds, material/texture, camera size and applicable light range. A baseline with no scripts or animated actors establishes no gameplay or animation support.

The camera rule requires a control rejecting the unmodified pinned adapter's collapsed orthographic size and a passing full-height mapping. Failed native/editor stages, missing receipts and missing geometry must not become successful migration claims. Filesystem tests cover publication failure, protected output, known-patch revision drift, uncovered sections and escaped glTF dependencies. Headless shutdown diagnostics remain explicitly visible; they do not establish clean exported-runtime behavior.

The CLI discovery command lists core workflows; this source helper is separate. Further backend versions and source capabilities require new scoped acceptance rather than a broader label.

## Selected Unity scene context

`inspect_unity_context.py` requires a source project, installed editor, explicit saved Assets scene paths, new output and independent owned workspace. Copy Assets/Packages/ProjectSettings, reject redirected inputs, and run the bundled editor exporter only in that disposable copy. Scene loading may execute source editor callbacks; inputs must be trusted. Do not start play mode or install editors. External local dependencies require separate preparation.

Export schema-v1 scene/node IDs and hashes, attached MonoBehaviour source/hash/type, enabled state, declared callback signatures and serialized properties. Use Unity's own serializer, including hidden fields. Distinguish resolved/null/missing object references and unsupported value types. Missing components remain gaps. Retain the full copied-source inventory; reject source changes, native failure, missing receipts and existing output. Clean scratch after success/failure and retain the latest editor log. No target correspondence, call graph, behavior conversion or behavior verification is implied.

Saved native AudioSource records are separate from attached MonoBehaviour records. Preserve component identity/enabled state and selected serialized clip, output-mixer-group, playback, gain, pan and bypass fields, using the same resolved/null/missing reference contract. Missing properties remain gaps. Exporting these settings does not export the mixer DSP graph, snapshots or audio output; those remain explicit inspection/validation requirements.

Native acceptance requires an editor-created scene with a hidden scalar, array, object reference, callback declarations and duplicate object names. Verify saved values without executing play mode, resolve the reference by node/Transform ID, and retain script hashes. Failure tests require no publication for missing receipts or concurrent source edits, and no editor launch for existing output or escaped scene paths.

## Selected Unreal map context

Record map override/project-default GameMode candidates and their native class-default HUD, PlayerController, Pawn and GameState references separately from placed actors. Do not infer effective settings from arbitrary INI keys or claim URL/prefix/server selection is resolved. Configured classes that cannot load must fail inspection rather than silently lose the entry point.

`inspect_unreal_context.py` accepts a saved .uproject, installed UnrealEditor-Cmd, explicit `/Game` map packages, new output and independent owned workspace. Copy Content/Config/Plugins/Source/Binaries plus the descriptor; enable Python/editor scripting plugins only in that copy. Reject redirected input, invalid/absent maps and existing/overlapping output before launch. Do not install editors, compile modules or enter play mode. Trusted input is required because loading maps can execute construction/editor code.

Export schema-v1 loaded actor identities, classes, attachment parents, centimeter world positions, degree rotations, scales, tags and component identities/classes. The component property subset is attachment parent, static mesh, materials, light intensity and point-light radius. Include direct on-disk hard/soft package dependencies, copied native/build source paths and source hashes. Preserve explicit gaps for Blueprint graphs, C++ bodies, execution order, unloaded actors and other property types. Missing receipts, nonzero native exit and changed source must prevent publication; always clean scratch and retain the latest native log. Keep behavior_verified=false; no target correspondence is established.

UE 5.6.1 native acceptance uses an editor-generated saved map with a Blueprint actor and attached point light. Verify Blueprint class linkage, distinct object paths for identical labels, attachment, centimeter position, tags, intensity/radius and a direct Blueprint package dependency. Filesystem tests require publication of a fresh receipt without editing original plugins, cleanup on missing receipt, and rejection of existing output, escaped maps and concurrent source edits.

## Unity metadata checks

The staging nested-sequence patch must pass multiple outlines, physicsShape and subsequent sibling-field checks, with the unmodified parser as a failing control. Reject unknown patch anchors and reapplication without changing the cache. Native context exports component types, recursive serialized dependencies, package provenance and Sprite sub-asset metadata; serialize 64-bit local IDs as strings. Do not copy or translate package source. Metadata inspection establishes neither 2D/UI conversion nor gameplay equivalence.
