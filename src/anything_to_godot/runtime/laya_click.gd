# Bounded LayaAir 3.1.4 CLICK tracking; callers reset tokens when controls disappear.
extends RefCounted

var threshold: float = 10.0
var _target := ""
var _origin := Vector2.ZERO
var _cancelled := false

func reset() -> void:
	_target = ""
	_cancelled = false

func press(target: String, point: Vector2) -> void:
	reset()
	if not is_finite(threshold) or threshold < 0.0:
		push_error("Click threshold must be finite and nonnegative")
		return
	_target = target
	_origin = Vector2(floorf(point.x + 0.5), floorf(point.y + 0.5))

func motion(point: Vector2) -> void:
	point = Vector2(floorf(point.x + 0.5), floorf(point.y + 0.5))
	if not _target.is_empty() and (absf(point.x - _origin.x) > threshold or absf(point.y - _origin.y) > threshold):
		_cancelled = true

func release(point: Vector2) -> String:
	motion(point)
	var target := _target if not _cancelled else ""
	reset()
	return target
