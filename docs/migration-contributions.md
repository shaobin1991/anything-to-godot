# Contributing migration findings

English | [简体中文](migration-contributions.zh-CN.md)

Use a [migration problem](../.github/ISSUE_TEMPLATE/migration_problem.md) to report a reproducible gap, or a [rule proposal](../.github/ISSUE_TEMPLATE/migration_rule.md) to contribute a reusable definition, mapping or validation result. Use a PR when a concrete documentation, adapter or test change is ready. Humans and agents use the same evidence requirements; agent involvement is optional.

## Contribution content

Turn porting work into reusable methods: identify which step applies across projects, document its source semantics and version limits, and extract repeated deterministic work into a bounded tool or adapter with diagnostics and regression checks. Keep game-specific values and workarounds in case reports. An engine's playable references and its reusable methods/tools are separate deliverables; neither implies general gameplay conversion.

Identify source engine/revision, target Godot version, language, platform, renderer, physics backend and relevant settings. Locate the source subsystem/class/member and existing mapping ID before proposing a new entry. Use the [rule template](migration/RULE_TEMPLATE.md) for new mappings and [foundation navigation](migration/foundations.md) for basic subsystems.

Review applicable [cross-cutting concerns](migration/cross-cutting.md), especially asynchronous ownership, lifecycle and export behavior. Include the ones affected by the change; a small fix does not require testing unrelated systems.

Separate three kinds of evidence:

- `official-definition`: link the versioned source and target definitions; label official-source fallbacks and ambiguous definitions.
- `document-derived`: explain the mapping inference, preconditions, units, lifecycle and dependent rules. This is eligible for a documentation-only PR with runtime state `unverified`.
- `runtime-observed`: give the minimal input, source/target commands, versions/settings, expected and actual observations, result and dated or versioned evidence. State the tested subset and remaining gaps.

These are bases for individual claims, not a confidence score or replacements for the [verification states](migration/README.md#api-reference-and-verification-contract). An implemented adapter can still be unverified; one passing case cannot validate every property or backend.

<a id="validate-and-generalize-findings"></a>

## Turn migration findings into reusable capabilities

Project guidelines help contributors turn migration experience into reproducible, reviewable shared capabilities. Check existing rules and tools first; extend or correct the same entry rather than creating a separate implementation for every game.

### API mappings: definitions, minimal checks, game integration

1. Pin source/target versions, check both official definitions, and record the mapping, semantic differences and hypotheses to verify.
2. Isolate each hypothesis in a minimal example and observe corresponding behavior in the source engine and Godot. Check relevant boundaries, units, timing or ownership. Correct the mapping or adapter before game integration.
3. Verify it within an actual game's call chains, scenes and resources, checking lifetime, interactions and presentation and regressing affected flows. A passing minimal example does not replace game integration checks.
4. Link conclusions, version scope, minimal regressions and game verification scope to the same rule. Keep incomplete integration or missing source environments explicit; do not expand scoped results into general compatibility.

Definitions or documentation-derived proposals are also welcome: retain `unverified` and identify the next check. Contributors need not finish an entire game first. Game evidence supports its specific integration scope, not every use of that API.

### Tools: make fixed steps executable

Fix the cause in the module responsible for the behavior. Handle one-time cleanup in the affected workspace without adding commands, settings or mandatory checks for other users.

When a task recurs across projects and has stable steps and clear inputs and outputs, extend an existing tool first. Add a command only when users need to run the task independently and it does not fit an existing command.

Document supported versions, unsupported inputs, source mappings, failure diagnostics, output ownership and cleanup between runs. Include a minimal synthetic regression test and verify the tool in an actual migration. Leave decisions that require judgment to the agent.

Update tool fixes, API mappings, adapters and guidance together when their behavior is affected. Maintainers review contributions before incorporating them into shared capabilities. Contributions can progress incrementally; each need not introduce all these elements at once.

## Capture findings during a port

Keep one `findings.md` in the migration session, or use the existing migration record if it already contains the same information. Link it from the session handoff. Assign stable finding IDs and update recurring observations rather than creating another file each time. Raw evidence and project history remain outside the product repository.

Distinguish tool defects in documented supported behavior, documented coverage gaps, missing/incorrect knowledge and project/environment issues. An uncovered feature is not automatically a tool regression, and an unknown cause can remain unknown. Record affected tasks/routes, tool/engine versions and hashes, mapping IDs, minimal trigger, expected/actual behavior, commands, evidence, impact, workaround limits, checks not run, status and next action. Separate definitions, proposals and observed results using the evidence categories above.

Link corrected evidence while preserving the original failure. A workaround does not resolve an upstream defect or verify a general rule. Mention unresolved IDs and their gameplay impact in the final handoff. The [skill procedure](../skills/anything-to-godot/references/project-migration.md#retain-tool-problems-and-knowledge-gaps) supplies the agent's capture and routing steps; the state checker does not automatically discover or classify findings.

Local capture does not publish anything. When a contribution is requested, prepare a sanitized draft using the [tool bug](../.github/ISSUE_TEMPLATE/bug_report.md), [migration problem](../.github/ISSUE_TEMPLATE/migration_problem.md) or [rule proposal](../.github/ISSUE_TEMPLATE/migration_rule.md) template. Submit it only within the user's authorized scope. Knowledge-only proposals may remain runtime-unverified.

## Agent finding summary

Submit a concise technical summary that a maintainer can review without the original conversation:

1. Trigger and symptom, reduced to a minimal reproducible case.
2. Official definitions and the specific assumption or configuration that failed.
3. Final conversion rule or fix, its scope and any meaningful alternative rejected by evidence.
4. Checks actually run and their outcomes; list planned checks separately.
5. Reusable mapping IDs, dependent claims needing revalidation and unresolved behavior.

Do not submit full chats, internal reasoning transcripts or tool-call dumps. Keep temporary projects, raw captures and run logs outside the product tree; link a stable, sanitized evidence attachment where needed and summarize the relevant values in the contribution. Maintainable, small synthetic regression fixtures can be included with a clear expected result. A game-specific workaround belongs in its implementation record until there is evidence for a broader rule.

Provide only content you may share. Check source code, assets and fonts separately; identify fixed origins, licenses and required notices for reused material. Remove credentials, player data and private paths. A public reference link is preferable to copying manuals or engine implementations.

## Maintainer review

Review the official definitions and version match first, then the derivation and minimal counterexample. Check existing rules and dependencies before creating another table. For executable changes, inspect ownership, unsupported behavior, a relevant regression case and source/target comparison. For document-only changes, require an accurate scope and explicit missing validation rather than invented test results.

Accept verification upgrades only for named claims with reproducible evidence. Mark affected results `stale` when their assumptions change; preserve older results with their original scope. Broader claims need broader evidence. Merge review remains a maintainer action; submitting an agent summary does not automatically validate or merge a contribution.

## Onboarding an engine or framework

1. Choose a fixed source version and a small open-source project, preferably an official tutorial. Check code, assets and dependencies separately; keep full source games and generated projects outside this repository.
2. Read official definitions before deriving rules: entry and loop, coordinates and units, transforms, input, resource lifetime, rendering and relevant subsystem behavior. Record official links and distinguish documentation-derived rules from runtime-verified rules.
3. Verify uncertain semantics with small examples. Prefer Godot's existing capabilities, checking units and settings before considering library translation. Identify replacements, adapters and uncovered features explicitly.
4. Implement a narrow inspection or draft unit with source mappings, diagnostics and minimal synthetic regressions. Expose source-oriented and Godot-native migration choices where applicable.
5. Complete a playable vertical slice covering startup, input, gameplay state and restart, plus failure/progression where present. Compare source and target logic and presentation at the same resolution. Fix migration-introduced differences; preserve and record source-existing issues by default, and investigate uncertain behavior against the source.
6. Publish the version boundary, evidence and reproduction steps. A static scene draft, successful import or mocked SDK callback alone does not establish a completed game migration.
