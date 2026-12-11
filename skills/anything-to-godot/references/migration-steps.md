# Step-by-step migration execution

Use this checklist for a whole-game request or a port inherited from another agent. A runnable route is an implementation milestone. The requested scope remains the completion contract. These are manual execution gates, not an automatic converter or a certification tool.

Keep one migration record in the durable session defined by [the task workspace layout](execution-loop.md#choose-the-task-workspace), outside the tool, source and target projects. Use the template below, or add its missing fields to an existing record. Do not regenerate a working target or discard existing evidence just to follow this format. Read [project migration](project-migration.md) for context selection and [assets](assets.md) for asset checks.

## 1. Preserve the requested outcome

Read the user's requirements and the current source, target, branch and working-tree state. Write the requested outcome verbatim in the record. State whether the task is a whole game, a named subsystem or an explicitly requested slice. A demonstration, approximation or placeholder needs a pending requirement; it does not remove that requirement.

**Output:** paths, versions, objective and local-change ownership. **Gate:** the record preserves all requested behavior, presentation and service boundaries. Reuse established scope; ask only about genuinely missing decisions that affect work. Do not ask users to reconfirm an already explicit whole-game request.

## 2. Inventory independently of the target

List source entry points and reachable player routes: startup, menus, play, pause, win/loss, retry, progression, economy, persistence, settings and platform services where present. Inventory gameplay variants from all supplied level/configuration data. Inspect serialized scenes/prefabs, atlases, animation sequences, particle definitions, audio and platform application icons. Distinguish numbered playable data from templates or unused files.

For every required route or variant, add a ledger row with its source entry and acceptance check. Derive rows from source and requirements, not from the features the port already implements. Keep uncertain or unreachable behavior explicitly unresolved until inspected; do not translate dead code merely because its class name looks relevant.

**Output:** source-derived scope ledger. **Gate:** every requested category is represented, including unfinished categories. File counts and successful initialization are inventory facts, not proof of gameplay coverage.

## 3. Establish the available baseline

Try the existing original package or build instructions when available. Record startup command, viewport, platform, input sequence, clocks and random controls, then capture matching routes. Inspect supplied material before requesting a package or screenshots.

If the original cannot run, record the exact missing dependency and continue independent source-based work. For pure rules, a bounded harness may compile actual selected source functions with declared renderer/service/storage shims. Record source/extraction hashes, ABI normalization and test inputs. Do not compute the expected result using the target implementation or claim that a harness ran the original application.

**Output:** baseline evidence or a specific unavailable check. **Gate:** source-derived rules, target runtime results and original-runtime comparisons have separate labels. Missing original runtime blocks a parity claim, not all authorized implementation.

## 4. Trace one unit before writing it

Select the next unfinished ledger row with satisfied prerequisites. Read its entry, active function bodies, declarations, callers, state changes, callbacks and assets. For data fields, write `field -> active reader -> enum/type -> meaning -> target representation`. Record units, axes, origin, array row order, pairing indices and update order.

Check early returns, commented branches and other active callers before asserting behavior. Preserve source quirks unless redesign is requested. A project-specific data schema is not an engine-wide format; reusable API rules need their own version scope.

**Output:** a short source-to-target mapping and one concrete expected transition. **Gate:** each numeric value and state transition has a source location; guessed fields remain unresolved. Do not implement from names alone.

## 5. Validate assets before rebuilding presentation

Use a supported converter where its contract fits. Otherwise keep the project-specific adapter external. For atlases, check declared pixel format/channel masks, runtime alpha mode, rotated physical rectangles, trimming, canvas size and pivot. Verify asymmetric color markers, partially transparent pixels and a non-square rotated frame; a square opaque sprite cannot expose all these errors. Do not infer byte order from a platform name or premultiplication from the presence of alpha.

Check every loaded atlas/reference for missing frames and bounds. Inspect actual rendered examples from distinct asset groups. Preserve supplied higher-resolution application artwork and export overrides separately from scene textures. Missing source assets remain recorded; do not silently substitute unrelated art and claim parity.

For unexplained texture brightness differences, compare decoded RGBA bytes before comparing screenshots. Inspect PNG gAMA/sRGB metadata and the source loader's color handling; a lossless file can still decode differently across engines. Isolate metadata changes in a derived asset while retaining original compressed image data and provenance. Compare premultiplication rounding against actual source-loader bytes, including low/opaque alpha boundaries. Validate the ordinary imported and exported resource paths; a raw image-file diagnostic does not prove export behavior. Do not remove all project color metadata or alter screenshot brightness to hide a mismatch.

**Output:** editable assets, provenance and checks with stated coverage. **Gate:** geometry and colors are checked before compensating through target UI offsets or tints.

## 6. Implement one source unit with editable structure

Use native Godot scenes/resources for source prefab, UI and effect instances where practical. Keep hierarchy, anchors, pivots, local transforms, clipping and stacking inspectable. Adapt the actual source behavior and expose its parameters rather than replacing it with a generic game that resembles the source.

Validate draw order in the composed scene, including the full-screen backdrop and CanvasLayer boundaries. A correctly imported texture and an isolated component's negative Z value do not prove it is visible: sibling/parent Z accumulation can place it behind an opaque background. Trace source parentage and depth for the backdrop, board/panel, objects and overlays; check the actual rendered ordering. Keep the missing-layer capture as a failing control when correcting that ordering.

Exercise inherited UI in an actual fresh export as well as the editable project. Compare button positions, sizes and anchors at instantiation and after entry animation. Exported scene state can expose layout defaults that a raw .tscn run does not: serialize the intended layout mode instead of relying on omitted defaults. Validate the base scene and each affected derived scene; a successful click at an observed wrong position still fails visual acceptance.

For collections and spatial updates, distinguish location-owned state from object-owned state. Preserve object identity, attached data and references when moving or reordering entries. Check that batch updates neither overwrite unread entries nor duplicate or lose objects. Define the lifetime of traversal bookkeeping. Seed randomness after any initialization that resets it, or inject an explicit random provider; record time and random controls actually used.

**Output:** a bounded implementation and a source-linked check. **Gate:** the unit's known variants and boundaries pass, or its row stays partial with the first divergence recorded. Do not hide an unsupported unit behind a no-op function.

## 7. Exercise presentation and input together

Run the ordinary complete scene, not just an isolated model. Deliver mouse/touch/controller input through the viewport; confirm decorative controls do not intercept gameplay and modal controls do intercept it. Test scrolling, clipping, popup layers, coordinate conversion and an action after scene transitions where applicable.

For a natural playthrough, an automation observer may read cells, controls and progress to choose input. It must not set targets, scores, move limits, rewards or result state. Record every actual input and before/after observations, inspect the final dialog, then exercise its ordinary progression route. Label unseeded runs accordingly: a successful level is evidence for that run, not a deterministic source/target comparison or all-level completion.

For effects, observe an intermediate frame as well as the final state. Check callback order, duration, input lock and cancellation/scene exit. A synchronous queue can validate final rules while skipping every visible transition. Retain a failing control where useful; changing a fixed sleep into a bounded completion wait must still assert the required interaction and state.

Complement wall-clock animation checks with controlled advancement of the production tween where supported. Assert intermediate position, scale, rotation or opacity against source timing; record any extra step needed to cross a zero-duration callback boundary. Keep this distinct from rendered-frame comparison. Repeated data updates must not reconstruct and replay an already-earned effect; test idempotence, interrupted selection and scene/reset cleanup. Record any deliberate cancellation behavior that differs from overlapping source actions.

Trace sound requests through their active helper: saved mute settings, per-filename throttling, strict interval boundaries and whether rejected requests update the timestamp. A comment saying an effect was removed does not override a still-active call. For enabled-audio checks, exercise natural completion and interruption, including global audio that outlives the current scene. Stop and release such services before ending a test process; retain abrupt-exit failures and verify the application's ordinary close path separately. A muted mechanism test does not resolve an enabled-player cleanup failure, and dummy-driver playback is not physical audio output.

At scheduler boundaries, label values as absolute clock times or relative durations, including their units and clock origin. A deadline passed to a delay API adds elapsed time again and can make repeated chains grow exponentially while final-state tests still pass. Include a nonzero-clock, multi-cycle check; record logical elapsed time and separately exercise normal wall time before attributing a timeout to a stalled state machine or increasing its limit.

**Output:** actual input result and inspected rendering, with resolution and runtime. **Gate:** isolated logic, composed-scene input, animation and exported-player checks remain separate. A saved PNG is not a visual review.

## 8. Connect state, persistence and services

Trace operation preconditions, state commits, success/failure, retry, duplicate callbacks and save/reload. Preserve timer reset/rounding and source numeric widths; test representative timestamp magnitudes as well as interval edges. Check that retries and duplicate notifications do not commit a state transition twice. Keep defensive changes outside the valid-domain source-parity claim.

Classify each service as connected and tested, connected but untested, unavailable, or mocked. Test unavailable/cancel/failure paths and ensure they do not issue success rewards. Keep the source-facing adapter and registration/configuration instructions even when credentials or devices are missing. A mock callback does not validate a real provider.

**Output:** transaction/lifecycle checks and service matrix. **Gate:** no silent reward, free transaction or missing persistence is accepted as an equivalent service implementation.

## 9. Recheck the source-derived scope

Exercise all provided configuration catalogs and the distinct mechanics they introduce. Include boundary combinations, identity/order tests and representative normal-input routes. State exactly which levels loaded, which actions ran and which levels were completed. Do not infer all-level playability from parsing, initialization, a few moves or a test count.

Bind evidence to current source, target, test scripts, fixtures and runtime versions/hashes. Revalidate affected evidence after edits; do not edit inputs during a purported final run. Reuse unchanged independent results only with their original scope and provenance. [Validation workflows](project-migration.md#recover-and-resume) describes the existing runner for declared trusted checks.

**Output:** evidence for current inputs and an updated ledger. **Gate:** check each original requirement against current evidence, including requirements without implementations. Passing only the implemented subset is not completion.

## 10. Deliver or continue from a precise checkpoint

For each requirement, distinguish implementation (`pending`, `partial`, `implemented`) from the checks actually performed. Record logic, rendering, real input, original comparison and external-service results separately. Words such as EQUIV or VERIFIED do not replace a claim, command, result and scope.

Claim complete only when the requested requirements are implemented and their required checks pass. Otherwise deliver an explicitly incomplete checkpoint with the next executable unit and its acceptance check. A partial result can be useful without being renamed a completed port.

If the host has no persistent goal feature, save the continuation packet and resume the same ledger in the next interaction. Do not make up host limits or reduce the user's objective. A pause/stop request takes priority; preserve unfinished work separately from the verified runnable checkpoint. Commit only the authorized files; push and publication require their own authorization.

**Output:** current result, gaps and continuation packet. **Gate:** another agent can take the next action without guessing what is complete or modifying unrelated work.

<a id="copyable-external-record"></a>

## Copyable migration record

Replace placeholders with inspected facts. `unknown` is preferable to an invented result. This is a human/agent record, not an executable validation-plan schema.

```markdown
# Migration record

## Objective and inputs
Requested outcome: <user requirement, including whole-game scope if requested>
Source/version/revision: <path and evidence>
Target/tool/runtime: <paths, versions, branches and revisions>
External evidence directory: <path>
Original baseline: <command/result or exact missing dependency>
Local changes owned by others: <paths; do not stage or overwrite>

## Source and rendering checks

- Inventory shipped level/configuration values and reachable scenes separately from classes found in source. Keep required behaviors in scope, but distinguish dormant code and missing optional artwork from content actually used by the game. Do not fabricate assets to satisfy an unused class.
- Trace the final active assignments and early returns. A saved-value default can override a configuration default; a bundle-price function can supersede older direct-use constants; a later unlock assignment can override tutorial branches. Comments and disabled branches are not runtime specifications.
- Preserve shared ownership. A multi-cell object may have one counter, one sprite and one completion event even when several tiles refer to it. Test partial progress, the final member and repeated collection, not only one-cell clearing.
- For procedural source graphics, an isolated real-engine renderer can provide a baseline when the whole application cannot yet launch. Keep source rendering code unchanged, identify data-only adapters and input hashes, and retain source notices. This proves only the isolated render path.
- Record framebuffer size, logical size, content scale and actual image size independently. Compare transparent outputs with the same alpha representation. Recompose converted straight-alpha pixels against the same background to check premultiplied readback conversion. Align sampling boundaries before interpreting per-pixel differences; preserve the first mismatch and do not apply fixture alignment offsets globally.
- Label a CPU composite of target PNGs as such. It can check extraction, trimming and rotation against source-engine images, but it is not a target-engine render or whole-scene acceptance.
- Keep mechanism fixtures and audio playback acceptance separate. If a fixture intentionally disables audio, state that choice and test the setting; do not call an intermittent enabled-audio cleanup warning fixed merely because a later run was clean.

## Scope ledger
| ID | Required behavior/presentation | Source entry/data | Implementation | Acceptance check | Evidence and remaining gap |
|---|---|---|---|---|---|
| R01 | <one observable requirement> | <symbol/file> | pending | <input -> expected observation> | unverified |

## Current unit
Requirement: <ledger ID>
Prerequisites and active call chain: <locations>
Field/type/unit/axis/ownership mapping: <facts>
Files changed and intended transition: <bounded implementation>
Checks: <command, exit code, current-input hashes and result path>
Observed divergence: <first mismatch, cause and correction; external only>

## Evidence boundaries
Source-rule harness: <scope/result or not run>
Target composed-scene input: <scope/result or not run>
Rendering and intermediate animation: <reviewed files/scope or not run>
Original runtime comparison: <scope/result or not run>
Export/device/services: <each result, mocks and unavailable dependencies>

## Continuation
Verified runnable checkpoint: <revision and evidence>
Unfinished work: <paths, patch/stash identifier and limitations>
Next requirement and exact source files: <ID and locations>
Next action and acceptance command: <one executable step>
Completion state: incomplete / complete with requirement-by-requirement evidence
```

## Prompt for the next execution unit

```text
Read the migration record and the current working tree first.
Preserve the full requested scope. Select the next unfinished requirement whose
prerequisites are available. Trace its active source behavior, implement it in
the editable Godot target, and run the stated checks plus affected dependencies.
Update that row with actual evidence and the next action. Keep original-runtime,
source-rule, target-input, rendering and service claims separate. Continue other
authorized work if a single dependent check is unavailable. Do not report the
whole migration complete while any required row is incomplete or unverified.
```
