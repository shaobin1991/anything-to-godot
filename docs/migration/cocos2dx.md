# Cocos2d-x to Godot API reference

English | [简体中文](cocos2dx.zh-CN.md)

For subsystem-level definitions and document-derived recipes beyond these member entries, see [Cocos2d-x foundations](cocos2dx-foundations.md). New proposals do not expand the verification scope of this reference.

## Version scope and navigation

Source references: Cocos2d-x 3.x, official `v3x` documentation labeled v3.17, with explicitly labeled 3.17.2 source fallbacks. Target: Godot 4.6 / GDScript; existing runtime checks used 4.6.3. Documentation links were checked on 2026-11-12. Check exact source versions before reuse.

The hierarchy groups source APIs by subsystem, class and member for lookup; it is a curated subset, not a copy of the complete official catalog. Recipes describe context-dependent behavior. Entries are guidance, not automatic converter rules. Missing APIs have unknown coverage. Verification states follow the [recording contract](README.md#api-reference-and-verification-contract).

- Scene graph: [Node](#node)
- UI: [LayerColor](#layercolor), [Label](#label)
- Input: [EventListenerTouchOneByOne and Touch](#eventlistenertouchonebyone-and-touch)
- Storage: [UserDefault](#userdefault)
- Actions: [ActionInterval](#actioninterval)
- Transitions: [TransitionFade](#transitionfade)
- Utilities: [random generation](#random-generation)
- Physics: [world, bodies, contacts and joints](cocos2dx-physics.md)
- [Migration recipes](#migration-recipes)
- [Validation evidence](#validation-evidence)

## Scene graph

### Node

Official references: [Cocos Node](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d3/d82/classcocos2d_1_1_node.html), [Godot Node](https://docs.godotengine.org/en/4.6/classes/class_node.html), [Godot Control](https://docs.godotengine.org/en/4.6/classes/class_control.html).

#### addChild

ID: `cocos2dx.node.add-child`. Target: `Node.add_child(child)`.

Preserve the intended parent/child relationship. Choose `Control` for GUI or analyze another node type for gameplay objects. Source overloads, draw ordering, naming, lifecycle callbacks and Godot scene ownership require separate treatment; replacing the method name alone does not handle them.

Verification: `partial`. Existing checks construct and rebuild a target subtree, but do not establish overload, ordering or lifecycle equivalence. Evidence: [scene graph checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.scene-rebuild.

Runtime scene inventories can contain engine-created children, such as the default camera in the 3.17.2 reference host. Select gameplay nodes by observed type/source identity rather than assuming the first child is the game layer. The BlockGame native check uses an explicit type guard.

#### removeFromParent / removeAllChildren

ID: `cocos2dx.node.remove`. Target recipe: `remove_child(child)` when detachment is needed, plus `child.queue_free()` when the target subtree must be destroyed.

Detachment and destruction are distinct decisions. Do not translate Cocos reference counting or autorelease into a blind free call. Account for deferred deletion and callbacks. See [ownership and transitions](#ownership-and-transitions).

Verification: `partial`. Subtree replacement executes; detached-object lifetimes and source cleanup/lifecycle parity are unchecked. Evidence: [scene graph checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.scene-rebuild.

#### setPosition / setAnchorPoint

ID: `cocos2dx.node.position`. Target: context-dependent `Control.position`, size and anchors; there is no universal coordinate substitution.

Inspect source anchor, parent transform, viewport and target node type. See [coordinates and anchors](#coordinates-and-anchors). Nested, rotated or scaled hierarchies need their own derivation.

Verification: `unverified` for coordinate equivalence; existing node-count checks are insufficient. Evidence boundary: [geometry checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.display-geometry.

### Instrumented scene selection and update ownership

In Cocos2d-x 3.17.2, [Scene initialization](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCScene.cpp) adds a default Camera child. A scene's first child is not necessarily the gameplay layer. Retain the explicit layer reference or resolve one unique expected object with validated identity; reject missing or ambiguous matches before calling handlers. Do not reinterpret an arbitrary child pointer as a game-specific class.

A controlled capture host must establish the scene lifecycle and renderer normally. If it manually calls gameplay updates with recorded dt, disable that object's automatic scheduled update and record the action/update/render order. Advancing Director for renderer/lifecycle work must not introduce an additional gameplay update. A tape field that merely describes a random choice does not inject it; record the actual random control or explicitly limit the comparison to an observed condition.

## UI

### LayerColor

Official references: [Cocos LayerColor](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d1/de8/classcocos2d_1_1_layer_color.html), [Godot ColorRect](https://docs.godotengine.org/en/4.6/classes/class_colorrect.html), [Godot Color8](https://docs.godotengine.org/en/4.6/classes/class_@gdscript.html#class-gdscript-method-color8).

#### create(Color4B, width, height)

ID: `cocos2dx.layer.color-create`. Target recipe: construct a `ColorRect`, set its size and `Color8` fill, and place it using the chosen layout model.

Analyze anchor, opacity propagation, input filtering and draw order separately. A color rectangle reproduces a solid fill, not every Layer behavior.

Verification: `unverified` for rendered geometry/color equivalence. Evidence boundary: [geometry checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.display-geometry.

### Label

Official references: [Cocos Label](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/db/de4/classcocos2d_1_1_label.html), [Godot Label](https://docs.godotengine.org/en/4.6/classes/class_label.html), [Godot Control theme overrides](https://docs.godotengine.org/en/4.6/classes/class_control.html).

#### createWithTTF / createWithSystemFont

ID: `cocos2dx.label.create`. Target recipe: construct a `Label`, assign text and the required font/theme settings, then configure its box and alignment.

Font files, licenses, fallback fonts, metrics and baselines need explicit handling. A default font substitution does not establish visual equivalence.

Verification: `unverified` for font/layout equivalence. Evidence boundary: [label checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.label-layout.

#### setString / setSystemFontSize / setTextColor

ID: `cocos2dx.label.properties`. Target: `Label.text`, `add_theme_font_size_override` and `add_theme_color_override` as applicable to the target theme.

Preserve application formatting and threshold logic separately from the API translation. Size and color changes alone do not reproduce source font rendering.

Verification: `unverified` for property/rendering correspondence; no dedicated text-content, palette or font-threshold assertions exist. Evidence boundary: [label checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.label-layout/validation.cocos2dx.tile-appearance.

## Input

### EventListenerTouchOneByOne and Touch

Official references: [Cocos listener](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d5/da2/classcocos2d_1_1_event_listener_touch_one_by_one.html), [Cocos Touch](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d8/d2a/classcocos2d_1_1_touch.html), [Godot Node input callbacks](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-input), [InputEventScreenTouch](https://docs.godotengine.org/en/4.6/classes/class_inputeventscreentouch.html), [BaseButton](https://docs.godotengine.org/en/4.6/classes/class_basebutton.html).

#### onTouchBegan / onTouchEnded / getLocation

ID: `cocos2dx.touch.events`. Target recipe: choose `_input`, `_unhandled_input` or GUI handling according to event ownership; inspect `InputEventScreenTouch.pressed`, `index` and `position` for press/release handling.

Convert coordinates explicitly. Listener priority, touch swallowing, cancellation, multiple fingers and viewport transforms are not covered by a callback-name substitution. A GUI activation can use `Button.pressed`, but its action mode must match the required press/release timing.

Verification: `partial`. Injected touch/mouse paths and selected swipe directions execute. Multi-touch, cancellation, hardware input, arbitrary transforms and source dispatch parity remain unchecked. Evidence: [input checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.menu-activation/validation.cocos2dx.swipe-input. Application-specific gesture biases belong to the validation project, not this API contract.

## Storage

### UserDefault

Official references: [Cocos 3.17.2 documented declaration](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/CCUserDefault.h) (API-page fallback), [Godot ConfigFile](https://docs.godotengine.org/en/4.6/classes/class_configfile.html).

#### getIntegerForKey / setIntegerForKey / flush

ID: `cocos2dx.user.default-integer`. Target recipe: `ConfigFile.load`, `get_value(section, key, default)`, `set_value` and `save` at an explicit `user://` path. Check returned errors.

Define sections, defaults, save timing and failure handling. This creates a target persistence format; original save-file compatibility/import requires a separate migration. Setting an in-memory value does not save it automatically.

Verification: `verified-in-scope` only for target integer save/load round-trip. Startup loading, original save import and I/O failure recovery remain unchecked. Evidence: [persistence checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.best-score-save; the exact assertions and value are documented there.

## Actions

### ActionInterval

#### step(dt)

ID: `cocos2dx.action.interval-step`. Basis: official source and native comparison. Verification: `verified-in-scope` for a finite 3.17.2/4.6.3 interval clock.

The source initializes the first step at epsilon, without accumulating that delta, then accumulates float32 deltas. [CocosIntervalClock](../../src/anything_to_godot/runtime/cocos_interval_clock.gd) preserves this clock; callers own interpolation, scheduling and completion callbacks. Compare intermediate states. The [contract and 24 native vectors](../../specs/0033-cocos-interval-clock.md) cover zero duration, varying deltas, completion and an incorrect-first-step control, not the complete action system.

References: [Cocos 3.17.2 ActionInterval](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCActionInterval.cpp), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html).

## Transitions

### TransitionFade

Official references: [Cocos TransitionFade](https://docs.cocos2d-x.org/api-ref/cplusplus/v3x/d8/d60/classcocos2d_1_1_transition_fade.html), [Godot Node.create_tween](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-create-tween), [Godot Tween](https://docs.godotengine.org/en/4.6/classes/class_tween.html).

#### create(duration, scene, color)

ID: `cocos2dx.transition.fade`. Target recipe: an overlay and property tweens around an explicit content/scene change. See [ownership and transitions](#ownership-and-transitions).

Define fade phases, duration, input guard and the point when content changes. This recipe does not reproduce a source scene stack or lifecycle ordering automatically.

Verification: `partial`. Transitions complete in the existing runtime flow; precise curves, phase timing and source lifecycle parity are unchecked. Evidence: [transition checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.scene-fade.

## Utilities

### Random generation

Official references: [Cocos 3.17.2 ccMacros.h](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/ccMacros.h) (API-page fallback), [Godot RandomNumberGenerator](https://docs.godotengine.org/en/4.6/classes/class_randomnumbergenerator.html).

#### CCRANDOM_0_1

ID: `cocos2dx.random.float`. Target candidate: `RandomNumberGenerator.randf()`; bounded integer selection can use `randi_range` with explicitly checked bounds.

Analyze endpoint behavior, distribution, seeding and call order in context. Do not promise equal streams across engines or replace a recursive selection algorithm without documenting behavior changes.

Verification: `partial`. Existing selection checks cover spawn counts and full-board termination, not statistical distribution, endpoint equivalence or source RNG streams. Evidence: [random selection checks](../validation/cocos2dx-2048.md#verification-ledger), validation.cocos2dx.tile-spawn.

## Rendering primitives

### DrawNode

Official sources: [3.17.2 DrawNode declaration](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCDrawNode.h), [implementation](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/2d/CCDrawNode.cpp), [color conversion](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/base/ccTypes.cpp); target [CanvasItem.draw_rect](https://docs.godotengine.org/en/4.6/classes/class_canvasitem.html#class-canvasitem-method-draw-rect).

#### create, drawRect and drawSolidRect

ID: `cocos2dx.drawnode.rect-defaults`. Basis: `official-definition`, `runtime-observed`. Verification: `verified-in-scope` for untransformed desktop 3.17.2 geometry and the reference palette; Godot 4.6.3.

Read the source defaults: DrawNode creation uses line width 2, and rectangle outlines queue lines. Preserve filled versus outlined geometry and draw ordering separately. For this fixed viewport and bottom-left geometry, draw target rectangles at `(x, H-y-height)` with matching dimensions and width 2. Normalized Color4F values pass through byte conversion in the source: 0.5 becomes 127. Match that quantization before constructing Color8; general channels also require source-matched float32 arithmetic. Do not infer source font, blending or arbitrary transformed-node equivalence from this check.

In 3.17.2, rectangle fills use the triangle buffer and outlines use the line buffer; `DrawNode::draw` submits fills before lines within a node, independently of insertion order. Preserve this grouping separately from scene-node order. The source outline is four line segments; a positive-width Godot outline uses four-point primitives. Matching geometry, color and width does not prove identical endpoint/corner coverage. Diagnose sparse residuals after checking state and batching, retain exact pixel failures, and assess any accepted residual separately. This recipe is agent-implemented, not an automatic DrawNode converter.

## Keyboard event lifetime

### EventListenerKeyboard

ID: `cocos2dx.input.key-repeat`. Basis: `official-definition`, `runtime-observed` for controlled engine dispatch and target browser input. Verification: `partial`.

The [3.17.2 desktop callback](https://github.com/cocos2d/cocos2d-x/blob/cocos2d-x-3.17.2/cocos/platform/desktop/CCGLViewImpl-desktop.cpp) filters GLFW_REPEAT and dispatches presses/releases. In a matching Godot adapter, ignore [InputEventKey.echo](https://docs.godotengine.org/en/4.6/classes/class_inputeventkey.html#class-inputeventkey-property-echo). A press-only move callback does not imply held-key movement. A fast-fall boolean set on press and cleared on release must persist across frames. The reference checks native dispatch, target held down/release and subsequent stability. Physical source OS events, other platforms and focus-loss cleanup remain unverified.

## Migration recipes

### Coordinates and anchors

For an untransformed, bottom-left positioned rectangle in a fixed parent of height `H`, a possible top-left target position is `Vector2(x, H - y - height)`. This requires matching assumptions about source anchor and target layout. Centered labels require their box and alignment, not the same formula blindly. Viewports and nested transforms need separate analysis.

### Ownership and transitions

Decide whether each removed object is retained, detached or destroyed. When rebuilding content under an overlay, keep the overlay outside the replaced subtree and guard against overlapping transitions. These decisions combine several APIs and belong to a recipe rather than a one-to-one replacement row.

### Particle configuration at the call site

A converted plist is the initial configuration. Trace the active creation call and its subsequent setters before instancing it in gameplay: capacity, texture, position and parent ownership can override the file. In Cocos2d-x 3.16, `ParticleSystemQuad::setTotalParticles` also resets the emission rate to capacity divided by lifetime and resets the system. Preserve both effects; changing only the visible particle limit produces a different emitter. Keep the generated baseline and save usage-specific overrides in editable resources.

For moving emitters, check particles born before and after a parent movement, including their world origins. Check emission during any initial flight wait and removal when the owning flight ends. Numerical particle checks, lifetime checks and rendered frames are separate evidence. Bracket a short animation screenshot with observed state before and after capture; a screenshot utility may wait for layout stability and capture a later frame than its associated state snapshot.

### MotionStreak helper

The particle runtime directory also supplies `motion_streak.gd` (`CocosMotionStreak`). It implements Cocos2d-x 3.16 fast-mode sampling, point fading, strip geometry and UVs. Create a Node2D with this script, assign the source texture, fade time, minimum segment and stroke width, and call `step(delta, point)` each frame. The point uses Godot Y-down coordinates in the helper's local space; keep the helper at the parent's origin when supplying parent-local points. The helper does not schedule itself or decide when to show, hide or remove the effect; preserve those decisions from the source owner, including updates while hidden.

`minimum_segment = -1` uses `stroke / 5`, matching the source sentinel. Ordinary PNG textures use `source_png_premultiplied = true`: the helper caches a texture with the source integer premultiplication before filtering, while retaining ordinary alpha blending. Set it to `false` if the source PNG loader disables premultiplication or the target texture has already been premultiplied. Native optional tests cover the sentinel, all 65,536 channel/alpha combinations and the opt-out; these byte checks do not establish rendered game parity.

Verification is partial: 12 source-function cases at 30/60/120 Hz compare 1,680 frames and 417,692 state values, with a fixed source capacity based on 60 Hz. Observed numeric error is below .000001; byte alpha matches exactly. This is not a guarantee of native pixel parity, arbitrary parent transforms, alternate scheduler ordering or other source versions. The converter distributes the helper but does not translate C++ MotionStreak call sites automatically. Retain `MOTION-STREAK-NOTICE.txt` when distributing it.

Preserve initialization arithmetic as well as update equations: with fade `.4f` and the Director's float interval `1.0f/60`, the float reciprocal promoted to double gives a truncated capacity of 25 points. Substituting the decimal calculation `.4*60+2` gives 26 and changes point retention and UVs. The helper reproduces the interval rounding; update frequency and configured source frequency are separate inputs.

## Validation evidence

The [validation project record](../validation/cocos2dx-2048.md) contains pinned source, target implementation links, application-specific behavior, original validation.cocos2dx.* trace IDs, reproduction and the detailed evidence ledger. Validation projects support bounded claims; they do not define the API hierarchy or establish engine-wide support.
