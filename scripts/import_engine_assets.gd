@tool
extends EditorPlugin

var importer
var started := false
var finishing := false
var diagnostics := []


func _enter_tree():
	set_process(true)


func _process(_delta):
	if started or EditorInterface.get_resource_filesystem().is_scanning():
		return
	started = true
	var backend := OS.get_environment("X2G_ASSET_BACKEND")
	if backend == "unity-unidot":
		# Initialize explicitly: upstream otherwise tries to load a missing database.
		var db = load("res://addons/unidot_importer/asset_database.gd").new()
		db.preload_builtin_assets()
		db.use_text_scenes = true
		db.use_text_resources = true
		db.save()
		importer = load("res://addons/unidot_importer/package_import_dialog.gd").new()
		importer._show_importer_common()
		importer.auto_import = true
		importer._selected_package(OS.get_environment("X2G_ASSET_SOURCE"))
		while not importer.import_finished:
			await get_tree().process_frame
		var ok := true
		for task in importer.asset_work_completed:
			if task.did_fail:
				ok = false
				diagnostics.append("Unidot failed asset: " + str(task.asset.pathname))
		finish(ok)
	elif backend == "unreal-layout":
		importer = load("res://addons/unreal_importer/import_unreal_layout.gd").new()
		var scene := Node3D.new()
		scene.name = "ImportedLevel"
		get_tree().root.add_child(scene)
		var models := "res://source/models" if DirAccess.dir_exists_absolute("res://source/models") else "res://source"
		var ok = await importer.do_import("res://source/layout.json", models, "res://source/textures", scene,
			{"build_terrain": false, "apply_foliage": false, "apply_navigation": false,
			"apply_decals": false, "apply_environment": false})
		if ok:
			diagnostics.append_array(importer.report._warnings)
			diagnostics.append_array(importer.report._errors)
			ok = importer.report._errors.is_empty()
		if ok:
			var packed := PackedScene.new()
			ok = packed.pack(scene) == OK and ResourceSaver.save(packed, "res://ImportedLevel.tscn") == OK
		scene.queue_free()
		finish(ok)
	else:
		finish(false)


func finish(ok: bool):
	if finishing:
		return
	finishing = true
	while EditorInterface.get_resource_filesystem().is_scanning():
		await get_tree().process_frame
	FileAccess.open("res://asset-import-result.json", FileAccess.WRITE).store_string(JSON.stringify({
		"completed": ok, "engine": Engine.get_version_info(), "behavior_verified": false,
		"diagnostics": diagnostics}))
	if OS.get_environment("X2G_ASSET_BACKEND") == "unity-unidot" and importer != null:
		importer.main_dialog.queue_free()
		importer.new_editor_plugin.free()
	importer = null
	await get_tree().process_frame
	await get_tree().process_frame
	get_tree().quit(0 if ok else 1)
