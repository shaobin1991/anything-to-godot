extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output) and reference.engine == "3.4.2")
	var fixture = load("res://emission-fixture.tscn").instantiate()
	root.add_child(fixture)
	var failures: Array[String] = []
	var checks := 0
	var frames := 0
	var maximum_error := 0.0
	await process_frame
	for test in reference.cases:
		if test.configuration.get("drive", "") != "director": continue
		fixture.case_json = JSON.stringify(test.configuration)
		var accepted := 0
		for expected in test.snapshots:
			await process_frame
			var actual: Dictionary = fixture.case_state
			for event in test.calls:
				if int(event.tick) == int(expected.tick): accepted += int(event.accepted)
			checks += 2
			if actual.count != int(expected.count): failures.append(test.configuration.name + ": count at " + str(expected.tick))
			if actual.accepted != accepted: failures.append(test.configuration.name + ": accepted at " + str(expected.tick))
			var remaining: Array = expected.cohorts.duplicate(true)
			for state in actual.cohorts:
				if remaining.is_empty(): break
				var best := 0
				var best_error := INF
				for index in remaining.size():
					var error := maxf(absf(state.age - remaining[index].age), absf(state.lifetime - remaining[index].lifetime))
					if error < best_error:
						best_error = error
						best = index
				remaining.remove_at(best)
				checks += 1
				maximum_error = maxf(maximum_error, best_error)
				if not is_finite(best_error) or best_error > 0.000001: failures.append(test.configuration.name + ": cohort at " + str(expected.tick))
			frames += 1
	fixture.free()
	await process_frame
	if frames == 0:
		failures.append("Reference contains no Director-frame cases")
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"passed": failures.is_empty(), "frames": frames, "checks": checks, "maximum_error": maximum_error, "failures": failures, "scope": "Actual process frames after explicit play; use stock --fixed-fps 60; no pixel or activation-phase acceptance"}, "\t"))
	quit(0 if failures.is_empty() else 1)
