# Draft cleanup

English | [简体中文](workspace-cleanup.zh-CN.md)

Delete disposable drafts after the corresponding unit passes validation and its required output is installed. Do not wait for the whole game to finish. Completing a unit includes its cleanup.

## Deletion conditions

1. Relevant checks passed; unrelated unfinished features do not prevent cleanup of this unit.
2. Required changes are in the editable target, tool implementation or maintained regression fixture. The draft holds no unique manual work.
3. Current scenes, scripts, builds, checks and continuation steps no longer depend on the path. Move required fixtures into a maintained location and verify them first.
4. Retain the minimal inputs, commands, versions, hashes and reports needed to explain or reproduce the current result. A small report does not justify keeping a whole project copy.
5. Enumerate exact resolved targets inside owned scratch. Reject redirected paths and overlap with original source, editable targets, user files or shared dependency caches. Recheck the inventory immediately before deletion.

Then delete superseded drafts, temporary project copies, import caches and intermediate builds. Verify selected paths are gone and protected outputs remain. If references changed, rerun the affected import, build or regression. Report deleted paths, reclaimed bytes, retained exceptions and failures. Refused deletion is not success; do not bypass it with another mechanism.

## Retention and timing

- After each successful unit: clean superseded copies before the next attempt.
- For a failed unit: keep the latest useful minimal reproducer and necessary failure evidence; delete redundant older attempts once the reproducer is sufficient.
- At handoff: every remaining draft must have an active dependency or unresolved task and an explicit cleanup trigger. A draft used by a regression is a fixture and must be treated as such.
- Protect original source, editable deliverables, user changes, licenses, current regression fixtures and required evidence. Shared SDK/download caches have a separate lifecycle.

Reuse fixed owned workspaces instead of accumulating numbered copies. Helpers should clean their scratch on success and failure while retaining their declared reports. Do not place unique deliverables in disposable scratch.

## Builds and disk usage

- Reuse an owned directory for routine builds, separated by project, platform, architecture, configuration and toolchain. Prefer incremental compilation after source edits; do not create directories by date, attempt or fix number. Check whether incompatible settings can be reconfigured before creating another directory, and record its reason and cleanup trigger.
- Reuse owned export destinations and replace reproducible files with the same names. Do not overwrite editable targets, manual files or attachments supporting current acceptance records. Retain minimal evidence or explicitly requested rollback versions when needed.
- Reserve clean builds for first-import verification, isolated installation, packaging or cache diagnosis, rather than every iteration. Use a fixed disposable workspace and clean it afterward; avoid retaining multiple complete projects, virtual environments and import caches.
- When a tool requires new output, apply the deletion conditions to previous disposable output before reusing its path. Do not continually change directories to evade this constraint. Diagnose failed tasks and retain minimal evidence before preparing corrected tasks; do not rewrite old failures.
- Retain only current baselines, necessary failure reproducers and summaries from captures, recordings, exports and logs. An evidence directory is not a reason to keep expired results forever. Avoid repeatedly embedding whole projects or asset data in reports.
- Reuse shared versioned external caches for SDKs, compilers and dependencies instead of downloading them for every validation copy. Manage active shared caches separately from individual task cleanup.

This is a build and retention policy, not a claim that every helper supports in-place incremental updates. Respect existing output constraints and manual edits. When updating release candidates, check whether older attachments remain referenced before applying the deletion conditions. A manifest lists the current build; excluding old attachments does not delete them.

## Archives and legacy files

Do not zip every draft before deletion. Delete reproducible intermediates directly after verification. Archive only irreplaceable content or an explicitly requested rollback checkpoint, with a purpose, owner and removal trigger. Compression does not replace cleanup.

Inventory legacy directories before deletion; protect files of uncertain ownership. The [disposable-copy helper](standalone-tools.md#review-disposable-copies) supports explicit plans and inventory checks, but does not decide whether work is complete or a file is disposable.

<a id="managed-exports"></a>

## Export and cleanup example

Run these examples outside the tool repository from the parent directory of `Game`. Use a separate workspace for each project. For the same platform and build mode, use a different `--workspace` when switching presets or Windows architectures. Configure an export preset in Godot and use `--preset NAME` for a custom preset. The name must be unique and the target must match `--platform`. This command uses a trusted Godot editor to update a Windows debug build in place.

```text
anything-to-godot export --project Game --workspace Game-migration --editor EDITOR --platform windows --debug
```

Launch `Game-migration/build/windows-debug/Game.exe` and keep its companion files together. Close the game before exporting again. The tool refuses to replace unknown or modified builds. If the new build is live but backup cleanup fails, check the entry and backup paths in the warning before deciding what to do with the backup.

Use the following commands only for confirmed disposable files. Specify targets relative to `--root`. Review the plan for files you still need and stop writers before applying it.

```text
anything-to-godot clean plan --root Game-migration --disposable drafts/preview --protect Game-migration/build --report Game-migration/review.json
anything-to-godot clean apply --plan Game-migration/review.json --receipt Game-migration/deleted.json
```
