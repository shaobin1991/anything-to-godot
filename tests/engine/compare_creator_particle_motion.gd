extends SceneTree

var failures: Array[String] = []
var checks := 0
var maximum_error := 0.0

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures.append(description)

func compare(actual: float, expected: float, description: String) -> void:
	var error := absf(actual - expected)
	maximum_error = maxf(maximum_error, error)
	check(is_finite(error) and error <= 0.00002, description + ": " + str([actual, expected]))

func constant(value: float) -> Dictionary:
	return {"mode": 0, "constant": value}

func ranged(low: float, high: float) -> Dictionary:
	return {"mode": 3, "constantMin": low, "constantMax": high}

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output) and reference.engine == "3.4.2" and not reference.cases.is_empty())
	var preset = load(args[args.find("--particle-scene") + 1]).instantiate()
	var emitter = preset.get_node(args[args.find("--emitter-path") + 1])
	emitter.get_parent().remove_child(emitter)
	preset.free()
	var holder := Node3D.new()
	holder.add_child(emitter)
	emitter.transform = Transform3D.IDENTITY
	var settings: Dictionary = emitter.get_meta("creator_particle_settings").duplicate(true)
	settings.playOnAwake = false
	settings.loop = false
	settings.bursts = []
	settings.simulationSpeed = 1.0
	settings.duration = 10.0
	settings.startRotation3D = false
	settings.startSize3D = false
	settings.renderer._renderMode = 0
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule", "_forceOvertimeModule", "_limitVelocityOvertimeModule"]:
		settings[key]._enable = false
	for key in ["rateOverTime", "rateOverDistance", "startRotationZ"]:
		settings[key] = constant(0)
	for key in ["startSizeX", "startSizeY", "startSizeZ"]:
		settings[key] = constant(1)
	settings.startSpeed = constant(2.5)
	settings._velocityOvertimeModule._enable = true
	settings._velocityOvertimeModule.space = 1
	settings._velocityOvertimeModule.x = ranged(0.25, 0.75)
	settings._velocityOvertimeModule.y = ranged(-0.5, 0.25)
	settings._velocityOvertimeModule.z = ranged(-0.3, 0.7)
	settings._velocityOvertimeModule.speedModifier = ranged(0.5, 1.5)
	emitter.set_meta("creator_particle_settings", settings)
	root.add_child(holder)
	check(emitter.source_birth_sampling, "Version-scoped birth sampler")
	check(emitter.get_meta("creator_particle_gravity").is_equal_approx(Vector3(0, -9.8, 0)), "Particle gravity baseline")
	var snapshots := 0
	var actual_cases: Array = []
	for test in reference.cases:
		emitter.clear_particles()
		var q: Array = test.quaternion
		holder.basis = Basis(Quaternion(q[0], q[1], q[2], q[3]))
		settings.startLifetime = constant(test.lifetime)
		settings.gravityModifier = constant(test.gravity)
		settings._velocityOvertimeModule.x = ranged(0.25, 0.75)
		settings._velocityOvertimeModule.speedModifier = ranged(0.5, 1.5)
		for key in test.velocity_curves:
			settings._velocityOvertimeModule[key] = test.velocity_curves[key].duplicate(true)
		var draws: Array = []
		emitter.random_provider = func():
			draws.append(test.uniform)
			return float(test.uniform)
		emitter.restart(false)
		emitter.emit_one(float(test.deltas[0]))
		check(draws == test.draws, test.name + ": random consumption")
		check(emitter.particles[0].modified_motion, test.name + ": adapter branch")
		check(emitter.particles[0].node.gravity == Vector3.ZERO and emitter.particles[0].node.initial_velocity_min == 0, test.name + ": native integration disabled")
		var actual_frames: Array = []
		for index in test.snapshots.size():
			if index > 0:
				emitter.advance(float(test.deltas[index]))
			var expected: Dictionary = test.snapshots[index]
			var count: int = emitter.particles.size()
			var actual := {"tick": index + 1, "count": count}
			check(count == int(expected.count), test.name + "/" + str(index) + ": count")
			if count == 1 and int(expected.count) == 1:
				var state: Dictionary = emitter.particles[0]
				for field in ["position", "velocity", "ultimate_velocity"]:
					var value: Vector3 = state.node.position if field == "position" else state[field]
					actual[field] = [value.x, value.y, value.z]
					for axis in 3:
						compare(value[axis], float(expected[field][axis]), test.name + "/" + str(index) + "/" + field + "/" + str(axis))
				actual.age = state.age
				actual.lifetime = state.lifetime
				compare(state.age, expected.age, test.name + ": age")
				compare(state.lifetime, expected.lifetime, test.name + ": lifetime")
			actual_frames.append(actual)
			snapshots += 1
		actual_cases.append({"name": test.name, "snapshots": actual_frames})
	emitter.clear_particles()
	emitter.random_provider = Callable()
	holder.free()
	await process_frame
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"passed": failures.is_empty(), "cases": reference.cases.size(), "snapshots": snapshots, "checks": checks, "maximum_error": maximum_error, "failures": failures, "observations": actual_cases, "scope": reference.scope}, "\t"))
	quit(0 if failures.is_empty() else 1)
