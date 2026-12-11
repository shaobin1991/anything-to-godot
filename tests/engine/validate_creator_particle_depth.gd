extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(128,128)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180,180)
	create_timer(20).timeout.connect(func(): printerr("Particle depth deadline"); quit(2))
	var scene := Node3D.new()
	root.add_child(scene)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 4
	camera.position.z = 10
	scene.add_child(camera)
	var opaque := MeshInstance3D.new()
	var background := QuadMesh.new()
	background.size = Vector2(2,2)
	var blue := StandardMaterial3D.new()
	blue.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	blue.albedo_color = Color.BLUE
	background.material = blue
	opaque.mesh = background
	scene.add_child(opaque)
	var particle := MeshInstance3D.new()
	particle.mesh = QuadMesh.new()
	var material := ShaderMaterial.new()
	material.shader = load("res://creator_particle.gdshader")
	var image := Image.create(1,1,false,Image.FORMAT_RGBA8)
	image.fill(Color.WHITE)
	material.set_shader_parameter("source_texture",ImageTexture.create_from_image(image))
	particle.material_override = material
	scene.add_child(particle)
	var results: Array = []
	for test in [{"name":"behind","z":-0.01,"strict":true,"white":false},
		{"name":"coplanar","z":0.0,"strict":true,"white":false},
		{"name":"in-front","z":0.01,"strict":true,"white":true},
		{"name":"native-equal-control","z":0.0,"strict":false,"white":true}]:
		particle.position.z = test.z
		material.set_shader_parameter("strict_depth_test",test.strict)
		for i in range(4):
			await process_frame
			RenderingServer.force_draw(false)
		var pixel := root.get_texture().get_image().get_pixel(64,64)
		var passed: bool = pixel.b > 0.95 and ((pixel.r > 0.95 and pixel.g > 0.95) if test.white else (pixel.r < 0.01 and pixel.g < 0.01))
		results.append({"name":test.name,"passed":passed,"rgba":[pixel.r,pixel.g,pixel.b,pixel.a]})
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output")+1]
	assert(not FileAccess.file_exists(output), "Depth evidence must use a fresh path")
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,
		"rendering_method":RenderingServer.get_current_rendering_method(),"msaa_3d":root.msaa_3d,
		"window":{"unfocusable":root.unfocusable,"always_on_top":root.always_on_top,"size":[root.size.x,root.size.y]},
		"checks":results,"passed":results.all(func(t):return t.passed)},"\t"))
	scene.free()
	await process_frame
	quit(0 if results.all(func(t):return t.passed) else 1)
