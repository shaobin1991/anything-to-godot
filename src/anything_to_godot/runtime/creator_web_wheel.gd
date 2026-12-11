extends RefCounted

const SOURCE_SCROLL_Y = &"creator_scroll_y"
const MAX_PENDING = 1024
var canvas: JavaScriptObject
var callback: JavaScriptObject
var pending: Array[float] = []
var overflow := false

func attach(canvas_id: String = "") -> bool:
	if not OS.has_feature("web"):
		return false
	if canvas != null:
		return true
	var document = JavaScriptBridge.get_interface("document")
	canvas = document.querySelector("canvas") if canvas_id.is_empty() else document.getElementById(canvas_id)
	if canvas == null:
		push_error("Creator wheel adapter requires an existing canvas")
		return false
	callback = JavaScriptBridge.create_callback(_capture)
	canvas.addEventListener("wheel", callback, true)
	return true

func _capture(arguments: Array) -> void:
	if overflow:
		return
	var raw_delta: float = arguments[0].deltaY
	var horizontal: float = arguments[0].deltaX
	if raw_delta == 0.0 and horizontal == 0.0:
		return
	if not is_finite(raw_delta) or not is_finite(horizontal) or pending.size() >= MAX_PENDING:
		overflow = true
		pending.clear()
		push_error("Creator wheel input overflow or invalid delta; detach and reattach before reuse")
		return
	pending.append(-5.0 * raw_delta)

func tag(event: InputEvent) -> bool:
	if not OS.has_feature("web") or canvas == null or not event is InputEventMouseButton or not event.pressed:
		return false
	if event.button_index not in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN, MOUSE_BUTTON_WHEEL_LEFT, MOUSE_BUTTON_WHEEL_RIGHT]:
		return false
	if overflow or pending.is_empty():
		push_error("Creator wheel event has no usable DOM record")
		return false
	event.set_meta(SOURCE_SCROLL_Y, pending.pop_front())
	return true

func detach() -> void:
	if canvas != null and callback != null:
		canvas.removeEventListener("wheel", callback, true)
	canvas = null
	callback = null
	pending.clear()
	overflow = false
