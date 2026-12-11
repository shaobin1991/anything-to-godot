extends SceneTree

class RandomTape:
	extends RefCounted
	var tape: Array
	var draws: Array = []
	func next() -> float:
		var value: float = tape[draws.size() % tape.size()]
		draws.append(value)
		return value

var checks := 0
var failures: Array[String] = []
var maximum_error := 0.0

func compare(expected, actual, path: String) -> void:
	if expected is Array:
		if not actual is Array or expected.size() != actual.size():
			failures.append(path + ": array mismatch")
			return
		for i in range(expected.size()): compare(expected[i], actual[i], path + "/" + str(i))
	else:
		checks += 1
		var error: float = absf(float(expected) - float(actual))
		maximum_error = maxf(maximum_error, error)
		if not is_finite(error) or error > 0.00002: failures.append(path + ": " + str([expected, actual]))

func vector(value: Vector3) -> Array:
	return [value.x, value.y, value.z]

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	create_timer(60).timeout.connect(func(): quit(2))
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output) and reference.engine in ["3.3.2", "3.4.2"] and not reference.cases.is_empty())
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	if "--particle-scene" in args:
		var resource_path: String = args[args.find("--particle-scene") + 1]
		assert(resource_path.begins_with("res://"), "Particle scene must be inside the selected target")
		game.add_child(load(resource_path).instantiate())
	game.set_process(false)
	for emitter in game.find_children("Particles", "Node3D", true, false):
		emitter.automatic = false
		emitter.clear_particles()
	var observations: Array = []
	for test in reference.cases:
		var emitter = game.get_node(test.path + "/Particles")
		assert(emitter.source_birth_sampling, "Birth sampling requires a supported source version policy")
		var stream := RandomTape.new()
		stream.tape = test.tape
		emitter.random_provider = stream.next
		emitter.settings._shapeModule.radiusThickness = test.radius_thickness
		if test.has("shape_rotation"):
			emitter.settings._shapeModule._rotation = {"x":test.shape_rotation[0], "y":test.shape_rotation[1], "z":test.shape_rotation[2]}
		if test.has("shape_position"):
			emitter.settings._shapeModule._position = {"x":test.shape_position[0], "y":test.shape_position[1], "z":test.shape_position[2]}
		emitter.restart(false)
		emitter.emit_one(1.0 / 60)
		var state: Dictionary = emitter.particles[0]
		var particle: CPUParticles3D = state.node
		var actual := {"start_lifetime":state.lifetime,"position":vector(state.spawn_position),
			"velocity":vector(state.spawn_velocity),"size":[particle.mesh.size.x,particle.mesh.size.y],
			"euler":vector(state.start_euler),"color":[particle.color.r,particle.color.g,particle.color.b,particle.color.a],
			"random_seed":state.random_seed}
		for field in actual: compare(test[field],actual[field],test.name + "/" + field)
		checks += 1
		if stream.draws != test.draws: failures.append(test.name + ": random draw order/count mismatch")
		observations.append({"name":test.name,"actual":actual,"draws":stream.draws})
		emitter.clear_particles()
		emitter.random_provider = Callable()
	var sampler = load("res://creator_particles.gd")
	for sample in reference.pseudo_random: compare(sample.value,sampler.pseudo_random(int(sample.seed)),"pseudo/"+str(sample.seed))
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,
		"passed":failures.is_empty(),"cases":reference.cases.size(),"checks":checks,"maximum_error":maximum_error,
		"failures":failures,"observations":observations,"scope":reference.scope},"\t"))
	for audio in game.find_children("*","AudioStreamPlayer",true,false): audio.stop()
	game.free()
	sampler = null
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline: await process_frame
	quit(0 if failures.is_empty() else 1)
