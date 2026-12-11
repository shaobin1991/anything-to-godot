extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.has("--output") or args.find("--output") + 1 >= args.size():
		printerr("Expected --output NEW_JSON")
		quit(2)
		return
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Bounds evidence must use a fresh path")
		quit(2)
		return
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(128, 128)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 180)
	create_timer(20).timeout.connect(func(): printerr("Particle bounds deadline"); quit(2))
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.get_node("Canvas").visible = false
	for mesh in game.find_children("*", "MeshInstance3D", true, false):
		mesh.visible = false
	for animation in game.find_children("*", "AnimationPlayer", true, false):
		animation.stop()
	for item in game.find_children("Particles", "Node3D", true, false):
		item.automatic = false
		item.clear_particles()
	var host: Node3D = game.get_node("cloudStars/smoke3")
	host.reparent(game)
	host.transform = Transform3D.IDENTITY
	var emitter = host.get_node("Particles")
	var settings: Dictionary = emitter.settings
	settings.loop = false
	settings.startSize3D = false
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
		settings[key]._enable = false
	for key in ["startSpeed", "rateOverTime", "gravityModifier", "startRotationZ"]:
		settings[key] = {"mode": 0, "constant": 0.0}
	settings.startLifetime = {"mode": 0, "constant": 10.0}
	settings.startSizeX = {"mode": 0, "constant": 2.0}
	settings.startColor = {"_mode": 0, "color": {"r": 255, "g": 255, "b": 255, "a": 255}}
	var texture := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	texture.fill(Color.WHITE)
	emitter.native_material.set_shader_parameter("source_texture", ImageTexture.create_from_image(texture))
	var camera: Camera3D = game.get_node("Main Camera")
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 4
	camera.position = Vector3(0, 10, 0)
	camera.rotation_degrees = Vector3(-90, 0, 0)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	game.add_child(world)
	var checks: Array = []
	for test in [{"name": "intersecting", "z": -2.5, "margin": true, "visible": true},
		{"name": "zero-margin-control", "z": -2.5, "margin": false, "visible": false},
		{"name": "fully-outside", "z": -4.0, "margin": true, "visible": false},
		{"name": "inside", "z": 0.0, "margin": true, "visible": true}]:
		emitter.restart(false)
		host.position.z = test.z
		emitter.emit_one(1.0 / 60)
		var particle: CPUParticles3D = emitter.particles[0].node
		if not test.margin:
			particle.extra_cull_margin = 0
		for i in range(4):
			await process_frame
			RenderingServer.force_draw(false)
		particle.speed_scale = 0
		for i in range(6):
			await process_frame
			RenderingServer.force_draw(false)
		var image := root.get_texture().get_image()
		var lit := 0
		for y in range(128):
			for x in range(128):
				if image.get_pixel(x, y).r > 0.9:
					lit += 1
		checks.append({"name": test.name, "lit_pixels": lit, "margin": particle.extra_cull_margin,
			"passed": lit > 100 if test.visible else lit == 0})
	var report := FileAccess.open(output, FileAccess.WRITE)
	if report == null:
		printerr("Cannot create bounds evidence: ", FileAccess.get_open_error())
		quit(2)
		return
	report.store_string(JSON.stringify({"schema_version": 1, "engine": Engine.get_version_info().string,
		"rendering_method": RenderingServer.get_current_rendering_method(),
		"window": {"unfocusable": root.unfocusable, "always_on_top": root.always_on_top, "size": [root.size.x, root.size.y]},
		"checks": checks, "passed": checks.all(func(t): return t.passed)}, "\t"))
	report.close()
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	game.free()
	await process_frame
	quit(0 if checks.all(func(t): return t.passed) else 1)
