<a id="migration-knowledge"></a>

# API and behavior mappings

English | [简体中文](README.zh-CN.md)

Find the source engine and version first, then its subsystem, class and member. Each mapping explains the source definition, Godot implementation or alternative, semantic differences and verification scope. Missing coverage means unknown; it does not establish that Godot lacks a feature.

<a id="available-records"></a>

## Cocos2d-x

| Reference | Scope |
|---|---|
| [API reference](cocos2dx.md) | Source subsystem, class and member hierarchy |
| [Foundation recipes](cocos2dx-foundations.md) | Entry, loop, coordinates, display, UI, 3D, storage, networking and resource ownership |
| [2D physics](cocos2dx-physics.md) | Units, integration, shapes, materials, contact and dragging |
| [Particle plist rules](../standalone-tools.md#plist-position-and-parameter-rules) | Emitter placement, parameters and embedded textures |

## Cocos Creator

| Reference | Scope |
|---|---|
| [Family and version selection](cocos-creator-family.md) | Shared semantics and version-specific extensions |
| [Foundation recipes](cocos-creator-foundations.md) | Core subsystems organized by source API |
| [Creator 2.4](cocos-creator-24.md) | Metadata, static 2D scene drafts, UI and runtime adaptation |
| [Creator 3.4 adaptations](cocos-creator-34.md) | CPU particle shape births and bounded Cannon.js/GodotPhysics configuration |
| [Creator 3.3](cocos-creator.md) | Prefabs, mesh, cameras, animation, text and particles |
| [Early Creator versions](cocos-creator-legacy.md) | Application-managed Chipmunk physics and ownership |

## Unity

| Reference | Scope |
|---|---|
| [Sprite rendering](unity-sprites.md) | Version-scoped pixel geometry, planar transforms and static native-context drafts |
| [UI layouts](unity-ui.md) | Conditioned overlay frame/text snapshots; typography and runtime gaps remain explicit |
| [2D physics numerical rules](foundations.md#physics-backend-semantics) | Shape frames, backend semantics and bounded float32 geometry; no automatic physics conversion |

## Unreal Engine

| Reference | Scope |
|---|---|
| [Native context and external assets](../external-engine-assets.md) | Selected map/Actor/component context and backend-specific asset conventions; no general Blueprint/C++ translation |
| [Migration methods](unreal.md) | Effective defaults, attachment/camera transforms, input ownership, source drawing and evidence boundaries |
| [Reference collection](../validation/showcase-expansion.md) | Agent-authored ports and evidence boundaries; a complete engine API reference is not yet maintained |

## LayaAir

| Reference | Scope |
|---|---|
| [Version-scoped API mappings](layaair.md) | Initialization, frame/time loops, 2D transforms, hierarchy, hit testing, numeric state and input alternatives |
| [Legacy UI drafts](../laya-legacy-ui.md) | A separate 1.7.19.1beta schema adapter reusing the shared static writer; not a claim of all-version compatibility |
| [Official reference record](../validation/laya-snake.md) | Sample-specific evidence, separate from reusable rules |

## Egret

| Reference | Scope |
|---|---|
| [Egret migration methods](egret.md) | Entry, resources, display tree, input/update procedures and bounded sheet-frame mappings |
| [Resource tools](../egret-workflow.md) | Offline Egret 5.x context and editable image/sheet assets; gameplay remains agent-authored |
| [EUI/EXML assets](../egret-exml.md) | Editable static skin/UI hierarchies, part IDs, bounded layouts and separate state scenes |

## Shared concerns

| Reference | Scope |
|---|---|
| [Basic game coverage](foundations.md) | Subsystem coverage across engine families |
| [Cross-cutting checks](cross-cutting.md) | Source fidelity, lifecycle, audio, asynchronous ownership, data semantics and export |
| [External-tool rules](../external-engine-assets.md#version-scoped-rules) | Named Unity/Unreal backend conventions and scoped camera adaptation |
| [Platform services](../platform-services.md) | Service adapter and mock boundaries |
| [Standalone helpers](../standalone-tools.md) | Asset tools and optional provider setup |
| [Application icons](application-icons.md) | Source artwork, target configuration and exported application identity |

<a id="recording-a-migration"></a>

## Reading and maintaining a rule

### API reference and verification contract

API references are maintained in English, grouped by source engine, version scope, subsystem, class and member. Start with the matching local entry instead of repeating web research. Current coverage includes the Cocos2d-x [API reference](cocos2dx.md), plus bounded [Creator scene and asset mappings](cocos-creator.md), not engine-wide compatibility claims. Keep cross-API recipes separate from member entries, and application-specific behavior and results in validation project records. Validation project names must not define API titles or navigation.

Each API entry needs:

- A stable ID, source symbol and source version scope, plus target symbol or multi-step recipe and Godot version.
- Direct links to both official versioned references. If a reference is unavailable, label that gap and link the official versioned source declaration; never silently substitute another version or a community answer.
- Preconditions, ownership/lifecycle implications, semantic differences and unsupported cases. A similarly named API is not sufficient evidence of equivalence.
- Separate implementation and verification states, linked source/target code, and an explicit description of what was tested and what remains unchecked.
- Per-claim evidence basis: `official-definition`, `document-derived`, `runtime-observed`. A linked definition supports the documented meaning; the proposed cross-engine conversion remains an inference until checked.
- For validation claims: source revision, engine/compiler versions where applicable, reproducible commands and checks, result, and run date or a versioned evidence record. Link the validating PR when one exists; a PR number alone is not test evidence.

Verification states apply only to the stated claim and versions:

| State | Meaning |
|---|---|
| `unverified` | No executable evidence for the stated behavior. Official documentation or implementation alone is insufficient. |
| `partial` | Some listed behavior has executable evidence; material gaps remain explicit. |
| `verified-in-scope` | Executable checks passed for the explicitly bounded claim; not a guarantee for all inputs or projects. |
| `stale` | Relevant source, target, versions or assumptions changed after validation; rerun before relying on the old result. |

Keep these separate from `sample-implemented`, `proposed` and `unsupported`. Reading official docs can establish API intent, not a passing runtime result. An absent entry means unknown, not unsupported.

### Contributing API validation through PRs

Use the existing rule ID and the [rule template](RULE_TEMPLATE.md). Submit official references, a scoped derivation, minimal checks and unresolved behavior through the [migration contribution guide](../migration-contributions.md). Translations retain the same IDs, scope and evidence states; they do not maintain an independent verification ledger. Link official references instead of copying manuals.

## From knowledge to drafts

Tools implement only their declared input subsets. Engine API mappings remain guidance for humans and agents, not an automatic conversion registry. Promote a recipe into a tool only with a defined input subset, explicit diagnostics and regression evidence. See [architecture](../architecture.md) for tool and agent responsibilities.

## Rule identities

Use stable lowercase semantic IDs: `engine.subsystem.member`, for example `cocos2dx.node.add-child` or `unity.transform.local-position`. Segments start with a letter and contain lowercase letters, digits or hyphens. Do not reserve sequence numbers. Search existing IDs before adding a rule; extend the same rule for additional versions unless semantics require a distinct adaptation. Existing version-family namespaces identify separately scoped adaptations, not a sequence allocator.

Declare each canonical rule once with `ID: ` followed by its backtick-quoted ID. Translations use the identical ID; other pages reference the canonical declaration rather than redeclaring it. Validation behaviors use a separate `validation.<engine>.<behavior>` namespace and does not define an engine-wide API rule. Run `python scripts/check_documentation.py` before a PR: it rejects invalid declarations, duplicate canonical IDs and differing translation IDs. Renaming an ID requires updating all product references and report producers/consumers together.
