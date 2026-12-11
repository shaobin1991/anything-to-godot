extends RefCounted


static func all_released(references: Array) -> bool:
	for reference in references:
		if reference.get_ref() != null:
			return false
	return true


static func wait_for_release(tree: SceneTree, references: Array, timeout_ms: int = 1000) -> bool:
	assert(timeout_ms >= 0)
	var deadline := Time.get_ticks_msec() + timeout_ms
	# Keep temporary strong references out of the suspended coroutine.
	while not all_released(references):
		if Time.get_ticks_msec() >= deadline:
			return false
		OS.delay_msec(2)
		await tree.process_frame
	return true
