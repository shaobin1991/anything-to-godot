extends SceneTree

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output) and reference.engine in ["3.3.2", "3.4.2"])
	var sampler = load("res://creator_particles.gd").new()
	var checks := 0
	var maximum_error := 0.0
	var failures: Array[String] = []
	for test in reference.cases:
		for sample in test.samples:
			var actual: float = sampler.evaluate(test.configuration, sample.time, 0.5)
			var error := absf(actual - float(sample.value))
			checks += 1
			maximum_error = maxf(maximum_error, error)
			if not is_finite(error) or error > 0.00002:
				failures.append(test.name + "/" + str(sample.time) + ": " + str([actual, sample.value]))
	sampler.free()
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"passed": failures.is_empty(), "checks": checks, "maximum_error": maximum_error, "failures": failures, "scope": reference.scope}, "\t"))
	quit(0 if failures.is_empty() else 1)
