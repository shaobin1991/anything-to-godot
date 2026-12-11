## Problem and result

Describe the trigger and resulting behavior. Link the issue/spec.

## Changes and tradeoffs

Explain the final implementation, compatibility and unsupported scope.

## Validation

List commands actually run, environments and results. Include pinned source versions and behavior comparisons where relevant. State required checks not run.

## Migration knowledge

Link API mappings, Godot recipes, pitfalls and known differences added or updated under `docs/migration/`, or explain why this does not apply. Distinguish sample-only implementation from general conversion support.

For API entries, include mapping IDs, source/target version scopes, both official references, verification state before/after, exact claims checked, reproduction commands/results and date or evidence revision. List remaining gaps and claims made stale by this change; documentation-only updates must not imply a runtime pass.

## Sources and AI use

Record reused tools/code, fixed versions, licenses and notices. Describe AI assistance, human judgment and validation, or state none.

For agent-assisted migration findings, summarize the failed assumption, official definition, final correction and reusable lesson. Separate `official-definition`, `document-derived` and `runtime-observed` claims. Link dependent rule IDs and identify results needing revalidation. Follow [the contribution guide](../docs/migration-contributions.md); include a reviewable technical summary rather than full chats or tool dumps.

## Checklist

- [ ] This change addresses one reviewable problem; dependencies and separate follow-ups are stated.
- [ ] The issue/spec status and scope match this revision; blocked dependencies and handoff details are explicit where applicable.
- [ ] Repository hygiene check passes; no abandoned implementation or incidental formatting changes remain.
- [ ] Final diff and untracked files were inspected; whitespace checks pass, or archive-only validation limits are stated.
- [ ] Required checks not run, external-input skips and runtime verification gaps are listed.
- [ ] Behavior matches a spec, or the reason no spec is needed is explained.
- [ ] Relevant tests, reports and migration knowledge are updated; planned support is not claimed as implemented.
- [ ] English reference content and affected translations agree, or translations are marked out of date.
- [ ] No secrets, personal data, build artifacts or unrelated refactoring are included.
- [ ] Temporary probes, complete games and raw run output remain external; included fixtures are small, reusable and shareable.
- [ ] Valid review findings are addressed and remaining limitations are explicit.
