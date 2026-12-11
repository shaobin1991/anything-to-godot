extends SceneTree

var checks := 0
var failures: Array[String] = []

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition: failures.append(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output")+1]
	assert(not FileAccess.file_exists(output))
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scene-data.json"))
	var roots: Array[Node] = []
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	roots.append(game)
	for path in DirAccess.get_files_at("res://prefabs"):
		if path.ends_with(".tscn"): roots.append(load("res://prefabs/"+path).instantiate())
	var seen := {}
	for tree in roots:
		for node in tree.find_children("*","MeshInstance3D",true,false):
			for i in range(node.mesh.get_surface_count()):
				var material: Material = node.get_active_material(i)
				seen[material.get_meta("creator_source_material", "missing")] = material
	var opaque: Array[String] = []
	var transparent: Array[String] = []
	var opaque_valid := true
	var transparent_valid := true
	for uuid in data.materials:
		var source: Dictionary = data.materials[uuid]
		var material = seen.get(uuid)
		if int(source.get("_techIdx",0)) == 0:
			opaque.append(uuid)
			if not material is ShaderMaterial:
				opaque_valid = false
				continue
			var texture = material.get_shader_parameter("source_texture")
			var lut = material.get_shader_parameter("color_roundtrip_lut")
			opaque_valid = opaque_valid and material.get_shader_parameter("color_roundtrip_enabled") == true and material.get_shader_parameter("tint") == Color.WHITE and texture != null and lut != null
			if texture: opaque_valid = opaque_valid and texture.resource_path == data.textures[source._props[0].mainTexture.__uuid__]
			if lut: opaque_valid = opaque_valid and lut.get_size() == Vector2(256,1)
		else:
			transparent.append(uuid)
			transparent_valid = transparent_valid and material is StandardMaterial3D and material.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA
	check(root.msaa_3d == Viewport.MSAA_4X, "Native viewport selects 4x MSAA")
	check(int(ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")) == Viewport.MSAA_4X, "Pinned profile persists MSAA selection")
	check(ProjectSettings.get_setting("rendering/renderer/rendering_method") == "gl_compatibility", "Verified Compatibility configuration")
	check(FileAccess.file_exists("res://GODOT_LICENSE.txt"), "Reused color coefficients retain their Godot notice")
	check(seen.size() == 16, "All sixteen source material identities remain traceable")
	check(opaque.size() == 8 and transparent.size() == 8, "Opaque and transparent techniques remain distinct")
	check(opaque_valid, "Opaque shaders retain source textures, white tint, LUT and version-scoped correction")
	check(transparent_valid, "Transparent materials retain their native alpha path")
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"schema_version":1,"checks":checks,"failures":failures,"engine":Engine.get_version_info().string,"opaque_materials":opaque,"transparent_materials":transparent,"configured_msaa_samples":4,"shader_sha256":FileAccess.get_sha256("res://creator_unlit.gdshader"),"notice_sha256":FileAccess.get_sha256("res://GODOT_LICENSE.txt"),"scope":"Pinned white opaque unlit materials and configured 4x MSAA; no arbitrary HDR/transparency/rendering pipelines"},"\t"))
	for audio in game.find_children("*","AudioStreamPlayer",true,false): audio.stop()
	var deadline := Time.get_ticks_msec()+100
	while Time.get_ticks_msec()<deadline: await process_frame
	for tree in roots: tree.free()
	await process_frame
	print("Render baseline checks: ",checks,"; failures: ",failures.size())
	quit(0 if failures.is_empty() else 1)
