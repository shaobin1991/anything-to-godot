extends SceneTree

var checks := 0
var failures: Array[String] = []

func check(passed: bool, label: String) -> void:
	checks += 1
	if not passed:
		failures.append(label)

func vector(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])

func compare_images(source: Image, target: Image) -> Dictionary:
	source.convert(Image.FORMAT_RGBA8)
	target.convert(Image.FORMAT_RGBA8)
	var a := source.get_data()
	var b := target.get_data()
	var intersection := 0
	var union_count := 0
	var error := 0.0
	for i in range(0, a.size(), 4):
		var before: bool = maxi(maxi(a[i], a[i + 1]), a[i + 2]) > 8
		var after: bool = maxi(maxi(b[i], b[i + 1]), b[i + 2]) > 8
		if before and after:
			intersection += 1
		if before or after:
			union_count += 1
			for channel in range(3):
				error += abs(int(a[i + channel]) - int(b[i + channel]))
	return {"foreground_iou": float(intersection) / union_count if union_count else 0.0,
		"foreground_rgb_mae": error / (3 * union_count) if union_count else 255.0}

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output") + 1]
	var images := output.get_base_dir().path_join("stretch-images")
	if FileAccess.file_exists(output) or DirAccess.dir_exists_absolute(images):
		printerr("Stretch evidence must use fresh paths")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(images)
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
	check(reference.engine == "3.3.2" and reference.browser_errors.is_empty(), "source identity/errors")
	check(reference.samples == 4 and reference.cases.size() == 8, "source rendering controls")
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(720, 1280)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 320)
	root.msaa_3d = Viewport.MSAA_4X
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
	var host: Node3D = game.get_node("plane01/explode/path")
	host.reparent(game)
	host.transform = Transform3D.IDENTITY
	host.visible = true
	var emitter = host.get_node("Particles")
	var settings: Dictionary = emitter.settings
	settings.loop = false
	settings.bursts.clear()
	settings.startSize3D = true
	settings.startRotation3D = false
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule"]:
		settings[key]._enable = false
	for key in ["startSpeed", "rateOverTime", "gravityModifier", "startRotationX", "startRotationY", "startRotationZ"]:
		settings[key] = {"mode": 0, "constant": 0.0}
	settings.startLifetime = {"mode": 0, "constant": 10.0}
	var white := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	white.fill(Color.WHITE)
	emitter.native_material.set_shader_parameter("source_texture", ImageTexture.create_from_image(white))
	emitter.native_material.set_shader_parameter("tint", Color.WHITE)
	var camera: Camera3D = game.get_node("Main Camera")
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 20
	camera.position = Vector3(0, 0, 30)
	camera.rotation = Vector3.ZERO
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	game.add_child(world)
	for frame in range(2):
		await process_frame
	var observations: Array = []
	var maximum_error := 0.0
	for test in reference.cases:
		host.rotation_degrees = Vector3(0, 0, test.rotation)
		host.scale = vector(test.scale)
		for index in range(3):
			settings[["startSizeX", "startSizeY", "startSizeZ"][index]] = {"mode": 0, "constant": test.size[index]}
		settings.renderer._velocityScale = test.velocity_scale
		settings.renderer._lengthScale = test.length_scale
		emitter.native_material.set_shader_parameter("inherited_scale", host.global_basis.get_scale().abs())
		emitter.native_material.set_shader_parameter("drawing_scale", host.scale.abs())
		emitter.restart(false)
		emitter.emit_one(0.0)
		var particle: CPUParticles3D = emitter.particles[0].node
		particle.position = Vector3.ZERO
		particle.speed_scale = 1
		particle.restart(true)
		particle.speed_scale = 0
		particle.mesh.material.set_shader_parameter("stretch_velocity", host.global_basis * vector(test.velocity))
		for frame in range(6):
			await process_frame
			RenderingServer.force_draw(false)
		var source := Image.new()
		check(source.load_png_from_buffer(Marshalls.base64_to_raw(test.source_png)) == OK, test.name + " source PNG")
		var actual := root.get_texture().get_image()
		check(source.get_size() == Vector2i(720, 1280) and actual.get_size() == source.get_size(), test.name + " resolution")
		var measurements := compare_images(source, actual)
		maximum_error = maxf(maximum_error, measurements.foreground_rgb_mae)
		check(measurements.foreground_iou >= 0.97 and measurements.foreground_rgb_mae <= 2.0, test.name + " foreground")
		measurements.name = test.name
		observations.append(measurements)
		source.save_png(images.path_join(test.name + "-source.png"))
		actual.save_png(images.path_join(test.name + "-target.png"))
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"engine": Engine.get_version_info().string,
		"rendering_method": RenderingServer.get_current_rendering_method(), "cases": reference.cases.size(), "checks": checks,
		"passed": failures.is_empty(), "failures": failures, "maximum_error": maximum_error,
		"observations": observations, "scope": reference.scope,
		"window": {"unfocusable": root.unfocusable, "always_on_top": root.always_on_top, "size": [root.size.x, root.size.y]}}, "\t"))
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	game.free()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	quit(0 if failures.is_empty() else 1)
