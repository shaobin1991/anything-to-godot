# Creator tutorial gameplay profile

English | [简体中文](0009-creator-tutorial-gameplay.zh-CN.md)

External input contract: configure `ANYTHING_TO_GODOT_VALIDATION_ROOT` as described in [external validation inputs](../docs/validation-inputs.md). Reference games and prepared gameplay templates are not bundled.

Status: implemented gameplay profile; complete-game acceptance requires the checks below.

## Scope and preparation

The [official tutorial profile](../docs/validation-inputs.md#creator-airplane) combines deterministic scene/assets from spec 0008 with an agent-authored gameplay port. It is not TypeScript translation of arbitrary Creator projects. `scripts/prepare_creator_airplane.py` verifies the pinned package, code, assets and metadata (244 files), requires a matching imported Creator library and inspection, and writes a new independent output.

The helper copies attributed GDScript templates and the source MIT license, then runs the supplied Godot executable for import, scene construction and gameplay installation. Logs and `migration-report.json` distinguish generation from runtime verification. It retains diagnostics on an engine failure and rejects existing output; it does not silently repair or overwrite an edited target. Sources and editor binaries are not bundled in the product.

## Implemented behavior

- First press starts; a subsequent held press shoots; drag gain is the source authored value and screen-Y conversion is explicit. Emulated input is ignored by gameplay handlers so one touch is not processed again as a mouse event; native GUI controls can still consume emulated mouse input.
- Three bullet patterns, two enemy types, both formations, source timer thresholds, per-frame movement, ten-second mode progression and the source's duplicate-H random-prop branch are retained. A 60 FPS cap matches the source's intended rate; low frame rates still change per-second actor movement as in the source.
- Native Area3D boxes use source groups/masks. The source's duplicate-collider PhysX workaround is represented by one semantic trigger per actor, rather than translating friction 100 into a physical material. This is not general rigid-body conversion.
- Pools detach nodes from the scene, preserve per-instance state, and release detached nodes on scene exit. Deferred contacts check activation generation and current state so duplicate signals do not cause duplicate hits. Do not reset source timers during pool reuse unless source code does so.
- Lives, score, settlement, native restart/return buttons, original audio streams and background looping are connected. The [native particle adapter](0010-creator-native-particles.md) renders flames, explosions and background effects; effect fidelity is governed by the particle contract and image checks.

## Verification

`tests/engine/validate_creator_gameplay.gd` exercises the installed target using native viewport input events, synthetic touch/emulated-mouse pairs, repeated native area contacts, pool reuse, death, restart and return. Run it on Godot 4.6.3 and retain the resulting report. It does not replace real-device touch or audio acceptance.

`scripts/capture_creator_airplane_source.py` runs an independently built Creator 3.3.2 Web application in an isolated browser supplied by the caller. It checks pinned source hashes, records built JS hashes and calls original component methods with explicit arguments. Its runtime probe is `tests/engine/creator_airplane_oracle.js`; the Python helper needs an optional Playwright installation, not a core package dependency. Its output must be new and outside both inputs.

`tests/engine/compare_creator_gameplay.gd` compares 17 groups / 215 scalar values against that source oracle at numeric tolerance `1e-5`. Recorded random outcomes are reproduced through controlled target inputs. One source-only ignored-contact case describes the backend workaround and is explicitly excluded from direct callback comparison; native semantic contact behavior has separate tests. Reports bind source oracle and target scripts to SHA-256 hashes. Original method calls are not a complete frame-loop or physics equivalence oracle.

`tests/engine/capture_creator_gameplay.gd` captures actual menu, play and settlement frames at 720×1280. The capture host manually advances gameplay, requests rendering explicitly, records progress and has a watchdog; screenshots are not a source image comparison.

## Remaining acceptance

Resolve particle fidelity gaps, compare animation playback and complete frame-loop ordering against the source, and compare full layout/rendering at the same resolution. Source asset redistribution review and any required rights/attributions remain separate from runtime checks. Do not mark this profile fully migrated merely because it is playable or its local method comparisons pass.
