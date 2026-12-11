extends AnimationPlayer

var first_update := false

func _enter_tree() -> void:
	callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	if not animation_started.is_connected(_started):
		animation_started.connect(_started)

func _started(_animation: StringName) -> void:
	first_update = true
	advance(0)

func _process(delta: float) -> void:
	if not is_playing():
		return
	# Creator 3.3.2 samples the first update at zero before accumulating delta.
	if first_update:
		first_update = false
	else:
		advance(delta)
