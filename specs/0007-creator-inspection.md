# 0007 — Read-only Cocos Creator project inspection

English | [简体中文](0007-creator-inspection.zh-CN.md)

Status: Implemented, for read-only inventory. Runtime project migration is separate.

## Scope and contract

`inspect-creator --source PROJECT --output NEW_DIR` reads Creator 3.x `package.json` or Creator 2.4.x `project.json`, asset metadata and serialized JSON scene/prefab/material/animation files. Legacy projects declare `engine: cocos-creator-js` and a 2.4 patch version; their scenes use `.fire`. An unrelated npm manifest may coexist; an explicit Creator package declaration takes precedence and is validated. It indexes UUIDs/subassets, resolves compressed script class IDs to source assets, inventories serialized types/references and preserves serialized documents for targeted agent queries. It does not execute JavaScript/TypeScript, launch Creator, mutate the project, convert APIs or claim runnable Godot output. Bounded legacy scene drafting is specified separately in [spec 0027](0027-creator24-scene-draft.md).

Output contains schema-versioned `inspection-report.json`, `assets.json` and individually addressable serialized documents. Preserve source hashes, explicit unresolved UUIDs and prefab-instance overrides. Do not flatten overrides by guessing a missing inherited property. Reject malformed metadata/serialized arrays, duplicate UUID ownership, invalid local object references, source/output overlap, existing output and paths escaping the project. Stage output and publish only on success. JSON input is bounded; binary assets are not loaded into the report.

Scenes/prefabs require object arrays; material and animation assets may also be single objects. JSON files are limited to 8 MiB, nested metadata/documents to 64 levels, and inventory to 20000 files. These are explicit inspection limits, not Creator engine limits. Hashes cover the inspected package, metadata and serialized documents, not all binary assets or script contents.

Exit 0 means inspection completed, not migration success; unresolved external/built-in references remain explicit. Exit 1 reports invalid input or I/O failure without publishing partial output. Exit 2 is CLI usage failure. No engine/model/network dependency is required.

## Acceptance

Synthetic fixtures cover UUID/script decoding, subassets, prefab overrides, unresolved references, isolation, unchanged source, malformed references and failed publication. Inspect the pinned official Creator 3.3.2 tutorial to obtain actual inventory for its subsequent scoped migration. Do not infer a conversion coverage percentage from inventory counts.
