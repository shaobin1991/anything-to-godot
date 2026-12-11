# Source engine integration

English | [简体中文](README.zh-CN.md)

Source readers and generators live in `src/anything_to_godot/`; this directory does not contain a separate adapter framework. Use [supported workflows](../docs/first-usable.md) for current capabilities and [API mappings](../docs/migration/README.md) for source semantics. Partial Cocos support does not imply general whole-project conversion.

## Adding support

Define the source engine/version and supported input subset in a [specification](../specs/README.md). Keep inspection, deterministic drafting, runtime adaptation and verification separate. Preserve source references, user edits, attribution and explicit diagnostics for uncovered behavior.

Start with official definitions, then reuse the relevant [foundation rules](../docs/migration/foundations.md) and [contribution contract](../docs/migration-contributions.md). New engine identifiers alone must not claim conversion support. Keep source games, downloaded engines and generated projects outside the product tree.
