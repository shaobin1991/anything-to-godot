extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Sorting evidence must use a fresh path")
		quit(2)
		return
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(128, 128)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 180)
	create_timer(20).timeout.connect(func(): printerr("Particle sorting deadline"); quit(2))
	var scene := Node3D.new()
	root.add_child(scene)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 4
	camera.position.z = 10
	scene.add_child(camera)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	scene.add_child(world)
	var material := ShaderMaterial.new()
	var shader := Shader.new()
	shader.code = FileAccess.get_file_as_string("res://creator_particle.gdshader").replace("blend_add", "blend_mix")
	material.shader = shader
	var image := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	image.fill(Color.WHITE)
	material.set_shader_parameter("source_texture", ImageTexture.create_from_image(image))
	var particles: Array[CPUParticles3D] = []
	for index in range(2):
		var particle := CPUParticles3D.new()
		particle.emitting = false
		particle.amount = 1
		particle.one_shot = true
		particle.lifetime = 10
		particle.fixed_fps = 60
		particle.local_coords = true
		particle.direction = Vector3(0, 0, 1 if index == 0 else -1)
		particle.spread = 0
		particle.initial_velocity_min = 2
		particle.initial_velocity_max = 2
		particle.gravity = Vector3.ZERO
		particle.color = Color(1, 0, 0, 0.5) if index == 0 else Color(0, 0, 1, 0.5)
		particle.mesh = QuadMesh.new()
		particle.mesh.size = Vector2(2, 2)
		particle.mesh.material = material
		particle.sorting_offset = index * 0.00001
		scene.add_child(particle)
		particle.emitting = true
		particles.append(particle)
	for step in range(20):
		await process_frame
	for particle in particles:
		particle.speed_scale = 0
	var checks: Array = []
	for use_center in [false, true]:
		for particle in particles:
			particle.sorting_use_aabb_center = use_center
		for step in range(6):
			await process_frame
			RenderingServer.force_draw(false)
		var pixel := root.get_texture().get_image().get_pixel(64, 64)
		checks.append({"name": "aabb-center-control" if use_center else "node-pivot-order",
			"sorting_use_aabb_center": use_center, "rgba": [pixel.r, pixel.g, pixel.b, pixel.a],
			"passed": pixel.r > pixel.b + 0.08 if use_center else pixel.b > pixel.r + 0.08})
	var passed: bool = checks.all(func(test): return test.passed)
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"schema_version": 1,
		"engine": Engine.get_version_info().string, "rendering_method": RenderingServer.get_current_rendering_method(),
		"checks": checks, "passed": passed,
		"window": {"unfocusable": root.unfocusable, "always_on_top": root.always_on_top, "size": [root.size.x, root.size.y]}}, "\t"))
	scene.free()
	await process_frame
	quit(0 if passed else 1)
