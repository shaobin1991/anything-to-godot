extends SceneTree

const Clock = preload("res://cocos_interval_clock.gd")

func _initialize() -> void:
	create_timer(2.0).timeout.connect(func(): quit(1))
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	assert(reference.source_version == "3.17.2")
	assert(reference.cases.size() == 4)
	var steps := 0
	for case in reference.cases:
		var clock = Clock.new()
		assert(clock.start(case.duration))
		for expected in case.steps:
			var progress: float = clock.advance(expected.delta)
			assert(absf(progress-expected.progress) <= 0.0000001)
			assert(absf(clock.elapsed-expected.elapsed) <= 0.0000001)
			assert(clock.is_finished() == expected.done)
			steps += 1
	var clock = Clock.new()
	assert(is_nan(clock.advance(0.1)))
	assert(not clock.start(-1))
	assert(not clock.start(INF))
	assert(not clock.start(1e50))
	assert(clock.start(0.1))
	assert(is_nan(clock.advance(-1)))
	assert(is_nan(clock.advance(NAN)))
	assert(is_nan(clock.advance(1e50)))
	assert(clock.first_tick and clock.elapsed == 0)
	assert(clock.advance(0.1) < 0.001 and not clock.is_finished())
	assert(not clock.start(-1) and not clock.first_tick)
	assert(clock.advance(0.1) == 1.0 and clock.is_finished())
	assert(clock.start(0) and clock.advance(0) == 1.0)
	print(JSON.stringify({"passed":true,"native_steps":steps,"invalid_input_controls":true,"restart":true}))
	quit()
