# Resumable migration execution

Read this before implementing a game or executable subsystem. It applies with or without a host Goal mode. Keep decisions and evidence on disk; do not depend on the chat retaining the plan. Command/API details remain in the repository and the other skill references.

## Choose the task workspace

Reuse the workspace and session named by the user or an existing matching handoff. For a new task with no workspace specified, use a sibling of the target named `<target-name>-migration`, provided it is outside the source project, target project and anything-to-godot checkout. If that sibling would still be inside a protected project, choose a nearby external writable directory and record its absolute path. Do not write records relative to the current working directory merely because the agent started in the tool checkout.

Use one fixed layout per task:

```text
<target-name>-migration/
  session/       migration-state.json, NEXT.md, findings.md
  evidence/      retained reports, captures and input records
  scratch/       disposable generated hosts and build intermediates
```

The existing target stays at its supplied path. SDKs and reusable dependency downloads belong in their configured external tool caches; neither cache nor scratch owns the only copy of a handoff or evidence supporting a current claim. Clean only owned disposable intermediates. Reuse the same directories rather than accumulating attempt folders.

Save the resolved workspace, session, evidence and scratch paths in `NEXT.md` before running tools, and report the session path in handoffs. Point tool output arguments explicitly at those locations. Keep existing records in place unless relocation is requested; never move a user's source or target to enforce this layout. A user-specified parent migration workspace may contain both the target and these sibling directories, but do not put records inside the Godot resource tree or original source tree.

Tool errors and knowledge gaps go to the session's finding record, not the tool checkout's `docs/feedback/`, an agent memory directory, or a new product issue file. Preparing a sanitized contribution is separate from recording a local observation; an external migration alone does not authorize editing or publishing to the tool repository.

## Start or resume

### Clean completed units

Apply the selected repository's `docs/workspace-cleanup.md` after each unit passes and before handoff. Confirm required changes are installed and no current scene, script, build, regression or next step depends on the draft. Retain only minimal current reports, inputs and maintained fixtures; delete owned superseded drafts, temporary copies and caches before another attempt. Do not archive reproducible drafts by default. Protect original source, editable targets, user changes and shared dependencies. Verify exact resolved deletion paths and unchanged inventory; record actual deletion and reclaimed bytes, or an explicit failure. A refusal must not be bypassed. Each retained draft needs an active dependency or unresolved task and a cleanup trigger. Do not mark cleanup complete merely because it was planned.

1. Locate the external session directory from the user's request or the existing handoff. For a bare “continue,” check the known workspace/output parent and its session directory for `NEXT.md` and `migration-state.json`; match their source, target and request before reuse. Ask which session only if ownership remains ambiguous; do not scan unrelated drives or projects. Read `NEXT.md`, then the state. Do not create a second plan when one already owns this port.
2. If there is no session, create it using the task workspace layout above, outside the original, target and tool projects. Record the user's scope, source/target paths, versions, organization choice and accepted differences. Copy the state shape below and replace the example paths and tasks with actual values. Keep source projects read-only.
3. Run `python /path/to/skill/scripts/migration_state.py /work/session/migration-state.json`. Review stale/missing evidence and ready tasks. Restore the active task, not the entire conversation or all engine manuals.
4. If the supplied source, target or requested scope changed, amend the existing plan. Re-stamp inputs only after redoing the affected work; updating hashes alone must not make an old result current. Add omitted source routes instead of silently narrowing the goal.

## Plan before adapting gameplay

### Check the original before correcting an apparent problem

Faithful translation is the default. For each reported anomaly, inspect the pinned original function, effective scene/prefab settings and input bindings first. When the original is runnable, replay the same inputs in it and retain both observations. Do not treat an unfamiliar rule, unusual visual effect or inconvenient control as a migration bug.

Classify the finding as `source-existing`, `migration-regression` or `unconfirmed`. Record source version and file/function references, reproduction inputs, original and target observations, evidence limits and the proposed action in the external session findings. A source-code conclusion is not an observed original-runtime result; if the original cannot run, state that limit explicitly.

- `source-existing`: preserve the behavior. Record its effect and any optional correction separately; change it only after an explicit user decision covering that change. Do not silently improve rules, controls, balance or presentation.
- `migration-regression`: correct the translation and repeat the same source/target comparison. Check engine update cadence and defaults before changing gameplay constants.
- `unconfirmed`: retain the behavior and the open finding; gather evidence instead of guessing a fix. Report this uncertainty at acceptance.

A source issue is not automatically a migration failure, and fixing a migration regression does not authorize fixing the original. Acceptance must state which source behaviors were preserved, which user-approved differences exist, and which anomalies remain unconfirmed.

Inspect entry points, scenes, callbacks, state and resource references. Write a route/feature inventory from actual source: startup, controls, rules, outcomes, save/reload, restart and relevant dependencies. Include branches that are inconvenient to implement. Missing assets remain missing; do not invent their layout or replace the game with a similar genre.

Break the route into tasks small enough to finish with available context: one owner/lifecycle, one input-to-state transition, one asset family or one integration check. Each task names source symbols/files, target files, dependencies, an action and a concrete check. “Port all scripts” and “make it playable” are too large. Include environment preparation and original-runtime capture as tasks; follow [source runtime preparation](source-runtime.md) when source engine code or binaries were not supplied.

Use task kinds `prepare`, `inspect`, `source`, `port`, `compare`, `export`. For a whole game, include original-game baseline, gameplay implementation, comparisons and a clean exported-game run. A runnable Godot approximation is not completion. A unit request can use an isolated original-code oracle and target unit check; label their scope explicitly.

Do not make every implementation task depend on a blocked original app. Reversible work on known source semantics can continue, while its source comparison remains pending. An unsupported tool feature does not remove that feature from the plan. Reserve only explicitly simulated external services; core gameplay cannot become a no-op.

Split a composite validation task when its children require different evidence: controlled source frames, image comparison, physical input, application lifecycle, exported-player behavior and cleanup are separate checks. Preserve every original requirement in the same ledger. Dependencies must name the artifacts actually required by a check; unrelated lifecycle/device/cleanup work must not prevent comparison of already-collected valid frames. An incomplete aggregate does not make its verified child evidence disappear, and completing a child does not complete the aggregate. Record accepted visual residuals separately from exact comparison results.

## Execute one ready task

Use a maintained complete task runner where available instead of reconstructing each engine command. For Windows exported-player pixels, use the managed `validate_player.py check` task or the manual prepare/run/inspect flow described in the tools reference. Within the authorized task, continue successful internal stages without asking after each command. A temporary "one probe then stop" diagnostic gate ends when its stated purpose is satisfied or the user explicitly resumes normal validation; do not silently carry it into every later task. Explicit user restrictions and security denials remain binding. When manual execution is needed, hand off one fixed task package and inspect its receipts afterward, keeping the same acceptance scope and ledger.

1. Select one ready task; mark it `doing` and save before substantive edits. Read its original body, declarations/callers, selected rules and required assets. Record short decisions and source references, not a transcript of private reasoning.
2. Identify the behavior contract: inputs, state transitions, units/order/defaults and observable result. Resolve uncertainty through official versioned definitions or a small original-runtime probe. Do not infer gameplay from screenshots, names or an existing target implementation.
3. Implement the smallest responsible unit. Preserve source quirks unless a change was requested. Reuse asset tools and adapters within their scope. Keep the source-to-target coverage inventory current, including omissions and deliberate differences.
4. Before invoking an engine, application or build/import helper, apply the [non-displaying execution gate](../SKILL.md#non-displaying-execution-gate); save the verified launch path or the pending check in the session. Run the task's actual check only through that path. Preserve command, exit code, fresh output, input hashes and evidence scope. Compare independently collected source and target results; never manufacture source observations from the port or hard-code the expected snapshots into it. Replay inputs must remain independent of target state; any parity-critical numeric adapter must also run in the delivered game.
5. Diagnose the first meaningful divergence. Check engine defaults, units, coordinate system, update phase, settings and ownership before compensating output. A failure needs a changed hypothesis or new evidence, not another identical retry. Block only dependent work when a prerequisite is genuinely missing.
6. Save the task result and evidence. Retain tool problems and reusable knowledge gaps using [the finding procedure](project-migration.md#retain-tool-problems-and-knowledge-gaps), linking open IDs from `NEXT.md`. Update the handoff and run the state checker again. Continue another bounded task if the host has time/context. Otherwise return a resumable handoff; do not call the whole migration complete.

For evidence fingerprints, run `python /path/to/skill/scripts/migration_state.py --stamp /absolute/file ...` and copy the emitted references. Do not invent hashes. The helper is read-only and performs no engine downloads, execution, comparison or model calls. It checks the declared ledger and evidence; it cannot prove that a model followed the procedure.

## Durable state

Keep one state file. Paths may be absolute, or evidence/input paths may be relative to the state directory. `source_root` and `target_root` are absolute and distinct. `inputs` fingerprint the relevant original files, engine/tool definitions and target files on which a result depends. `evidence` fingerprint the actual reports/logs, not merely generated game files.

```json
{
  "schema_version": 1,
  "request": "Migrate the original game, including its documented routes",
  "scope": "game",
  "source_root": "/work/source",
  "target_root": "/work/port",
  "source_engine": "engine and exact version evidence",
  "godot_version": "selected installed version",
  "constraints": ["Preserve source behavior; record agreed simulation differences"],
  "tasks": [
    {"id":"inventory","kind":"inspect","goal":"Trace entry and all player routes","status":"todo","depends_on":[],"inputs":[],"evidence":[],"next_action":"Read original entry points and produce the route inventory"},
    {"id":"source-route","kind":"source","goal":"Capture the original startup-to-restart route","status":"todo","depends_on":["inventory"],"inputs":[],"evidence":[],"next_action":"Prepare the matching source runtime and capture the original route"},
    {"id":"startup","kind":"port","goal":"Adapt original startup and resource ownership","status":"todo","depends_on":["inventory"],"inputs":[],"evidence":[],"next_action":"Read startup bodies and adapt their state and resource references"},
    {"id":"compare-startup","kind":"compare","goal":"Compare independent startup observations","status":"todo","depends_on":["source-route","startup"],"inputs":[],"evidence":[],"next_action":"Replay the same inputs and compare the original and target reports"},
    {"id":"export","kind":"export","goal":"Run the full declared route in a clean export","status":"todo","depends_on":["compare-startup"],"inputs":[],"evidence":[],"next_action":"After all gameplay tasks are added and checked, export and replay the complete route"}
  ]
}
```

This is a starting shape, not a five-task whole-game plan. Expand gameplay and integration tasks from the inventory, and update export dependencies to include them. Status is `todo`, `doing`, `blocked`, `done` or `stale`. Blocked tasks retain a specific missing prerequisite and actionable `next_action`.

Task `coverage` defaults to the session scope. Within a game plan, set `coverage: "unit"` for isolated implementation/oracle checks; those tasks can finish while the original app is blocked. Retain game-coverage inspect, source, port/integration, compare and export tasks for final acceptance. Finishing all isolated units is not whole-game completion.

A file reference is `{"path":"/work/source/Game.cpp","sha256":"actual SHA-256"}`. An evidence reference adds `kind`, for example `source-run`, `target-run`, `comparison`, `exported-run`, `environment` or `inspection`. Run evidence includes its actual `command`, integer `exit_code: 0` and `coverage: "game"` or `"unit"`. Comparison evidence is a JSON report with `passed: true`; preserve failures instead of editing that flag. A `done` task needs current inputs and the evidence kinds required by its kind. A comparison needs source-run, target-run and comparison artifacts; the two run artifacts must have distinct paths. Game-level completion cannot use unit-only run evidence.

## Reuse builds and bound retained artifacts

For routine migration iterations, reuse an owned build directory for the same project, platform, architecture, configuration and toolchain. Prefer incremental builds over fresh numbered copies. Reserve clean builds for first-import, packaging, isolated-installation or cache checks. Reuse owned export paths without overwriting manual work or evidence supporting current claims. If a helper requires new output, review and clean the superseded disposable output before reusing that path; never add attempt directories indefinitely or reinterpret a failed task as passed. Retain only current baselines, minimal failure evidence and explicitly requested rollback artifacts. Reuse shared versioned SDK/dependency caches. Apply the full build and retention policy in `docs/workspace-cleanup.md`; not every helper supports in-place updates.

## Save a useful handoff

Overwrite one short `NEXT.md` after every task and before ending a turn:

- User goal, source/target/session paths and versions.
- Completed task IDs and checks actually run; distinguish generated, started, compared and exported.
- Current task, changed files and any failed or unavailable checks.
- Exactly what to read/run next, with a concrete task ID and command when known.
- Blockers needing the user, and independent tasks still available.

Report progress as completed/remaining tasks and the next action, not an invented completion percentage. “Continue” means resume this state and proceed within the authorized scope. A host that ends a turn cannot keep executing by virtue of this skill; it needs another user/host invocation. Do not promise background execution, create a paid model loop or require a proprietary Goal feature.

## Completion gate

Before claiming the requested migration complete, run `python /path/to/skill/scripts/migration_state.py /work/session/migration-state.json --require-complete`. Review the route inventory against source again: no omitted gameplay or unexplained placeholders; imports, normal input, state/outcomes, restart/save where present and requested exports have evidence. The checker validates the declared plan, not its completeness against the game. Before marking the last task done, reconcile every original requirement, open finding and handoff next action with the plan. Add missing required checks as tasks; a ledger with all existing tasks done cannot make an omitted check optional. A user-approved scope reduction remains a separate explicit decision with the outstanding original checks listed. Never infer acceptance from silence or an earlier, superseded decision.

Match acceptance to the project. Logic errors, units, collision filters, missing callbacks and changed win/loss outcomes are not simulation noise. For particles and unstable physics, preserve semantics and player-relevant outcomes; use declared bounds or repeated-run distributions rather than demanding identical pixels/trajectories. Record small accepted presentation differences separately from exact diagnostic failures. Do not waive an unexplained gameplay change, and do not keep polishing insignificant residual pixels after the user accepts them.

Deliver editable output, declared coverage, accepted differences and remaining checks. If an original runtime or required route is still unavailable, deliver partial work with the next action rather than a fitted replacement labeled complete.
