extends SceneTree

var checks := 0
var failures: Array[String] = []

func check(condition: bool, label: String) -> void:
	checks += 1
	if not condition:
		failures.append(label)

func _initialize() -> void:
	call_deferred("validate")

func validate() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[args.find("--output") + 1]
	var definitions: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://expected.json"))
	for name in definitions:
		var source: Dictionary = definitions[name]
		var scene := load("res://effects/%s.tscn" % name) as PackedScene
		check(scene != null, name + ": scene loads")
		if scene == null:
			continue
		var emitter = scene.instantiate()
		emitter.autoplay = false
		emitter.auto_remove = false
		emitter.use_fixed_seed = true
		root.add_child(emitter)
		emitter.set_process(false)
		var origin := Vector2(source.sourcePositionx, -source.sourcePositiony)
		check(emitter.position.is_equal_approx(origin), name + ": authored origin")
		check(emitter.preset.source_position.is_equal_approx(origin), name + ": preset origin")
		var constructed = CocosParticles.from_preset(emitter.preset)
		check(constructed.position.is_equal_approx(origin), name + ": constructor origin")
		constructed.free()
		var config: Dictionary = emitter.preset.to_config()
		for key in source:
			if config.has(key) and (source[key] is float or source[key] is int):
				var expected := float(source[key])
				check(absf(float(config[key]) - expected) <= maxf(0.000001, absf(expected) * 0.000001), name + ": " + key)
		emitter.emitting = true
		for tick in 120:
			emitter.step(1.0 / 60.0)
			check(emitter.particles.size() <= emitter.preset.max_particles, name + ": capacity")
			for particle in emitter.particles:
				var finite_color := true
				for channel in 4:
					finite_color = finite_color and is_finite(particle.color[channel])
				if not particle.position.is_finite() or not particle.velocity.is_finite() or not is_finite(particle.ttl) or not is_finite(particle.size) or not is_finite(particle.rotation) or not finite_color:
					failures.append(name + ": nonfinite particle at tick " + str(tick))
					break
		emitter.free()
	var bounds := CocosParticlePreset.new()
	bounds.max_particles = 5000
	bounds.lifetime = 120.0
	check(bounds.max_particles == 5000, "capacity above editor hint is preserved")
	check(bounds.lifetime == 120.0, "lifetime above editor hint is preserved")
	bounds.lifetime = 0.0001
	check(bounds.lifetime == 0.0001, "positive sub-millisecond lifetime is preserved")
	bounds.position_variance = Vector2(-8, 3)
	check(bounds.position_variance == Vector2(-8, 3), "signed position variance is preserved")
	for property in ["lifetime_variance", "direction_variance", "speed_variance", "radial_acceleration_variance", "tangential_acceleration_variance", "start_size", "start_size_variance", "end_size", "end_size_variance", "start_rotation_variance", "end_rotation_variance", "duration"]:
		bounds.set(property, -2.5)
		check(bounds.get(property) == -2.5, "source value is not clamped before particle initialization: " + property)
	bounds.lifetime = 1.0
	bounds.lifetime_variance = 0.0
	bounds.start_size = 10.0
	var signed_emitter := CocosParticles.from_preset(bounds)
	signed_emitter.auto_remove = false
	signed_emitter.batch_seeds = [731]
	signed_emitter.add_particles(1)
	check(signed_emitter.particles[0].size >= 0, "particle size is bounded after source variance sampling")
	check(signed_emitter.particles[0].delta_size != 0, "negative end size other than -1 is not the keep-size sentinel")
	signed_emitter.free()
	var report := {"passed": failures.is_empty(), "checks": checks, "failures": failures,
		"engine": Engine.get_version_info(), "scope": "asset-load-and-configuration"}
	var file := FileAccess.open(output, FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	file.close()
	quit(0 if failures.is_empty() else 1)
