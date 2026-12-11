# Cocos Creator project inspection

English | [简体中文](creator-inspection.zh-CN.md)

After inspection, imported Creator 3.3 assets can be prepared with the separate [scene-draft helper](../specs/0008-creator-scene-draft.md). That helper expands a bounded prefab subset and constructs target assets; `inspect-creator` itself remains read-only inventory. See the [official tutorial validation record](validation-inputs.md#creator-airplane) for the tested source and pending gameplay work.

```sh
python scripts/dev.py inspect-creator --source /path/to/creator-project --output /path/to/new-inspection
```

Creator 3.x projects declare their version in `package.json`; supported 2.4.x metadata is defined in [spec 0007](../specs/0007-creator-inspection.md). Python 3.11+ is sufficient; the command is offline and does not execute project scripts, import assets or launch Creator. Source stays read-only; output must be new and separate. CLI completion means inventory completed, not migration or runtime validation.

## Output

- `inspection-report.json`: schema version, declared engine version, serialized type counts, compressed script class IDs resolved to source paths, unresolved asset references, inspected-source hashes and limits.
- `assets.json`: UUID/subasset lookup with source path, importer, name and metadata user data.
- `documents/`: individually addressable copies of parsed serialized scene/prefab/material/animation documents. Original references and overrides remain intact; do not interpret an inherited missing property as zero or an empty value.

Use the report to locate relevant files, then query only the matching document or UUID. The command does not load all project code into an LLM context or make model calls. It does not yet flatten prefab inheritance, map components to Godot or resolve editor built-ins. An unresolved reference remains unknown until checked against the matching engine's built-in assets or the source dependency.

Scene instances can override a script's declared default, including timing, speed and references to components inside prefabs. Preserve both property overrides and target overrides during further conversion. A project inventory is evidence of serialized structure, not a proof of behavior.

## Failures and reproducibility

Malformed JSON/types, duplicate UUID ownership, out-of-range local references and escaping asset paths fail before publishing output. See [spec 0007](../specs/0007-creator-inspection.md) for bounds and exit codes. Hashes describe inspected JSON; they are not a complete game-content digest. Runtime conversion needs its own source pinning and asset/license inventory.
