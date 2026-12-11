# LayaAir API and behavior mappings

English | [简体中文](layaair.zh-CN.md)

Legacy 1.7.19.1beta .ui projects have a [separate schema adapter](../laya-legacy-ui.md) that reuses the static writer. It does not extend the 3.x API verification claims below. Version-specific normalization/rounding remains separate; inferred skin/frame size must be resolved before anchor offsets in either schema.

Scope: LayaAir 3.1.4 for the explicitly scoped UI/timing entries below, and the official LayaAir source at commit `cee668349119fd9a94e707c8c12152e84d520da7`, whose package declares `3.4.1`, and Godot 4.6.3. These rules guide agent-authored migration; offline inspection and bounded static drafts are available through [the LayaAir tools](../laya-inspection.md), while general TypeScript gameplay translation is not implemented. Other revisions require their own checks.

## Application and timing

### Laya.init — asynchronous initialization

ID: `layaair.app.init`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for initialization of the reference sample.

Wait for [Laya.init](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/Laya.ts) before creating engine-dependent display objects. Map initialization to scene construction and [_ready](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-ready); preserve asynchronous loading dependencies separately. This is a lifecycle recipe, not a promise that all Laya initialization callbacks match Godot callback order.

### Timer.frameLoop and Timer.loop — frames, milliseconds and missed intervals

ID: `layaair.timer.frame-ms`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for scale 1, `frameLoop(1)` and `loop(3000)` with default catch-up behavior.

The pinned [Timer](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/utils/Timer.ts) distinguishes frame counts from milliseconds. For source motion expressed per frame, use one update per Godot [_process](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-private-method-process) callback; multiplying the movement by delta changes the behavior. Frame-dependent speed is preserved, including its frame-rate dependence.

For elapsed-time callbacks, convert Godot delta seconds to milliseconds. The source's default repeating timer invokes once after a delayed frame and advances its deadline; it does not necessarily replay every missed interval. Preserve callback registration order when an animation update and food-generation callback are due together. A native [Timer](https://docs.godotengine.org/en/4.6/classes/class_timer.html) is a candidate replacement only after comparing its deadline, catch-up and callback phase for the actual use. Non-unit scales, pause/resume and `jumpFrame=true` are outside this validation.

## Display and transforms

### Sprite position, rotation and graphics — local geometry

ID: `layaair.sprite.transform-2d`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for unscaled, unskewed sample geometry.

The source [Sprite](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Sprite.ts) stores rotation in degrees. [Node2D](https://docs.godotengine.org/en/4.6/classes/class_node2d.html) offers `rotation_degrees`, while drawing transforms take radians. Keep the sample's local pixel coordinates, positive X right and positive Y down. Reproduce drawing offsets independently of the declared width/height: a sprite's logical size need not equal its painted bounds. Pivot, skew, scale and stage-adaptation modes need separate mappings.

### Node.addChildAt and Node.removeChild — parent and order

ID: `layaair.node.parent-order`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for front insertion, draw order and wrong-parent removal.

Map [Node.addChildAt](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Node.ts) to [Node.add_child and move_child](https://docs.godotengine.org/en/4.6/classes/class_node.html#class-node-method-move-child), checking effective draw order and Z settings. Calling `removeChild` on a node that is not the child's parent leaves the child in place in the pinned source. Preserve that result with a parent check rather than unconditionally freeing the object. Removal, detachment and destruction are distinct operations.

## Interaction and numeric state

### Sprite.hitTestPoint — global point and half-open local rectangle

ID: `layaair.hittest.half-open`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for untranslated parent containers and axis-aligned explicitly sized food sprites.

[Sprite.hitTestPoint](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/display/Sprite.ts) converts the global point into local coordinates. The pinned [Rectangle.contains](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/maths/Rectangle.ts) includes the left/top edges and excludes right/bottom. Godot [Rect2.has_point](https://docs.godotengine.org/en/4.6/classes/class_rect2.html#class-rect2-method-has-point) follows the same edge convention. Map coordinates before testing. Custom hit areas, nested transformed parents and painted bounds require additional checks.

### Mouse events — event coordinates and canvas transforms

ID: `layaair.input.event-coordinates`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for the reference's pointer/menu paths and a translated/scaled canvas check.

Preserve event-derived stage coordinates when adapting source mouse callbacks. Godot [InputEventMouse.position](https://docs.godotengine.org/en/4.6/classes/class_inputeventmouse.html#class-inputeventmouse-property-position) is viewport-relative in `_input` and `_unhandled_input`, and Control-local in `_gui_input`. For a receiver in the same canvas as its hit-tested sprites, map the viewport point with `get_canvas_transform().affine_inverse() * event.position`, then use the sprite's local transform for bounds. Cache motion/button event positions for event-driven cursors. Polling the physical desktop pointer during an injected event can yield a different position; pointer injection does not move that desktop pointer. Use the appropriate layer/viewport transform for other CanvasLayers or SubViewports. Captured mouse mode requires relative motion instead; see [mouse coordinates](https://docs.godotengine.org/en/4.6/tutorials/inputs/mouse_and_input_coordinates.html). The [native regression](../../tests/engine/validate_mouse_event_coordinates.gd) rejects using the raw viewport point as a canvas point. Keep OS-device acceptance separate.

### CLICK — release phase and drag cancellation

ID: `layaair.click.phase-cancel`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for the pinned 3.1.4 reference's stable menu controls and no-scale stage.

[InputManager 3.1.4](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/events/InputManager.ts) dispatches `MOUSE_DOWN` on press and `CLICK` after release. It rounds stage coordinates, and cancels a click once either axis moves more than `clickTestThreshold` (default 10), even if the pointer returns. Holding alone does not activate a click or impose a timeout. An active original press target can receive the click; requiring the release target to match changes that behavior. Keep immediate hit actions separate from menu click activation.

The optional [tracker](../../src/anything_to_godot/runtime/laya_click.gd) takes stage-coordinate points and opaque control tokens. Feed every motion and release, use the source threshold, and reset tokens when the scene/control changes. [Native checks](../../tests/engine/validate_laya_click.gd) cover release, cancellation, threshold and reset. Reference comparisons separately exercise held menus, out-and-back cancellation, release activation and immediate mole hits. This helper does not implement bubbling, ancestor fallback, double-clicks, multi-touch or arbitrary scaling; adapt and verify those separately. Godot [BaseButton.action_mode](https://docs.godotengine.org/en/4.6/classes/class_basebutton.html#class-basebutton-property-action-mode) selects press/release activation, but alone does not establish these source drag/target semantics.

### Accelerator CHANGE — device values versus desktop simulation

ID: `layaair.input.acceleration`. Basis: `official-definition` and `runtime-observed` for controlled event values. Verification: `partial`.

The sample subscribes to [Accelerator](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/device/motion/Accelerator.ts) and consumes acceleration including gravity. Godot [Input.get_accelerometer](https://docs.godotengine.org/en/4.6/classes/class_input.html#class-input-method-get-accelerometer) is a device-side candidate, not a verified replacement: platform support, permissions, units and orientation must be matched. Desktop arrow keys may explicitly simulate these values. Simulated telemetry does not establish physical sensor equivalence.

### TypeScript number — avoid premature float32 state

ID: `layaair.number.state`. Basis: `document-derived` and `runtime-observed`. Verification: `verified-in-scope` for the reference's trigonometric following chain.

Preserve double-precision scalar state while adapting JavaScript/TypeScript calculations. Godot [float](https://docs.godotengine.org/en/4.6/classes/class_float.html) uses 64-bit precision; standard-build [Vector2](https://docs.godotengine.org/en/4.6/classes/class_vector2.html) components use 32-bit precision. Converting intermediate gameplay state into Vector2 can introduce extra rounding. Convert to rendering vectors at the drawing boundary when strict numeric comparison matters. Retain the source's operation order before deciding that a numeric discrepancy is harmless.

## Validation and remaining scope

The [official snake reference record](../validation/laya-snake.md) describes the fixed input, trace comparison, failing controls and initial-image tolerance. The rules are reusable within their preconditions; the reference port is external and agent-authored. Bounded scene/UI drafts are described in [the LayaAir tools](../laya-inspection.md); [the multi-scene reference](../validation/laya-hitmole.md) records additional agent adaptation and checks. General asset loading, physics and arbitrary TypeScript gameplay remain outside automatic conversion.

## Version-specific UI and scheduling

### Clip — frame size and padding

ID: `layaair.clip.version-grid`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for count-based horizontal frames in 3.1.4 and static fixture output for 3.4.1.

[3.1.4 Clip](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/ui/Clip.ts) rounds count-based frame dimensions up; [3.4.1 Clip](https://github.com/layabox/LayaAir/blob/cee668349119fd9a94e707c8c12152e84d520da7/src/layaAir/laya/ui/Clip.ts) rounds down and distinguishes `clipBySize`. For a 178-pixel atlas split into ten columns, preserve the old 18-pixel logical frame width, including the last frame's two transparent pixels. Use [AtlasTexture.margin](https://docs.godotengine.org/en/4.6/classes/class_atlastexture.html#class-atlastexture-property-margin) for padding. A floor-based crop shifts digits and changes their scale. The static drafter rejects unsupported initial indices and ambiguous unknown-version grids. Full Clip playback remains adaptation work.

### Timer.pause and Tween — separate clocks

ID: `layaair.timer.tween-pause`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for 3.1.4 scale-one Timer and the reference's back-eased mole motions.

[Timer](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/utils/Timer.ts) pauses callback time while [Tween](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/utils/Tween.ts) derives elapsed time from Browser.now. After a global Timer pause, callbacks stop; resuming can advance the tween pose by the paused wall-clock duration. Model callback deadlines and tween elapsed time separately. A single paused Godot Timer or Tween does not establish equivalence. Controlled clock checks cover rise, hold, fall and pause/resume; arbitrary easing, time scaling and platform scheduling remain unverified.

### Scene exported variables — duplicate names

ID: `layaair.scene.exported-binding`. Basis: `source-inspection` and `runtime-observed`. Verification: `verified-in-scope` for the pinned 3.1.4 reference hierarchy.

Check [HierarchyParser](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/loaders/HierarchyParser.ts) and actual scene instances before wiring `_$var` references. The reference exports two `GameOver` nodes: the runtime resolves the later Image, not the first Box. Preserve every source ID and report duplicates. The static draft leaves winner selection to native verification; arbitrary parser orders and prefab overrides are not accepted by this observation.

### Stage no-scale — design canvas and browser margins

ID: `layaair.stage.noscale-center`. Basis: `official-definition` and `runtime-observed`. Verification: `verified-in-scope` for the reference's centered 800 × 600 stage at 800 × 600 and 1000 × 800 browser sizes.

[Stage](https://github.com/layabox/LayaAir/blob/v3.1.4/src/layaAir/laya/display/Stage.ts) distinguishes scale and alignment modes. For this no-scale configuration, retain an 800 × 600 canvas, centered without stretching, and the page's white outer area. In Godot Web, configure canvas resize policy and CSS as well as project stretch settings; changing the scene alone can still stretch the exported canvas. Other scale modes, smaller viewports and mobile orientation require separate acceptance.
