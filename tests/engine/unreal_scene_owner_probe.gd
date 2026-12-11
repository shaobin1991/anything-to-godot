extends SceneTree

const Importer = preload("res://addons/unreal_importer/import_unreal_layout.gd")

func snapshot(mesh: MeshInstance3D) -> Dictionary:
	var material := mesh.get_surface_override_material(0)
	return {"override": material is StandardMaterial3D,
		"color": str(material.albedo_color) if material is StandardMaterial3D else "missing",
		"range": mesh.visibility_range_end, "shadow": mesh.cast_shadow}

func _initialize():
	call_deferred("run_probe")

func run_probe():
	var args := OS.get_cmdline_user_args()
	if args[0] == "save":
		var asset := Node3D.new()
		asset.name = "Asset"
		var original_mesh := MeshInstance3D.new()
		original_mesh.name = "Mesh"
		original_mesh.mesh = BoxMesh.new()
		asset.add_child(original_mesh)
		original_mesh.owner = asset
		var original := PackedScene.new()
		assert(original.pack(asset) == OK)
		assert(ResourceSaver.save(original, "res://asset.tscn") == OK)
		asset.free()
		var root_scene := Node3D.new()
		root_scene.name = "Imported"
		var instance = load("res://asset.tscn").instantiate()
		root_scene.add_child(instance)
		instance.owner = root_scene
		var mesh: MeshInstance3D = instance.get_node("Mesh")
		var material := StandardMaterial3D.new()
		material.albedo_color = Color.RED
		mesh.set_surface_override_material(0, material)
		mesh.visibility_range_end = 12.0
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var importer := Importer.new()
		importer._set_owner_recursive(instance, root_scene)
		var packed := PackedScene.new()
		var pack_error := packed.pack(root_scene)
		var save_error := ResourceSaver.save(packed, "res://imported.tscn")
		print(JSON.stringify({"before": snapshot(mesh), "pack_error": pack_error, "save_error": save_error,
			"editable": root_scene.is_editable_instance(instance)}))
		root_scene.free()
	elif args[0] == "load":
		var saved = load("res://imported.tscn").instantiate()
		print(JSON.stringify({"after": snapshot(saved.get_node("Asset/Mesh")), "engine": Engine.get_version_info()}))
		saved.free()
	quit()
