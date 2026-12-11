extends SceneTree

var checks := 0
var maximum_error := 0.0
var failures: Array[String] = []

func check(passed: bool, label: String) -> void:
	checks += 1
	if not passed:
		failures.append(label)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Burst evidence must use a fresh path")
		quit(2)
		return
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	assert(reference.engine == "3.3.2" and reference.browser_errors.is_empty())
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	for item in game.find_children("Particles", "Node3D", true, false):
		item.automatic = false
		item.clear_particles()
	var emitter = game.get_node("plane01/explode/genericexplosionbigsheet/Particles")
	emitter.settings.loop = false
	emitter.settings.startLifetime = {"mode": 0, "constant": 1.0}
	emitter.settings.rateOverTime = {"mode": 0, "constant": 0.0}
	for key in ["startSpeed", "gravityModifier"]:
		emitter.settings[key] = {"mode": 0, "constant": 0.0}
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
		emitter.settings[key]._enable = false
	for test in reference.cases:
		var dt := PackedByteArray(test.dt_bytes).decode_double(0)
		emitter.restart(false)
		for index in range(test.snapshots.size()):
			emitter.advance(dt)
			var expected: Dictionary = test.snapshots[index]
			var label := "dt=%s step=%s" % [test.dt, index]
			check(absf(emitter.elapsed - expected.time) < 0.000001, label + " clock")
			check(emitter.particles.size() == int(expected.count), label + " count")
			var actual: Array = emitter.particles.duplicate()
			var cohorts: Array = expected.cohorts.duplicate()
			actual.sort_custom(func(a, b): return a.age < b.age)
			cohorts.sort_custom(func(a, b): return a.age < b.age)
			for i in range(mini(actual.size(), cohorts.size())):
				maximum_error = maxf(maximum_error, maxf(absf(actual[i].age - cohorts[i].age), absf(actual[i].lifetime - cohorts[i].lifetime)))
				check(absf(actual[i].age - cohorts[i].age) < 0.000001, label + " age %s" % i)
				check(absf(actual[i].lifetime - cohorts[i].lifetime) < 0.000001, label + " lifetime %s" % i)
	var passed := failures.is_empty()
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"engine": Engine.get_version_info().string,
		"cases": reference.cases.size(), "checks": checks, "failures": failures, "passed": passed, "maximum_error": maximum_error,
		"scope": reference.scope, "source_sha256": FileAccess.get_sha256(args[args.find("--reference") + 1]),
		"runtime_sha256": FileAccess.get_sha256("res://creator_particles.gd")}, "\t"))
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	game.free()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	quit(0 if passed else 1)
