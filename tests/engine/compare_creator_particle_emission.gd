extends SceneTree

var checks := 0
var maximum_error := 0.0
var failures: Array[String] = []

func check(passed: bool, description: String) -> void:
	checks += 1
	if not passed:
		failures.append(description)

func compare(actual: float, expected: float, description: String) -> void:
	var error := absf(actual - expected)
	maximum_error = maxf(maximum_error, error)
	check(is_finite(error) and error <= 0.000001, description + ": " + str([actual, expected]))

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output) and reference.engine == "3.4.2")
	assert(not reference.cases.is_empty())
	var preset = load(args[args.find("--particle-scene") + 1]).instantiate()
	var emitter = preset.get_node(args[args.find("--emitter-path") + 1])
	emitter.get_parent().remove_child(emitter)
	preset.free()
	emitter.transform = Transform3D.IDENTITY
	var holder := Node3D.new()
	holder.add_child(emitter)
	var settings: Dictionary = emitter.get_meta("creator_particle_settings").duplicate(true)
	settings.playOnAwake = false
	settings.simulationSpeed = 1.0
	settings.startSize3D = false
	settings.startRotation3D = false
	settings.renderer._renderMode = 0
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule", "_forceOvertimeModule", "_limitVelocityOvertimeModule"]:
		settings[key]._enable = false
	for key in ["startDelay", "rateOverDistance", "startSpeed", "gravityModifier", "startRotationZ"]:
		settings[key] = {"mode": 0, "constant": 0.0}
	for key in ["startSizeX", "startSizeY", "startSizeZ"]:
		settings[key] = {"mode": 0, "constant": 1.0}
	settings.loop = false
	settings.bursts = []
	emitter.set_meta("creator_particle_settings", settings)
	root.add_child(holder)
	emitter.random_provider = func(): return 0.13
	var snapshots := 0
	var observations: Array = []
	for test in reference.cases:
		var config: Dictionary = test.configuration
		settings.loop = config.loop
		settings.duration = config.duration
		settings._capacity = config.capacity
		settings.startLifetime = config.lifetime.duplicate(true)
		settings.rateOverTime = config.rate.duplicate(true)
		settings.bursts = config.bursts.duplicate(true)
		for key in ["startSpeed", "startRotationZ"]: settings[key] = {"mode": 0, "constant": 0.0}
		settings.startSizeX = {"mode": 0, "constant": 1.0}
		for key in config.get("birth", {}): settings[key] = config.birth[key].duplicate(true)
		emitter.restart(false)
		var frames: Array = []
		for index in test.snapshots.size():
			var tick: int = index + 1
			var action: String = config.get("actions", {}).get(str(tick), "")
			if action == "clear": emitter.clear_particles()
			if action == "restart": emitter.restart(false)
			var accepted_before: int = emitter.emitted
			emitter.advance(PackedByteArray(config.delta_bytes[index]).decode_double(0))
			var expected: Dictionary = test.snapshots[index]
			var label: String = config.name + "/" + str(tick)
			check(emitter.particles.size() == int(expected.count), label + ": count")
			var expected_accepted := 0
			for event in test.calls:
				if int(event.tick) == tick: expected_accepted += int(event.accepted)
			var accepted: int = emitter.emitted - accepted_before
			check(accepted == expected_accepted, label + ": accepted births")
			var actual: Array = []
			for state in emitter.particles:
				actual.append({"age": state.age, "lifetime": state.lifetime, "birth_speed": state.birth_velocity.length(), "birth_size": state.node.mesh.size.x, "birth_angle": state.start_euler.z})
			var cohorts: Array = expected.cohorts.duplicate(true)
			for state in actual:
				if cohorts.is_empty(): break
				var closest := 0
				var best_error := INF
				for i in cohorts.size():
					var error := 0.0
					for field in state:
						error = maxf(error, absf(float(state[field]) - float(cohorts[i][field])))
					if error < best_error:
						best_error = error
						closest = i
				var matched: Dictionary = cohorts.pop_at(closest)
				for field in state:
					compare(state[field], matched[field], label + ": " + field)
			frames.append({"tick": tick, "count": actual.size(), "accepted": accepted, "cohorts": actual})
			snapshots += 1
		observations.append({"name": config.name, "snapshots": frames})
	emitter.clear_particles()
	emitter.random_provider = Callable()
	holder.free()
	await process_frame
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"passed": failures.is_empty(), "checks": checks, "maximum_error": maximum_error, "failures": failures, "cases": reference.cases.size(), "snapshots": snapshots, "observations": observations, "scope": reference.scope}, "\t"))
	quit(0 if failures.is_empty() else 1)
