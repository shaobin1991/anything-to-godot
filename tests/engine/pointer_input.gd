extends RefCounted
## Replay a single left pointer in viewport-local coordinates; caller controls frame timing.
var viewport: Viewport
var held := false
var cursor := Vector2.ZERO
func _init(target: Viewport):
 viewport = target
 viewport.notify_mouse_entered()
func dispatch(point: Vector2, pressed: bool):
 var motion := InputEventMouseMotion.new()
 motion.position = point
 motion.global_position = point
 motion.relative = point - cursor
 motion.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0
 viewport.push_input(motion, true)
 cursor = point
 if held != pressed:
  var button := InputEventMouseButton.new()
  button.position = point
  button.global_position = point
  button.button_index = MOUSE_BUTTON_LEFT
  button.pressed = pressed
  button.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0
  viewport.push_input(button, true)
 held = pressed
