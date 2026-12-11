extends SceneTree

var failures: Array[String] = []
var checks := 0
var motion_steps := 0
var maximum_motion_errors := {"position": 0.0, "velocity": 0.0, "ultimate_velocity": 0.0}

func vector(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])

func compare_motion(kind: String, actual: Vector3, expected: Array, tick: int) -> void:
	var error := actual.distance_to(vector(expected))
	maximum_motion_errors[kind] = maxf(maximum_motion_errors[kind], error)
	check(error <= 0.00002, "Conditioned motion " + kind + " at tick " + str(tick) + ": " + str(error))

func check(condition: bool, description: String) -> void:
	checks += 1
	if not condition:
		failures.append(description)
		printerr(description)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference_path: String = args[args.find("--reference") + 1]
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Particle validation output must be new")
		quit(2)
		return
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(reference_path))
	assert(reference.engine == "3.3.2" and reference.browser_errors.is_empty())
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	for node in game.find_children("Particles", "Node3D", true, false):
		node.automatic = false
	for sample in reference.visual.particle_samples:
		var emitter = game.get_node(sample.path + "/Particles")
		emitter.restart(false)
		emitter.random.seed = 12345
		for tick in range(1, 61):
			emitter.advance(1.0/60)
			for snapshot in sample.snapshots:
				if int(snapshot.tick) != tick:
					continue
				# The oldest tail particle can die by this time depending on its random lifetime.
				if not (sample.path.ends_with("flame01") and tick == 60):
					check(emitter.particles.size() == int(snapshot.count), sample.path + " count at " + str(tick))
				if not emitter.particles.is_empty():
					var native: CPUParticles3D = emitter.particles[0].node
					check(native.amount == 1 and native.one_shot and native.local_coords and native.fixed_fps == 60, "Native particle configuration")
		check(game.data.physics_gravity == sample.world_gravity, "Source physics world gravity")
		check(emitter.get_meta("creator_particle_gravity").is_equal_approx(Vector3(0, -9.8, 0)), "Particle gravity is independent of physics world gravity")
		check(emitter.emitted > 0 and emitter.particles.size() <= int(emitter.settings._capacity), "Emission and capacity")
		if not emitter.settings.loop:
			for tick in range(300):
				emitter.advance(1.0/60)
			check(emitter.particles.is_empty(), "Non-loop particles expire")
			var emitted: int = emitter.emitted
			emitter.advance(1)
			check(emitter.emitted == emitted, "Non-loop emission stops")
			emitter.restart(false)
			emitter.advance(1.0/60)
			check(emitter.emitted == 4, "Burst state resets on restart")
	var flame = game.get_node("plane01/tailFlame/flame01/Particles")
	flame.get_parent().visible = false
	flame.automatic = true
	flame._process(1.0/60)
	check(flame.particles.is_empty() and not flame.running, "Hidden emitter clears and stops")
	flame.get_parent().visible = true
	flame._process(1.0/60)
	check(flame.running and flame.emitted == 0, "Visible emitter starts a new emission timeline")
	flame.automatic = false
	var parent: Node = flame.get_parent()
	parent.remove_child(flame)
	check(not flame.running, "Pool detachment stops emission timeline")
	parent.add_child(flame)
	flame.automatic = true
	flame._process(1.0/60)
	check(flame.running and flame.emitted == 0, "Pool reinsertion restarts emission timeline")
	flame.automatic = false
	var burst_emitter = game.get_node("plane01/explode/glowparticlesgenericsheet/Particles")
	var capacity: int = burst_emitter.settings._capacity
	burst_emitter.settings._capacity = 2
	burst_emitter.restart(false)
	burst_emitter.advance(0.5)
	check(burst_emitter.particles.size() == 2 and burst_emitter.emitted == 2, "Burst emission respects capacity")
	burst_emitter.settings._capacity = capacity
	for sample in reference.visual.particle_samples:
		if sample.get("motion_trace", []).is_empty():
			continue
		var emitter = game.get_node(sample.path + "/Particles")
		emitter.restart(false)
		emitter.emit_one(1.0/60)
		emitter.burst_times.clear()
		var state: Dictionary = emitter.particles[0]
		check(state.modified_motion and state.node.gravity == Vector3.ZERO and state.node.initial_velocity_max == 0, "Combined motion uses adapter without native double integration")
		check(is_equal_approx(state.age, 1.0/60), "New particle integrates in its birth tick")
		var first: Dictionary = sample.motion_trace[0]
		state.node.position = vector(first.position)
		state.velocity = vector(first.velocity)
		state.age = first.start_lifetime - first.remaining_lifetime
		state.lifetime = first.start_lifetime
		var observed_acceleration := (vector(sample.motion_trace[1].velocity) - vector(first.velocity)) * 60
		var rotation := Quaternion(sample.world_rotation[0], sample.world_rotation[1], sample.world_rotation[2], sample.world_rotation[3])
		check((rotation * observed_acceleration).distance_to(emitter.get_meta("creator_particle_gravity")) < 0.00002, "Original trajectory confirms particle acceleration independently of physics settings")
		for expected in sample.motion_trace.slice(1):
			emitter.advance(1.0/60)
			compare_motion("position", state.node.position, expected.position, int(expected.tick))
			compare_motion("velocity", state.velocity, expected.velocity, int(expected.tick))
			compare_motion("ultimate_velocity", state.ultimate_velocity, expected.ultimate_velocity, int(expected.tick))
			motion_steps += 1
	var result := {"schema_version": 1, "engine": Engine.get_version_info().string, "checks": checks, "failures": failures, "conditioned_motion_steps": motion_steps, "maximum_motion_errors": maximum_motion_errors, "motion_tolerance": 0.00002, "source_sha256": FileAccess.get_sha256(reference_path), "runtime_sha256": FileAccess.get_sha256("res://creator_particles.gd"), "scope": "Native scheduler, bounded counts and motion conditioned on the original first observed particle state; not matching random birth generation or rendering equivalence"}
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify(result, "\t"))
	print("Particle checks: ", checks, "; failures: ", failures.size())
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	game.free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
