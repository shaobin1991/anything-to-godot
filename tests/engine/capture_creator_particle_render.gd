extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func hide_meshes(node: Node) -> void:
	if node is MeshInstance3D:
		node.visible = false
	for child in node.get_children():
		hide_meshes(child)

func run() -> void:
	create_timer(90).timeout.connect(func():
		printerr("Particle capture exceeded its deadline")
		quit(2)
	)
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(720, 1280)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 320)
	root.mode = Window.MODE_WINDOWED
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output") + 1]
	var reference: String = args[args.find("--reference") + 1]
	if DirAccess.dir_exists_absolute(output):
		printerr("Particle capture output must be new")
		quit(2)
		return
	var source: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(reference))
	assert(source.initial.engine == "3.3.2" and source.browser_errors.is_empty())
	DirAccess.make_dir_recursive_absolute(output)
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.get_node("Canvas").visible = false
	hide_meshes(game)
	for emitter in game.find_children("Particles", "Node3D", true, false):
		emitter.automatic = false
		emitter.clear_particles()
	var source_node: Node3D = game.get_node("plane01/tailFlame/flame01")
	source_node.reparent(game)
	source_node.transform = Transform3D.IDENTITY
	source_node.visible = true
	var emitter = source_node.get_node("Particles")
	var settings: Dictionary = emitter.settings
	settings.loop = false
	settings.duration = 10.0
	for key in ["startSpeed", "rateOverTime", "gravityModifier"]:
		settings[key] = {"mode": 0, "constant": 0.0}
	settings.startLifetime = {"mode": 0, "constant": 10.0}
	settings.startSize3D = true
	settings.startRotation3D = true
	settings.startSizeX = {"mode": 0, "constant": 10.0}
	settings.startSizeY = {"mode": 0, "constant": 20.0}
	settings.startSizeZ = {"mode": 0, "constant": 1.0}
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
		settings[key]._enable = false
	var environment := WorldEnvironment.new()
	environment.environment = Environment.new()
	environment.environment.background_mode = Environment.BG_COLOR
	environment.environment.background_color = Color.BLACK
	game.add_child(environment)
	var profile_nodes := {"flame": source_node, "sheet": game.get_node("movingSceneBg/stone/lightningblue"), "curve": game.get_node("movingSceneBg/stone/coreWind")}
	for i in range(2):
		await process_frame
	for test in source.cases:
		assert(int(test.render_mode) in [0, 2] and str(test.name).is_valid_filename())
		var profile: String = test.get("profile", "flame")
		if profile != "flame":
			var profile_node: Node3D = profile_nodes[profile]
			profile_node.reparent(game)
			profile_node.transform = Transform3D.IDENTITY
			profile_node.visible = true
			emitter = profile_node.get_node("Particles")
		else:
			emitter = source_node.get_node("Particles")
		for item in game.find_children("Particles", "Node3D", true, false):
			item.clear_particles()
		settings = emitter.settings
		settings.startRotation3D = true
		settings.startSize3D = true
		settings.loop = false
		settings.duration = 10.0
		settings.startLifetime = {"mode": 0, "constant": 1.0 if test.has("suite") else 10.0}
		for key in ["startSpeed", "rateOverTime", "gravityModifier"]:
			settings[key] = {"mode": 0, "constant": 0.0}
		settings.startSizeX = {"mode": 0, "constant": 10.0}
		settings.startSizeY = {"mode": 0, "constant": 20.0 if profile == "flame" else 10.0}
		settings.startSizeZ = {"mode": 0, "constant": 1.0}
		for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
			settings[key]._enable = false
		if test.has("suite"):
			settings._colorOverLifetimeModule._enable = profile == "flame"
			settings._textureAnimationModule._enable = profile == "sheet"
			settings._sizeOvertimeModule._enable = profile == "curve"
			settings._rotationOvertimeModule._enable = profile == "curve"
			if profile == "curve":
				settings._rotationOvertimeModule.z = {"mode": 0, "constant": 6.0}
		for axis in range(3):
			settings[["startRotationX", "startRotationY", "startRotationZ"][axis]] = {"mode": 0, "constant": deg_to_rad(test.angles[axis])}
		settings.renderer._renderMode = test.render_mode
		emitter.native_material.set_shader_parameter("billboard_mode", int(test.render_mode))
		if str(test.get("suite", "")).begins_with("prewarm"):
			settings.loop = true
			settings.duration = test.duration
			settings.simulationSpeed = test.speed
			settings.startLifetime = {"mode": 0, "constant": test.lifetime}
			settings.rateOverTime = {"mode": 0, "constant": test.rate}
			settings.startSpeed = {"mode": 0, "constant": test.get("start_speed", 0)}
			settings.gravityModifier = {"mode": 0, "constant": test.get("gravity", 0)}
			if test.get("front_camera", false):
				game.get_node("Main Camera").transform = Transform3D(Basis.IDENTITY, Vector3(0, 0, 30))
			emitter.restart(true)
			if test.get("suite") in ["prewarm-clock", "prewarm-motion", "prewarm-gravity"]:
				emitter.automatic = true
				for step in range(int(test.steps)):
					await process_frame
				emitter.automatic = false
			assert(emitter.particles.size() == int(test.source_state.count), "Prewarm particle count differs")
			assert(absf(emitter.elapsed - float(test.source_state.elapsed)) < 0.00001, "Prewarm elapsed time differs: " + str([test.name, emitter.elapsed, test.source_state.elapsed]))
			for i in range(emitter.particles.size()):
				assert(is_equal_approx(emitter.particles[i].age, test.source_state.ages[i]), "Prewarm particle age differs")
				assert(is_equal_approx(emitter.particles[i].lifetime, test.source_state.lifetimes[i]), "Prewarm lifetime differs")
				emitter.particles[i].node.speed_scale = 0
		else:
			emitter.restart(false)
			emitter.emit_one(1.0 / 60)
		if test.get("suite") == "birth":
			emitter.particles[0].node.speed_scale = 0
		if test.get("suite") == "clock":
			for i in range(int(test.steps) - 1):
				await process_frame
			emitter.particles[0].node.speed_scale = 0
		if test.get("suite") == "lifetime":
			var particle: CPUParticles3D = emitter.particles[0].node
			particle.speed_scale = 0
			particle.lifetime = test.source_state.start_lifetime
			var age: float = test.source_state.start_lifetime - test.source_state.remaining_lifetime
			particle.preprocess = maxf(0, age - emitter.particles[0].get("birth_delta", 0)) + 1.0 / 60 - 0.00000001
			particle.restart(true)
		for i in range(12):
			await process_frame
			RenderingServer.force_draw(false)
		assert(root.get_texture().get_image().save_png(output.path_join(test.name + ".png")) == OK)
	var texture_pixels: Dictionary = {}
	for item in game.find_children("Particles", "Node3D", true, false):
		var image: Image = item.texture.get_image()
		image.convert(Image.FORMAT_RGBA8)
		var context := HashingContext.new()
		assert(context.start(HashingContext.HASH_SHA256) == OK)
		assert(context.update(image.get_data()) == OK)
		texture_pixels[item.texture.resource_path] = context.finish().hex_encode()
	FileAccess.open(output.path_join("render-settings.json"),FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,"rendering_method":RenderingServer.get_current_rendering_method(),"msaa_3d_mode":root.msaa_3d,"configured_msaa_3d_samples":[0,2,4,8][root.msaa_3d],"particle_texture_rgba8_sha256":texture_pixels},"\t"))
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	game.free()
	await process_frame
	quit()
