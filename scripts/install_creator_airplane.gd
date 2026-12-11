extends SceneTree

func _initialize() -> void:
	var source: PackedScene = load("res://Main.tscn")
	var scene = source.instantiate()
	if scene.get_script() != null:
		printerr("Refusing to replace an existing gameplay script")
		quit(2)
		return
	scene.set_script(load("res://game.gd"))
	var packed := PackedScene.new()
	assert(packed.pack(scene) == OK)
	assert(ResourceSaver.save(packed, "res://Main.tscn") == OK)
	scene.free()
	# The pinned original WebGL baseline reports antialias=true and four samples.
	ProjectSettings.set_setting("rendering/anti_aliasing/quality/msaa_3d", Viewport.MSAA_4X)
	assert(ProjectSettings.save() == OK)
	print("Installed agent-authored tutorial gameplay; scene generation evidence remains separate")
	quit()
