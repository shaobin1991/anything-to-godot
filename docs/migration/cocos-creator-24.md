# Creator 2.4 project and static scene mappings

English | [简体中文](cocos-creator-24.zh-CN.md)

Scope: Creator 2.4.x source inspection and Godot 4.7 static 2D drafts. Runtime recipes below describe manual adaptation; automated coverage is defined by [spec 0027](../../specs/0027-creator24-scene-draft.md).

| Area | Implementation and verification |
|---|---|
| Project inventory | [Inspector](../../src/anything_to_godot/creator_inspection.py), with [metadata/reference tests](../../tests/test_creator_inspection.py) |
| Static scenes and frame manifests | [Scene drafter](../../src/anything_to_godot/creator2d.py), with [synthetic scene tests](../../tests/test_creator2d.py) |
| Runtime scripts, models, UI and services | Migration guidance; adapt and verify in the target project |

Offline scene tests cover serialized transforms, anchors, trim, sizing, text, atlas geometry and diagnostics. Engine import, source/target rendering and gameplay require separate checks. Runtime guidance applies to the stated source behavior; it does not add automatic JavaScript or gameplay translation.

## Project

### Project metadata and references

ID: `cocos-creator.v2-4.project.inventory`. Creator 2.4 declares `engine: cocos-creator-js` and its version in `project.json`. An unrelated npm `package.json` may coexist. Creator 3 metadata in `package.json` takes precedence and is validated independently. Reject unknown versions rather than inferring them from directory names.

Scenes use `.fire` object arrays. Local `__id__` references are document-scoped; assets use UUIDs. Preserve compressed script identifiers, metadata subassets and original component data. Definitions: [project structure](https://docs.cocos.com/creator/2.4/manual/en/getting-started/project-structure.html), [scene management](https://docs.cocos.com/creator/2.4/manual/en/asset-workflow/scene-managing.html).

### Establish a working original runtime

ID: `cocos-creator.v2-4.oracle.bootstrap`. Run the pinned source before using it as a comparison reference. Record engine version, entry scene, source hashes, runtime errors and service boundaries. Import/build success alone does not establish a working original.

Inspect module-load side effects separately from `onLoad` and `start`; see [component lifecycle](https://docs.cocos.com/creator/2.4/manual/en/scripting/life-cycle-callbacks.html). If the source needs a bootstrap adaptation, isolate and describe that adaptation. Keep an adapted compatibility reference distinct from an unmodified source run.

### Pin project configuration when changing source revisions

ID: `cocos-creator.v2-4.project.config-baseline`. Engine version and game revision are separate baselines. Trace configuration loaders and locale/platform selectors; retain selected file hashes and symbols. Do not substitute a cached table or the first similarly named file.

Compare table schemas as well as values. Preserve the selected consumer's column interpretation, formatting and progression thresholds. Test sequential and bulk operations across boundaries, including restored state and modifiers. Game-specific configuration belongs in the port rather than the engine adapter.

## Scene, components and assets

### Static 2D hierarchy

ID: `cocos-creator.v2-4.static.node2d-draft`. Map planar local position `(x,y)` to `(x,-y)`, negate the local Z rotation and preserve XY scale. Translate the scene origin by design height; prefab wrappers keep a zero origin. Keep anchors and content size separate from hierarchy transforms.

Map sprite-frame regions to [AtlasTexture](https://docs.godotengine.org/en/4.7/classes/class_atlastexture.html). Resolve `.plist` frame metadata through `rawTextureUuid` to its image. Atlas crop coordinates select texels; they do not become node offsets. With [trim](https://docs.cocos.com/creator/2.4/api/en/classes/Sprite.html#trim) enabled, stretch the visible frame to content size. Otherwise scale against original dimensions and place the visible center using offsets, reversing offset Y.

`sizeMode` is independent of `trim`: CUSTOM=0 retains authored size, TRIMMED=1 is the omitted default and uses frame size, RAW=2 uses original size. Apply size mode before deriving shared sprite, label and button geometry. Definitions: [sizeMode](https://docs.cocos.com/creator/2.4/api/en/classes/Sprite.html#sizemode), [Creator 2.4.11 Sprite implementation](https://github.com/cocos/cocos-engine/blob/v2.4.11/cocos2d/core/components/CCSprite.js).

For simple clockwise-packed frames, swap region width/height, rotate the Sprite2D renderer by -90 degrees and swap renderer scale axes. Preserve the parent node transform. Sliced sprites use NinePatchRect borders; rotated sliced frames produce diagnostics.

Draft disabled state, plain labels and button rectangles. Preserve saved wrap settings for constrained labels. SHRINK and dynamic text sizing require adaptation. Widgets, Layout, masks, callbacks and scripts remain explicit diagnostics.

### Include resources selected by runtime code

ID: `cocos-creator.v2-4.dynamic.resource-boundary`. Static references do not enumerate runtime resources. Trace name builders, constants and callers; list reachable resources and unresolved dynamic names independently of serialized dependencies.

A null initial `_spriteFrame` can be a valid assignment target. The static drafter emits an advisory and omits that renderer. Inspect the assigning component before adding a renderer or diagnosing missing assets. Similarly, an explicit null custom-component property is advisory context; requiredness depends on declarations and runtime use.

On frame changes, retain CUSTOM/TRIMMED/RAW behavior, source anchors and offsets. Copying a whole image is appropriate only when the selected frame actually covers it. Loader timing and cancellation need their own checks.

### Resolve event callbacks within their source document

ID: `cocos-creator.v2-4.event.component-identity`. A click event may have an empty legacy component name but a nonempty `_componentId`. Resolve script/class metadata before treating the callback as absent. Preserve handler, custom argument and target document.

Audit every serialized entry separately from replacement menus. Trace its actual caller, loading guards and component setup order. A directly callable handler can be unreachable through its owner, or run before its operation is initialized. Record source defects and intentional fixes explicitly.

### Validate the instantiated scene after rebinding

ID: `cocos-creator.v2-4.scene.revision-bindings`. Map logical roles to stable source identities within an explicit document and hierarchy scope. Object-array indices are local and can change between revisions. Names are candidates; retain ambiguous or unresolved matches.

Check live scene paths, component lookups, reference arrays and runtime activity after instantiation. Transform test pointer coordinates through the actual global transform, especially for mirrored or scaled controls. Node identity establishes a binding, not behavioral equivalence.

### Preserve prefab identity before binding runtime state

ID: `cocos-creator.v2-4.prefab.runtime-resources`. Keep reusable source prefabs as PackedScenes and bind controllers to source node/component identities. Preserve instance boundaries and review nested prefabs and overrides separately. Definition: [Creator prefabs](https://docs.cocos.com/creator/2.4/manual/en/asset-workflow/prefab.html).

`draft-creator2d` exports `sprite-frames.json` with UUID-keyed geometry, texture paths and ambiguous name aliases as lists. It includes resolved frames beyond serialized renderer references and copies their texture dependencies. Exported frames retain `verification: not_run`; runtime selection requires adaptation.

When replacing an atlas-compensated frame with an unrotated texture, reset the renderer compensation while preserving source-node transforms. Apply node-only RGB to direct renderers where appropriate: Godot `modulate` also affects descendants. Check opacity and rendering order independently.

## Scripts and models

### Ownership when porting model objects

ID: `cocos-creator.v2-4.model.backreference`. Strong ownership in both directions creates a RefCounted cycle. Keep the owning edge strong and use a non-owning backreference where that matches the source graph. The [RefCounted contract](https://docs.godotengine.org/en/4.7/classes/class_refcounted.html) documents cycle handling.

Inspect signal closures as additional ownership edges. Test repeated construction, retirement and callback cancellation; a clean numeric comparison does not establish leak-free teardown.

### Numeric ports retain observable side effects

ID: `cocos-creator.v2-4.model.numeric-observation`. Inspect custom numeric types before replacing them with native arithmetic. Preserve normalization mutations, aliases, mantissa/exponent representations, remainder and rounding order. [ECMAScript toFixed](https://tc39.es/ecma262/multipage/numbers-and-dates.html#sec-number.prototype.tofixed) defines behavior that another formatter may not reproduce.

Keep numeric arguments floating point unless the source contract requires an integer. For example, applying remainder before `Math.floor(times / 2)` is observably different from casting `times` to an integer first. Compare callers and thresholds as well as isolated arithmetic.

ID: `cocos-creator.v2-4.model.value-boundary`. Persistence getters/setters can copy primitive representations into fresh numeric objects. Preserve copy-versus-alias semantics in both directions; returning a shared mutable object can let a read operation mutate stored currency. Apply the source accessor's contract, not a universal copying policy.

### Preserve caller scheduling and caches

ID: `cocos-creator.v2-4.caller.frame-phases`. Port the caller that advances a model. Preserve accumulated delta, strict versus inclusive thresholds, reset-versus-subtract behavior, long-frame clamping and cache invalidation.

Keep state when a transition lock prevents completion. Check multiple events within a tick, equality boundaries, stopped gameplay and delayed frames. Use isolated test saves from construction onward and check fresh output plus engine diagnostics.

### Trace formula selectors through persisted state

ID: `cocos-creator.v2-4.persisted.formula-selector`. Include initialization, serialization, restore and transitions for every state variable selecting a formula. Matching isolated formulas under a fixed selector does not establish reachable game behavior.

Preserve intentionally distinct formulas for related outputs. Compare raw representations where observable and avoid moving rounding across operations without evidence.

## UI and actions

### Action phases and input consumption

ID: `cocos-creator.v2-4.action.phased-pickup`. Preserve component-update, scheduler/action and input phases. In the observed Creator 2.4.11 action paths, component updates precede the action manager and the first interval-action step initializes elapsed time. Verify [ActionInterval](https://docs.cocos.com/creator/2.4/api/en/classes/ActionInterval.html) endpoints and callbacks at the selected engine version.

Route manual and automatic input through the same source rules. A strict circular pickup test, iteration over overlapping rewards and attack-on-no-pickup branch require more than a rectangular button area. Preserve coordinate space, inequality and loop behavior.

### UI choices, transactions and scene lifetime

ID: `cocos-creator.v2-4.ui.state-lifetime`. Identify per-page choices, component state, process-global flags and persisted values before replacing a scene. Preserve ordered choices and duplicates.

For bulk operations, trace quote calculation, insufficient funds, confirmation/cancellation, per-item effects, saving and reload. Distinguish earned-but-unclaimed currency from spendable currency. Inspect called rebuild methods before inferring whether selection survives. Refresh visible controls when their balance or eligibility changes.

### Progress models and retained UI bindings

ID: `cocos-creator.v2-4.progress.raw-render`. Keep raw progress separate from the rendered fraction. Creator 2.4.11 [ProgressBar](https://github.com/cocos/cocos-engine/blob/v2.4.11/cocos2d/core/components/CCProgressBar.js) retains a raw value and bounds the rendered bar; an editor range hint does not define a runtime setter clamp.

ID: `cocos-creator.v2-4.runtime.ui-bindings`. Record runtime paths separately when reparenting drafted nodes into popups or scroll containers. Recheck source-index references and coordinate spaces. Preserve serialized inactivity separately from activation performed by scripts.

### Separate transition clocks from layer ownership

ID: `cocos-creator.v2-4.layer.action-boundaries`. Port the layer owner together with its transitions. Distinguish loading/open guards, input locks, parallel actions, callbacks, logical retirement and deferred destruction.

Read authored durations, z changes and delayed layout effects. New instances reset their initial state; reused instances retain it according to the source. Scope callbacks to an instance generation and cancel pending creation on owner reset.

For spawned actors, separate body actions from root movement/fading and give each spawn its own view. Verify repeat-action long frames, custom frame endpoints and actual object retirement. A single tween or cached hide/show operation does not replace these contracts.

### Validate scroll input and page routes

Test actual pointer-driven row movement, long holds, drag thresholds, child-button cancellation and event consumption. Ensure content wrappers pass events to the scroll owner and popups do not forward input into gameplay.

Check every source menu destination and visible empty, funded, long-value and localized state. Engine-injected input, OS interaction and device acceptance are distinct checks; see [testing](../testing.md).

### Reflow localized and dynamic content

ID: `cocos-creator.v2-4.localized.content-reflow`. NONE labels need content sizing after assignment; SHRINK needs fitting; RESIZE_HEIGHT needs wrapped-height measurement followed by parent and scroll-extent updates. The static drafter preserves saved geometry and emits diagnostics for runtime reflow.

Bind dynamic values before measuring, retain anchors and apply authored width limits. Specify layout direction, resize mode, scale handling and child types. Rich text and color parsing require their own source definitions; do not assume browser shorthand or native fitting reproduces Creator behavior.

## Audio

### Audio gates and shutdown evidence

ID: `cocos-creator.v2-4.audio.gate-lifetime`. Preserve setting-change and playback call order. A sound toggle can suppress its own feedback; visual-effect settings may gate feedback without gating rewards or other gameplay.

For shutdown checks, stop active playback while audio nodes can process, service pending frames and release stream references before exit. Test the actual close path and inspect engine diagnostics. Use a Dummy backend for unattended tests; speaker output is a separate acceptance check. Validate cleanup for the selected codec/backend rather than assuming a universal delay.

## Commands

```sh
python scripts/dev.py inspect-creator --source /work/creator24-project --output /work/inspection-new
python scripts/dev.py draft-creator2d --source /work/creator24-project --output /work/static-draft-new
```

Outputs must be new and separate from source/product. Keep source hashes, mappings and diagnostics. Draft generation, engine import, rendering and source/target behavior comparison are separate results.
