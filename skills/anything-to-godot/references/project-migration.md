# Source-project migration

Use this procedure for a game, subsystem or playable slice, including when no dedicated converter covers its engine. Command contracts remain in [tools.md](tools.md); API semantics remain in the selected repository's `docs/migration/`. Read [asset conversion](assets.md) only for asset work and [execution and correction](workflow.md) for runtime checks or draft corrections.

Start with the [resumable execution loop](execution-loop.md). Its external state, task gates and handoff own progress across turns; this procedure supplies source-to-target implementation guidance. Missing original prerequisites follow [source runtime preparation](source-runtime.md), not a silent downgrade to a target-only approximation.

## Establish the requested scope

For a whole-game request or an inherited rough port, follow [step-by-step migration execution](migration-steps.md). Inventory the full source-derived scope before choosing an implementation order. A runnable slice is a milestone within that scope, not permission to replace it with a smaller deliverable. Keep unfinished gameplay, presentation and services visible in the external requirement ledger.

Inspect the supplied project before requesting additional context. Identify engine/version evidence, entry scenes or classes, gameplay scripts, resource roots and external dependencies. Record an unknown version as unknown. Locate the tool repository, target Godot executable/version, independent output and external evidence directory. Use the requested source-oriented or Godot-native organization; ask only when that choice materially affects the result and the request leaves it open.

Choose a player-visible route present in the source: startup, entry to play, one meaningful action, a progression/failure outcome and restart where available. A subsystem request may use a smaller equivalent contract. List the input, observable state/events and presentation to preserve, plus required assets and dependencies. Inspect what the source actually does, including apparent bugs; do not silently redesign it.

Prepare and run the original proactively within the authorized scope. Record how to reproduce the route, viewport, input timing and random/time controls. If a required prerequisite remains unavailable after local and official acquisition checks, continue independent source-based adaptation and label runtime parity pending; do not replace missing observations with invented expected behavior.

Trace state changes and service effects through active callers: operation preconditions, commit points, success/failure, retry, timer updates and callbacks. Preserve transaction timing, countdown rounding and timer-reset behavior, not just displayed state. Check rejected operations, duplicate completion and save/reload. An unavailable provider must not return synthetic success or commit a success transition. A commented calculation in one caller does not establish the behavior of other active paths.

An extracted-source oracle can validate a bounded pure rule when the original application cannot run. Compile the actual selected functions and record the source hash, extraction, storage/clock/notification shims and fixture hash. Match the source ABI: for example, iOS LP64 and Windows LLP64 give `unsigned long` different widths. Record any type normalization and test real timestamp magnitudes as well as interval boundaries. Label invalid-input safeguards separately from valid-domain source parity; this oracle does not prove rendering, SDK integration or original application behavior.

## Select context and implementation

Read the current capability output once per tool version or when a command fails unexpectedly. Search local knowledge by source engine, version, subsystem and symbol. Fetch the relevant body, declarations, callers, state, lifecycle and referenced assets; expand when an unresolved dependency requires it. Do not load every engine guide or full inspection report by default.

For a missing or uncertain rule, consult official versioned definitions or source on both sides. Write down units, axes/origin, update order, ownership and relevant defaults before implementing. A document-derived proposal remains runtime-unverified. Prefer the selected Godot version's native capability, then a bounded adapter or compatible library. An uncovered converter feature does not establish a missing Godot feature.

For source data, map each used field to its active reader, value domain and enum/cast before translating it. Similar names do not establish similar semantics: a grid of directional states is not a grid of special-item types. Carry source enum identities through gameplay, UI symbols and counters rather than inventing separate numeric mappings. Test all provided data catalogs and non-symmetric screen/grid round trips. For stepwise repair, distinguish per-tick visited sets from lifetime state; a set retained across ticks can silently suppress later updates. Exercise the actual input path after changing coordinate conventions.

Choose separately for each migration unit:

| Unit | Action |
|---|---|
| Supported serialized asset | Use its documented converter and inspect mappings/diagnostics |
| Existing reusable runtime adapter | Check versions, preconditions and behavior scope before reuse |
| Gameplay or unsupported component | Adapt original source using relevant mappings and explicit dependencies |
| External service | Classify gameplay impact and use an explicit interface/mock where appropriate |

A missing converter is a routing decision, not a reason to stop authorized agent work. A failed tool does not authorize stripping unsupported source, bypassing hashes or inventing no-op gameplay. Stop only the dependent unit when essential facts, access or capabilities are missing; continue independent units.

## Implement and check incrementally

Establish entry and resource loading, then one playable route. Connect input, game-loop timing, state changes, scene/object lifetime and asset instances. Check boundaries where the source relies on object identity, pooling, callbacks, accumulated time or numeric precision. Preserve source-to-target identity separately when node names can change.

For collection and spatial updates, distinguish location-owned state from object-owned state. Preserve object identity and attached data through moves and reordering. Use distinct synthetic IDs to detect overwritten, duplicated or lost objects and broken references. A synchronous event-queue simulation can check final state while hiding missing transitions: also exercise the ordinary input route on the real timeline, observe an intermediate state and verify input gating until the operation completes. Keep source-rule harnesses distinct from full source-application runs, and record any inert rendering or service shims.

Use the asset checklist for scene/prefab references and particle properties. Keep tool output/provenance distinguishable from subsequent edits without requiring every agent-written line to pass through a draft tool. Preserve manual target edits. Re-run changed units and their dependent checks rather than regenerating the whole project by default.

Treat these as separate evidence:

1. Generated or written files.
2. Target import, parse and startup.
3. State/event and timing comparison with the original.
4. Same-resolution rendered comparison.
5. Actual input routes in the clean exported build.

Follow `docs/testing.md` for headless logic and verified non-displaying image checks. Controlled state injection does not validate input delivery; imported assets do not validate scripts. Resolve logic mismatches. Record small residual visual differences only after the underlying semantics/settings have been checked. Mark unavailable checks and device/platform gaps explicitly.

## Recover and resume

For repeated executable checks, read `docs/validation-workflows.md` and spec 0043. Use `scripts/run_validation_plan.py` with a trusted external plan, declared source/tool/runtime inputs, fixed owned output and JSON acceptance checks. Add independent source collection, target collection, comparison, failing controls and ordinary gameplay smoke as separate stages. After correcting a failure, `--resume` can reuse matching successful stages; it cannot resume model reasoning or certify unobserved behavior. Record which stages actually ran and which reused evidence. Keep the agent's migration handoff separate from machine checkpoints.

Before retrying, classify the failure: input/version, converter coverage, dependency/environment, target parse/import, or behavior mismatch. Inspect the diagnostic and first meaningful divergence. Change the relevant assumption, input selection or responsible implementation; repeat only with new evidence. Retain a blocked unit's missing input and next action, and continue useful independent work.

Keep one concise migration record in the external output/evidence directory, using an existing report where suitable. No new file is needed for every method. Include:

- Source revision or selected-file hashes, engine version evidence and target/tool versions.
- Current route/scope, organization choice and output paths.
- Source-to-target mappings, applied rule IDs and converter/agent responsibilities.
- Unresolved items with gameplay impact, fallback, evidence and next action.
- Checks with exact commands, exit codes, result files, comparison scope and tolerances; distinguish not run from failed.
- Last completed unit and next useful step.

Use the execution loop's state file for task progress and keep this mapping/evidence record linked from it; never overwrite a tool-owned report with the session schema. The bundled state checker audits declared artifacts and dependencies, not model reasoning or real engine execution. On resume, check source, target, tool/configuration and relevant rule changes before reusing a result. Changed evidence becomes stale for its affected claims; unchanged independent checks need not be rerun.

Deliver editable output and a concise account of what works, what differs and what remains unverified. Promote reusable findings into canonical rules only when maintaining the tool repository is authorized. Keep project chronology, probes and raw evidence external.

## Retain tool problems and knowledge gaps

When a tool error, missing/contradictory mapping or potentially reusable correction is discovered, update a single `findings.md` in the external session directory before ending the task. Use the existing migration record instead when it already holds these fields; do not create a file per incident. Link it from `NEXT.md`. Search existing local findings and repository rules before adding another entry; reuse a stable ID when the same problem recurs.

Classify the observation, keeping an uncertain cause explicitly unknown:

| Kind | Meaning and possible contribution |
|---|---|
| Tool defect | Documented supported input produces an incorrect result or tool failure; prepare `.github/ISSUE_TEMPLATE/bug_report.md` |
| Coverage gap | Converter, adapter or workflow does not cover the required behavior; prepare `migration_problem.md`, without calling documented unsupported behavior a regression |
| Knowledge gap/correction | Missing, ambiguous or contradicted versioned mapping; prepare `migration_rule.md` |
| Project/environment finding | Missing assets, local configuration or a game-specific workaround; keep local unless a reusable tool or documentation issue is established |

For each ID, retain the affected task/route, tool and engine versions/hashes, mapping IDs, minimal trigger, expected/actual result, exact commands and evidence paths. Separate official definitions, document-derived proposals and runtime observations. Include gameplay impact, workaround and its limits, checks run/not run, current status and next action. For unresolved causes, record a hypothesis as a hypothesis rather than inventing a final rule. Suggested statuses are `open`, `workaround`, `fixed-locally` and `ready-for-review`; these are local finding states, not API verification states.

A local workaround or fix does not close the upstream gap automatically. Keep the original failure and link corrected evidence; mark affected task results stale when their inputs or rules change. Block only dependent work. In the final handoff, name outstanding finding IDs, their impact and the record location so they survive the conversation.

Use `docs/migration-contributions.md` when preparing a shareable issue/PR draft. Remove secrets, private paths and unauthorized source/assets; summarize evidence instead of copying chats or raw tool dumps. Local capture does not authorize publishing an issue, sending messages, modifying the tool checkout or promoting a project workaround into a canonical rule. Make those changes only within the user's requested scope. This procedure is agent guidance, not automatic telemetry, issue submission or defect detection.

For application identity and packaging, follow `docs/migration/application-icons.md`: inspect source platform icon references, configure the project and export overrides, run the read-only icon check, and verify the exported OS icon separately. Scene sprites and plugin sample images are not application identity.
