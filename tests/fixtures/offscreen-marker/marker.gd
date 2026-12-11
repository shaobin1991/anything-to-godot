extends Node2D

func _physics_process(_delta: float) -> void:
	position.x += 1.0

func _draw() -> void:
	draw_rect(Rect2(0, 0, 60, 40), Color(1, 0, 0))
	draw_rect(Rect2(0, 0, 12, 8), Color(0, 1, 0))
