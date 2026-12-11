# Plan and accept a complete game migration

English | [简体中文](migration-playbook.zh-CN.md)

Use this guide when asking an agent to migrate a whole game or continue an incomplete port. The result is a source-derived scope ledger, an editable target and evidence for each requirement. A runnable demonstration is an intermediate result; it does not establish a completed migration.

Install the [migration skill](agent-skill.md) and supply the original project, target path/version and requested outcome. Inspect existing materials before requesting more. When the user has already requested the complete game, retain that scope rather than asking them to select a smaller feature set again.

<a id="workflow-overview"></a>

## Workflow overview

From project analysis to delivery, repeat conversion, adaptation and verification per module, then review the complete migration scope.

```mermaid
flowchart TD
    A[Confirm source project, versions and scope] --> B[Inventory code, scenes and resource dependencies]
    B --> C[Run the original and establish gameplay and visual baselines]
    C --> D[Document the project summary, migration plan and acceptance checklist]
    D --> E[Select a module and convert scenes and assets with tools]
    E --> F[Adapt scripts and gameplay using source code and API mappings]
    F --> G[Run Godot and compare against the original]
    G --> H{Does this module pass?}
    H -- No --> I[Locate and correct differences]
    I --> G
    H -- Yes --> J[Update migration records and clean disposable intermediates]
    J --> K{Is the full migration scope covered?}
    K -- No --> E
    K -- Yes --> L[Run complete-flow regression checks and deliver]
```

| Stage | Work and outputs |
|---|---|
| **Project analysis** | Confirm source/target versions; inventory entry points, scenes, resources, gameplay systems, persistence and platform services, retaining source locations and dependencies. |
| **Source baseline** | Run the original and record inputs, states, key frames and timing for comparison. If it cannot run yet, record the gap and continue independently verifiable work. |
| **Migration plan** | Produce a project summary and necessary technical notes: module boundaries, API mappings, available tools, required adapters and per-item acceptance checks. Update the documentation as implementation progresses. |
| **Module migration** | Generate editable Godot scenes and resources with tools; have the agent connect logic and adapt uncovered behavior, preserving source mappings and diagnostics. |
| **Comparison and correction** | Interact with the target game and compare states, timing, lifetime and rendering. Fix migration differences; retain and record source-existing issues for the user to decide whether to change separately. |
| **Regression and delivery** | Review the original scope, test complete flows and required exports, and deliver the editable project, results, remaining differences and reproduction instructions. Clean drafts after required outputs are in place and dependencies removed. |

Each iteration turns shared findings into reusable tool improvements, API rules, runtime adapters or regression checks. Keep game-specific records in a separate migration workspace. Without a runnable source baseline, visual and runtime parity remain unverified; source checks alone do not establish them.

## Keep a durable task workspace

For a new task, default to a sibling of the Godot target named `<target-name>-migration`, outside the tool, source and target projects. Reuse an existing matching workspace and handoff. If the default sibling is inside another protected project, select an external writable directory and record the resolved path. Do not use the tool checkout as a task workspace merely because it is the current directory.

```text
<parent>/
  <target-name>/             editable Godot delivery
  <target-name>-migration/
    session/                migration-state.json, NEXT.md, findings.md
    evidence/               retained reports, captures and input records
    scratch/                disposable hosts and build intermediates
```

Progress, unresolved findings and supporting evidence are durable task data, not cache. Put reusable SDK/dependency downloads in the tools' external caches. Clean only owned disposable intermediates; preserve the handoff and evidence supporting current results. Keep one fixed set of directories across attempts.

Record absolute workspace, session, evidence and scratch paths in `NEXT.md` before tool execution, use explicit output paths, and include the session path in each handoff. Existing records remain in place unless relocation is requested. A migration workspace can contain the target and these directories as siblings; records do not belong inside the Godot resource tree, original source or the tool repository's `docs/feedback/` or agent memory. Local findings become product changes only through separately authorized, sanitized contributions. The installed [execution loop](../skills/anything-to-godot/references/execution-loop.md#choose-the-task-workspace) carries the same layout for agents.

## Assign the three responsibilities

| Module | Responsibility | Boundary |
|---|---|---|
| Tools | Inspect source and perform supported deterministic asset/data operations | Successful output does not validate gameplay |
| API mappings | Explain version-scoped source semantics and Godot implementations | A documented recipe is not automatically implemented or runtime-verified |
| Agent | Trace original behavior, adapt uncovered code, integrate and verify the result | A plausible implementation or a green subset is not whole-game acceptance |

An engine reporting no gameplay converter still permits source-guided agent work. It must not be presented as automatic code translation. A persistent goal feature can assist continuity; the migration record also supports hosts that execute one interaction at a time.

## Execute and check one unit at a time

The installed skill includes a [numbered execution checklist and copyable record](../skills/anything-to-godot/references/migration-steps.md). It defines the detailed outputs and gates. The order is:

| Step | Required result |
|---|---|
| 1. Preserve scope | Record the requested outcome, paths, versions and existing local work |
| 2. Inventory the source | List routes, mechanics, data variants, presentation and services independently of the current port |
| 3. Establish the baseline | Run the original where possible; otherwise declare the unavailable comparison and the bounded source evidence |
| 4. Trace the next unit | Read active code, callers, enums, lifecycle and assets before implementing |
| 5. Validate assets | Check decoding, geometry, alpha, pivots, references and rendered samples |
| 6. Implement | Preserve source behavior in editable scenes/resources and bounded code |
| 7. Exercise the complete scene | Deliver actual input and inspect intermediate effects as well as final state |
| 8. Connect state and services | Check state commits, saves, callbacks and unavailable-provider behavior |
| 9. Recheck full scope | Match every original requirement to current evidence; account for all configuration variants |
| 10. Deliver or continue | State incomplete requirements and the next executable action, or prove completion requirement by requirement |

Implementation can advance across independent units when one comparison is unavailable. A failed gate leaves that unit partial; it does not authorize dropping the requirement or substituting a no-op. A missing original runtime prevents a runtime-parity claim, while source tracing and bounded rule checks can still progress.

## Read the evidence precisely

Keep implementation status separate from verification. Each requirement needs its source location, intended observation, current implementation state, command/result and remaining gaps. Do not use EQUIV or VERIFIED as a substitute for these facts.

| Evidence | Supports | Does not establish |
|---|---|---|
| Import/startup succeeds | The tested target loads | Correct gameplay or presentation |
| Every level initializes | The supplied data can initialize | Every mechanic is implemented or every level is winnable |
| Extracted-source harness | The selected source rules match within its input domain and declared shims | The original application ran, or visuals/services match |
| Composed-scene input and inspected rendering | The specified route/input and observed presentation work in that runtime | Unobserved routes, exported devices or original parity |
| Matched original/target runtime captures | The stated observations agree within explicit tolerances | Requirements outside that comparison |
| Mocked service | The adapter's controlled callback behavior | Real ads, purchases, rankings or devices |

Use the existing [validation workflow runner](validation-workflows.md) for trusted repeated checks where useful. Its successful report means the declared checks passed, not that omitted requirements are complete. Preserve current-input hashes and rerun affected checks after changes.

## Request an execution step

Give the agent the migration record and ask it to read the current tree, select the next unfinished requirement, trace the source, implement, verify and update the same ledger. The installed checklist includes a continuation prompt. Keep complete-game scope intact even if a host needs multiple interactions.

Require a checkpoint to name the verified runnable revision, unfinished files or patch, exact next source entry and acceptance check. Respect pause requests and preserve unfinished changes separately. Commit and push are separate actions governed by the user's repository rules.

Before accepting a completed port, inspect all originally required rows, including presentation and services. Any required row that is partial or lacks its necessary evidence keeps the overall result incomplete. An explicitly authorized exception must state what was excluded; an agent must not invent that exception.
