extends Node

enum Backend { STUB, MOCK }
enum MockOutcome { COMPLETED, FAILED, CANCELLED }

@export var backend: Backend = Backend.STUB
@export var mock_available := true
@export var mock_outcome: MockOutcome = MockOutcome.COMPLETED

var _busy := false
var _generation := 0

func is_ad_available(placement: String) -> bool:
	return not placement.is_empty() and backend == Backend.MOCK and mock_available and not _busy

func show_rewarded_video(placement: String, callback: Callable) -> void:
	var simulated := backend == Backend.MOCK
	var result := {"placement": placement, "backend": "mock" if simulated else "stub",
		"simulated": simulated, "status": "unsupported", "reward_earned": false}
	var accepted := false
	if placement.is_empty():
		result.status = "invalid_placement"
	elif _busy:
		result.status = "busy"
	elif simulated:
		if not mock_available:
			result.status = "unavailable"
		else:
			result.status = ["completed", "failed", "cancelled"][mock_outcome]
			result.reward_earned = mock_outcome == MockOutcome.COMPLETED
			accepted = true
			_busy = true
	print("[anything-to-godot][ad-", result.backend, "] ", placement, ": ", result.status)
	_complete.call_deferred(callback, result, _generation, accepted)

func _complete(callback: Callable, result: Dictionary, generation: int, accepted: bool) -> void:
	if generation != _generation or is_queued_for_deletion():
		return
	if accepted:
		_busy = false
	if not callback.is_valid():
		return
	var owner = callback.get_object()
	if owner is Node and (owner.is_queued_for_deletion() or not owner.is_inside_tree()):
		return
	callback.call(result)

func _exit_tree() -> void:
	_generation += 1
	_busy = false
