extends Node
## Opt-in rendered-frame probe for a disposable exported project.

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.has("--atg-capture-dir"):
		return
	_capture.call_deferred(args)

func _capture(args: PackedStringArray) -> void:
	var index := args.find("--atg-capture-dir")
	if index + 1 >= args.size():
		get_tree().quit(2)
		return
	var destination := args[index + 1]
	var count := 1
	var warmup := 3
	for option in ["--atg-capture-frames", "--atg-capture-warmup"]:
		index = args.find(option)
		if index >= 0:
			if index + 1 >= args.size() or not args[index + 1].is_valid_int():
				get_tree().quit(2)
				return
			if option == "--atg-capture-frames":
				count = args[index + 1].to_int()
			else:
				warmup = args[index + 1].to_int()
	if not destination.is_absolute_path() or count < 1 or count > 600 or warmup < 0 or warmup > 600:
		get_tree().quit(2)
		return
	if DisplayServer.get_name() == "headless":
		push_error("ATG capture requires a real renderer; headless pixels are unsupported")
		get_tree().quit(2)
		return
	if DirAccess.dir_exists_absolute(destination):
		push_error("ATG capture directory already exists")
		get_tree().quit(2)
		return
	if DirAccess.make_dir_recursive_absolute(destination) != OK:
		get_tree().quit(2)
		return
	var frames: Array = []
	for tick in range(warmup + count):
		await RenderingServer.frame_post_draw
		if tick < warmup:
			continue
		var image := get_viewport().get_texture().get_image()
		if image == null or image.is_empty():
			get_tree().quit(3)
			return
		var filename := "frame-%04d.png" % frames.size()
		if image.save_png(destination.path_join(filename)) != OK:
			get_tree().quit(3)
			return
		frames.append({"name": filename, "width": image.get_width(), "height": image.get_height(),
			"process_frame": Engine.get_process_frames(), "physics_frame": Engine.get_physics_frames()})
	var report := {"status": "captured", "instrumented": true, "behavior_verified": false,
		"display_driver": DisplayServer.get_name(), "rendering_method": RenderingServer.get_current_rendering_method(),
		"rendering_driver": RenderingServer.get_current_rendering_driver_name(),
		"engine": Engine.get_version_info(), "warmup_rendered_frames": warmup, "frames": frames}
	var file := FileAccess.open(destination.path_join("capture.json"), FileAccess.WRITE)
	if file == null:
		get_tree().quit(3)
		return
	file.store_string(JSON.stringify(report, "\t") + "\n")
	file.close()
	get_tree().quit(0)
