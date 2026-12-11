# Cocos Creator family: reuse and version extensions

English | [简体中文](cocos-creator-family.zh-CN.md)

The architectural scope is the engine family, including versions not yet implemented. Executable support and verification remain bounded by the actual adapters and evidence. An unknown version is an extension opportunity, not proof that all existing knowledge is unusable or that conversion already works.

## Knowledge layers

### Effective update cadence

A source component can subtract a fixed amount per update while an action uses elapsed seconds. Preserve that relationship, including the engine's effective frame cap and update/action order. Running the same update body at the target display refresh rate can change gameplay even when every constant was copied correctly. Select an explicit source-step owner when required; do not compensate by changing gravity, movement or jump parameters. This is a source-derived recipe, not an engine-family-wide fixed-rate assumption.

Minimum check: replay the same timed input at several render rates, compare executed source-step counts and state checkpoints, and include a render-driven-update negative control. Single-click success at one refresh rate is insufficient. Obtain the cadence from source configuration/runtime, rather than assuming all Creator projects use one rate.

1. Cross-engine foundations: ownership, numeric behavior, coordinate spaces, input consumption and evidence contracts. Start at [foundations](foundations.md) and [cross-cutting checks](cross-cutting.md).
2. Creator-family semantics: reusable concepts and recipes, with explicit prerequisites. Keep one canonical rule ID and link version-specific implementations instead of copying independent authoritative rules.
3. Version adaptations: project/asset schemas, API names, importers, physics backends, lifecycle and scheduler differences. Each adaptation declares its source version, target version and unsupported inputs.
4. Project configuration: viewport, engine settings, plugins, custom scripts, service configuration and application-specific scheduling. Keep these separate from engine-wide claims.

The shared layer contains verified common behavior only where evidence supports it. A single-version finding can still be a candidate for another version; candidate applicability and passing verification are different facts.

## Existing reuse candidates

| Concern | Existing entry points | Reuse across versions | Verify or adapt |
|---|---|---|---|
| Assets and references | [3.3 scenes/assets](cocos-creator.md), [2.4 drafts](cocos-creator-24.md) | Source IDs, dependency inventory, provenance, unresolved-reference diagnostics and independent output contracts | File extensions, serialized object schemas, UUID encoding, importer metadata and prefab overrides |
| 2D display | [2.4 display recipes](cocos-creator-24.md), [foundations](foundations.md) | Separate local transforms, anchors, content dimensions and texture regions | 3.x UITransform/Canvas behavior versus 2.x node dimensions; coordinate frames and runtime sizing |
| Ownership and state | [2.4 model/lifetime recipes](cocos-creator-24.md), [cross-cutting checks](cross-cutting.md) | Inspect owner graphs, value-copy boundaries, persisted/global/component state and retiring callbacks | Actual source object semantics, target ownership and each reload path |
| Time and actions | [foundations](foundations.md), [2.4 phase recipes](cocos-creator-24.md) | Capture caller scheduling, input/update/action phases and threshold counterexamples | Scheduler ordering, action/tween APIs, physics step ownership and project batching |
| Physics | [1.0.1 legacy physics](cocos-creator-legacy.md), [foundations](foundations.md), [3.3 records](cocos-creator.md) | Comparison methodology: aligned units, geometry, material, tick rate and traces | Backend and integration changes; Chipmunk/native/3D implementations are not interchangeable |
| Services and runtime | [platform services](../platform-services.md), [2.4 bootstrap/audio recipes](cocos-creator-24.md) | Explicit outcomes, reward boundaries, isolated reference runtime and cleanup checks | Platform SDK, native bridges, engine initialization and audio backend |

This table is a discovery index, not a compatibility matrix. It links current knowledge without asserting that a 3.3 implementation has passed on 2.4 or conversely.

The [3.4 adaptation record](cocos-creator-34.md) reuses the particle runtime with scoped birth checks while retaining the imported-scene helper's 3.3 version gate. Treat collision response and rendered effect gaps independently from successful configuration or birth checks.

## Workflow for an unseen version

1. Identify engine family, exact version, subsystem and project configuration. Consult family/common entries and neighboring-version rules before starting new research.
2. List candidate rules even when their verified version differs. For each, compare source declarations, schemas and settings; classify it as unchanged, needing an adaptation, contradicted or unknown.
3. Reuse unchanged algorithms/contracts with a small applicability check. Add a version adapter for representation/API differences. Do not clone an entire converter or rewrite a validated port merely because the version number changed.
4. Run the smallest discriminating source/target fixture. Widen that rule's applicability only for the behavior actually checked. Preserve contrary evidence and keep other versions' previous evidence intact.
5. For executable tools, retain explicit capability checks: select an applicable adapter or emit a diagnostic naming the missing adaptation. Candidate knowledge does not authorize silently parsing an unsupported schema.

Each canonical rule should distinguish `verified_versions`, `candidate_versions`, prerequisites, version differences, adapter locations and validation evidence. These can be documented fields today; there is no implemented automatic rule resolver or universal adapter registry. Future executable selection should consume these applicability facts rather than infer support from a broad version range or filename.

An extension is successful when it adds the missing differences and verification while retaining reusable knowledge from earlier ports. New versions must neither bypass capability gates nor become isolated knowledge silos.
