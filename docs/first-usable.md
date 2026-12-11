# Supported workflows

English | [简体中文](first-usable.zh-CN.md)

Use the workflow matching the source format and required output. Automated drafting produces supported structures plus diagnostics; completing a game includes project-specific adaptation and source/target acceptance.

## Inputs and outputs

| Source engine | Coverage |
|---|---|
| Cocos2d-x | Partial: supported particle assets, source inspection and prepared reference ports |
| Cocos Creator 2.4 | Partial: project inspection and static 2D scene drafts |
| Cocos Creator 3.x | Partial: inspection; imported 3.3 assets have bounded scene/runtime helpers |
| Unity | Source helpers: external assets and native scene/script/reference context; agent-authored gameplay |
| Unreal Engine | Source helpers: external assets and native map/component/GameMode context; agent-authored gameplay |
| LayaAir | Partial: offline 3.x inspection/static drafts, a version-scoped legacy .ui adapter and agent-guided gameplay |
| Egret | Offline 5.x inspection, image/sheet and scoped EUI/EXML assets, plus agent-guided gameplay |

The installed CLI provides `inspect-unity`, `inspect-unreal` and `draft-unity-scene`; external asset import remains a separate source script. These workflows do not provide general whole-project conversion. Exact versions and uncovered inputs belong to each workflow's contract.

| Workflow | Input | Output and boundary |
|---|---|---|
| [Source inspection](cocos-source-inspection.md) | Raw Cocos2d-x project | Source hashes, method/class locations and context; no gameplay generation |
| `inspect-creator` | Supported Creator 3.x or 2.4.x project | Read-only metadata, script, asset and reference inventory |
| [Egret resource workflow](egret-workflow.md) | Conventional Egret 5.x project | Offline entry/resource/source hints and editable PNG/JPEG/sheet assets; no EXML or TypeScript/gameplay translation |
| [EUI/EXML assets](egret-exml.md) | Egret 5.x EXML and manifest resources, plus reference size | Editable static hierarchy, image/text/nine-slice and state scenes; no bindings, theme injection or runtime state machine |
| `draft-creator2d` | Creator 2.4.x project | Godot 4.7 static 2D scenes, sprite-frame manifest, mappings and diagnostics; scripts and runtime behavior require adaptation |
| Creator 3.3 scene preparation | Imported Creator 3.3 project and inspection | Godot 4.6.3 scene assets with bounded prefab, mesh, UI, animation and particle adapters |
| [Particle asset conversion](standalone-tools.md) | Supported Cocos2d-x gravity/radius plists and textures | Editable presets, scenes and runtime; uncovered features reported separately; asset/configuration checks do not establish trajectory or image equality |
| `inspect-laya` | LayaAir 3.x project | Metadata, scenes, script/resource UUID inventory and unresolved references; no execution |
| `draft-laya2d` | LayaAir 3.x project and one serialized .ls scene | Native Godot 4.6.3 static scene, PNGs, source mappings and diagnostics; no gameplay or animation translation |
| [Legacy Laya UI](laya-legacy-ui.md) | A 1.7.19.1beta .ui page and local PNG skins | Shared static writer with version-specific normalization and slicing; no animation or gameplay translation |
| [Reference pipeline](sample-pipeline.md) | Pinned Cocos2d-x source/profile, compiler and Godot | Prepare, compile fresh source logic, check target and optionally export Web in one command |
| Prepared reference ports | Fixed source revisions and external profiles | Godot projects and comparison helpers for their declared source/behavior scope |
| Agent-guided migration | Source project, target version and independent output | An agent uses the tools, skill and mappings to adapt the remaining work and report verification |
| [External Unity/Unreal asset imports](external-engine-assets.md) | Serialized Unity Assets or a complete Unreal layout bundle, supplied backend and Godot | Source helper for scene assets and diagnostics; gameplay requires agent adaptation |
| [Native Unity/Unreal context](external-engine-assets.md) | Trusted project, selected scenes/maps and matching installed editor | Script/component/reference context and Unreal GameMode/HUD/controller candidates; no gameplay translation |
| [Gameplay traces](gameplay-traces.md) | Independent ordered native/target observations | Exact event/state comparison, explicit numeric tolerances and hashes; unobserved behavior remains unverified |

The [quickstart](quickstart.md) covers the core commands. [Creator 2.4 mappings](migration/cocos-creator-24.md) and the [Creator 3.3 contract](../specs/0008-creator-scene-draft.md) define scene coverage.

## Requirements

- **Core CLI:** Python 3.11+ with the installed wheel or source distribution; standard-library runtime, no API key.
- **Godot execution:** the target version stated by the selected workflow.
- **Creator 3.3 preparation:** independently supplied imported source data.
- **Prepared profiles:** `ANYTHING_TO_GODOT_VALIDATION_ROOT` pointing to [external validation inputs](validation-inputs.md).
- **Agent work:** the user's existing coding agent with the [migration skill](agent-skill.md).
- **Native Unity/Unreal inspection:** matching installed source editors and trusted inputs; tools use disposable copies and do not install editors or compile missing native modules.
- **Optional browser/image comparisons:** Playwright, Pillow, a supplied browser and a working original Web build.

The Python package installs the CLI, native Unity/Unreal inspection, Unity static drafting, reusable runtime adapters and the shared skill bundle/installer. Preparation scripts, engine tests and documentation are provided in the source distribution.

See [preview installation and version boundaries](preview-release.md) before selecting an engine. Optional [SDK helpers](standalone-tools.md#admob-mediation-and-game-center) require separate provider setup and device acceptance; desktop mocks are not native integration evidence.

## Prepared reference projects

Reference ports exercise code-created UI, board logic, native physics and a Creator tutorial with input, combat, pooling, audio and effects. They are supplied independently under the [input contract](validation-inputs.md). Source revisions, notices and reproduction commands belong to the selected reference record.

Engine-specific cases and acceptance scopes are listed under [playable examples](../README.md#playable-migration-examples). The [official LayaAir reference](validation/laya-snake.md) distinguishes desktop tilt simulation from physical sensor acceptance.

Use a fresh output directory outside both the source and tool checkout. Preserve mappings, diagnostics and notices when adapting the target.

## Acceptance

Validate generation, engine import, execution and behavior separately. Compare gameplay state, event timing, ownership and persistence against the original. Use rendering comparisons at equal resolution and exercise the actual input path.

Each runtime adapter and mapping has a bounded scope. A local comparison supports that scope; complete-game acceptance additionally needs full flows, frame-rate variation and relevant device checks. Follow [testing](testing.md) and retain unresolved differences in the migration report.

## Rights and dependencies

Anything to Godot uses the [MIT License](../LICENSE). Use source code and assets you have permission to process. Preserve their notices and review SDKs and assets separately; see [third-party usage](third-party.md).
