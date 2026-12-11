# Creator Web wheel input

English | [简体中文](0040-creator-web-wheel.zh-CN.md)

Status: implemented opt-in runtime adapter for Creator 3.4.2 Web wheel semantics in Godot 4.6.3 Web. Native desktop/device wheel behavior is outside this contract.

## Input and behavior

Creator 3.4.2's Web input maps DOM `deltaY` to scroll Y with a factor of `-5`, without converting `deltaMode`. Godot 4.6.3 maps pixel/line/page deltas to button factors using `0.03`/`0.3`/`1`. The resulting Godot factor does not retain the original delta mode, so one constant multiplier cannot recover all source events. See [versioned definitions and applicability](../docs/migration/cocos-creator-34.md#eventmouse-wheel-values).

`runtime/creator_web_wheel.gd` is a RefCounted helper installed explicitly into the target. It makes no source edits, opens no browser/window and registers no global agent tool. The target owns its lifecycle:

1. Construct and `attach()` after the Web canvas exists. An optional canvas ID selects a specific canvas; otherwise select the first canvas.
2. Call `tag(event)` from the owner's `_input` for all events. On a pressed wheel-button event, consume the corresponding captured DOM record and attach `creator_scroll_y` metadata to that event. Released and unrelated events do not consume records.
3. Use that metadata only in the existing gameplay input route, such as `_unhandled_input`, so UI-consumed wheel events do not become gameplay zoom actions. Keep the original gameplay sensitivity and clamping.
4. Call `detach()` when the owner exits. It removes only its own listener and clears callback/queue references. Repeated attach/detach must not duplicate handlers.

The listener captures finite raw deltas before the engine listener. It does not prevent default, stop propagation or invoke gameplay directly. Horizontal events are consumed too, with zero source scroll Y, preserving alignment for later vertical events. Each helper owns its own callback and FIFO. Above 1024 retained events, flag overflow and stop supplying adapted values until a clean reattachment; never silently use a guessed unit. A wheel event without a matching DOM record reports failure. `attach()`/`tag()` return false outside Web without installing anything.

## Acceptance and limits

Use actual browser WheelEvents and check positive/negative pixel, line and page inputs, consecutive events, horizontal-to-vertical ordering, pressed/released handling and detach/re-attach. Compare source values or gameplay state in the original runtime, not only an algebraic expectation. Retain a wrong-factor control. Synthetic Godot input without a DOM event is outside this adapter's route; native OS input needs a separate mapping.

The [project reference](../docs/validation/creator-projectile.md) records scoped runtime input evidence separately from visual and physics acceptance. No converter automatically installs or binds this helper.
