# 0036: LayaAir 3.x project inspection

English | [简体中文](0036-laya-inspection.zh-CN.md)

## Contract

`inspect-laya --source PROJECT --output NEW_DIRECTORY` inventories a LayaAir 3.x project offline without executing scripts or launching an editor. Require exactly one root `*.laya` JSON object declaring a 3.x version, and an `assets/` directory. Inspect `assets/`, `src/` and `settings/`; exclude generated engine, library, node_modules and build trees.

Output contains `inspection-report.json`, `assets.json` and individually addressable parsed scene/prefab documents. Preserve raw properties, runtime/script UUIDs, serialized resource references and source hashes. Record unresolved references as unknown, not proof of a missing asset. Script source inspection is textual inventory, not parsing or behavior conversion.

Inventory `.meta` UUIDs, `.ls`, `.lh` and `.lprefab` documents, script paths and settings including the startup scene. Duplicate UUIDs, malformed JSON, unsupported declared versions and unsafe paths fail without publishing output. Bound file count to 20,000, each parsed JSON/script input to 8 MiB and serialized traversal depth to 64. Reject symlinks/reparse points within inspected inputs. Source and output must not contain each other; reject existing output and stage atomically in its parent. Failed runs remove their owned staging directory.

## Acceptance and limits

Use small synthetic fixtures to check UUID/runtime resolution, unresolved references, source immutability, version/ambiguity failures, malformed/oversized/deep data, redirection and output protection. Exercise the real CLI independently of the current directory. Check independently supplied 3.1.4 and 3.4.1 projects separately from offline fixture tests.

No model, network, asset import, prefab expansion, scene drafting or gameplay translation is performed. LayaAir 1.x/2.x and non-UUID external reference schemes require separate contracts. A successful inspection establishes inventory only.

Literal `Laya.Scene.open("path.ls")` calls are recorded as textual `scene_open_candidates` with line numbers. `unlisted_scene_candidates` compares these known assets with startup/included scenes in BuildSettings. These hints may match comments and cannot resolve aliases or dynamic paths; they are not a complete dependency graph or export rewrite.
