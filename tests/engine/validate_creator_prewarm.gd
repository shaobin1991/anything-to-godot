extends SceneTree

var failures: Array[String] = []
var checks := 0

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)
		printerr(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference_path: String = args[args.find("--reference") + 1]
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Prewarm validation output must be new")
		quit(2)
		return
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(reference_path))
	assert(reference.initial.engine == "3.3.2" and reference.browser_errors.is_empty())
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	for item in game.find_children("Particles", "Node3D", true, false):
		item.automatic = false
		item.clear_particles()
	var emitter = game.get_node("plane01/tailFlame/flame01/Particles")
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
		emitter.settings[key]._enable = false
	emitter.settings.bursts.clear()
	for key in ["startSpeed", "gravityModifier"]:
		emitter.settings[key] = {"mode": 0, "constant": 0.0}
	for test in reference.cases:
		emitter.settings.loop = test.loop
		emitter.settings.duration = test.duration
		emitter.settings.simulationSpeed = test.speed
		emitter.settings.startLifetime = {"mode": 0, "constant": test.lifetime}
		emitter.settings.rateOverTime = {"mode": 0, "constant": test.rate}
		emitter.restart(true)
		var label := "duration=%s speed=%s lifetime=%s loop=%s" % [test.duration, test.speed, test.lifetime, test.loop]
		check(emitter.particles.size() == int(test.state.count), "Prewarm count " + label)
		if not test.loop:
			continue
		check(is_equal_approx(emitter.elapsed, test.state.elapsed), "Prewarm elapsed " + label)
		var ages: Array = []
		var lifetimes: Array = []
		for particle in emitter.particles:
			ages.append(particle.age)
			lifetimes.append(particle.lifetime)
		ages.sort()
		lifetimes.sort()
		var expected_ages: Array = test.state.get("ages", []).duplicate()
		var expected_lifetimes: Array = test.state.get("lifetimes", []).duplicate()
		expected_ages.sort()
		expected_lifetimes.sort()
		check(ages == expected_ages, "Prewarm age cohorts " + label)
		check(lifetimes == expected_lifetimes, "Prewarm lifetimes " + label)
	var report := {"checks": checks, "failures": failures, "cases": reference.cases.size(), "source_sha256": FileAccess.get_sha256(reference_path), "runtime_sha256": FileAccess.get_sha256("res://creator_particles.gd"), "scope": "Stationary constant-rate prewarm cohorts and lifetime expiry; no random or moving prewarm equivalence"}
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify(report, "\t"))
	print("Prewarm checks: ", checks, "; failures: ", failures.size())
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	game.free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
