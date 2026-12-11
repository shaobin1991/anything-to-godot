extends SceneTree

class Receiver extends Node2D:
	var observed := Vector2.INF
	func _input(event: InputEvent) -> void:
		if event is InputEventMouseButton:
			observed = get_canvas_transform().affine_inverse() * event.position

func _initialize() -> void:
	call_deferred("check")

func check() -> void:
	var receiver := Receiver.new()
	receiver.position = Vector2(70, 20)
	root.add_child(receiver)
	root.canvas_transform = Transform2D(0.0, Vector2(40, 30)).scaled(Vector2(2, 2))
	var expected := Vector2(100, 60)
	var event := InputEventMouseButton.new()
	event.position = root.canvas_transform * expected
	event.global_position = event.position
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = true
	root.push_input(event, true)
	var passed := receiver.observed.is_equal_approx(expected)
	var negative_rejected := not event.position.is_equal_approx(expected)
	print(JSON.stringify({"passed": passed and negative_rejected,
		"scope": "Injected viewport event transformed to canvas coordinates; no OS pointer polling",
		"negative_raw_viewport_rejected": negative_rejected}))
	quit(0 if passed and negative_rejected else 1)
