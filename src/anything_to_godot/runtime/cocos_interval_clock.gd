class_name CocosIntervalClock
extends RefCounted
## Finite Cocos2d-x 3.17.2 ActionInterval clock; see COCOS_ACTION_NOTICE.txt.
## The caller owns scheduling, interpolation, callbacks and cancellation.

var elapsed := 0.0
var duration := 0.0
var first_tick := true
var configured := false
var _float32 := PackedFloat32Array([0.0])

func _f32(value: float) -> float:
	_float32[0] = value
	return _float32[0]

func start(seconds: float) -> bool:
	if not is_finite(seconds) or seconds < 0.0:
		return false
	var rounded := _f32(seconds)
	if not is_finite(rounded):
		return false
	duration = rounded if rounded != 0.0 else _f32(0.000001)
	elapsed = 0.0
	first_tick = true
	configured = true
	return true

func advance(delta: float) -> float:
	if not configured or not is_finite(delta) or delta < 0.0:
		return NAN
	var rounded := _f32(delta)
	if not is_finite(rounded) or not is_finite(_f32(elapsed + rounded)):
		return NAN
	# Cocos uses float32 accumulation and initializes its first step at epsilon.
	elapsed = _f32(0.000001) if first_tick else _f32(elapsed + rounded)
	first_tick = false
	return clampf(_f32(elapsed / duration), 0.0, 1.0)

func is_finished() -> bool:
	return configured and elapsed >= duration
