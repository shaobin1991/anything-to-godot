extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[args.find("--output") + 1]
	var report = JSON.parse_string(FileAccess.get_file_as_string(output.path_join("godot-validation.json")))
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.ball.freeze = true
	# Newly created canvas items/textures need completed rendered frames before capture.
	for index in range(2):
		await process_frame
		await RenderingServer.frame_post_draw
	for frame in [0, 90, 240]:
		var state = report.trace[frame]
		game.ball.position = Vector2(state.x, state.y)
		await process_frame
		await RenderingServer.frame_post_draw
		var captured := root.get_texture().get_image()
		if captured.get_pixel(480, 320).b < 0.2 or captured.get_pixel(int(state.x), int(state.y)).r < 0.5:
			printerr("Capture is missing platform or ball at frame ", frame)
			quit(1)
			return
		var result := captured.save_png(output.path_join("godot-%d.png" % frame))
		if result != OK:
			quit(1)
			return
	game.queue_free()
	await process_frame
	quit()
