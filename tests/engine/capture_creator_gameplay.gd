extends SceneTree

var output: String
var game
var snapshots := {}
var stage := "startup"
var finished := false

func _initialize() -> void:
	call_deferred("run")

func capture(stage: String) -> void:
	for i in range(12):
		await process_frame
		RenderingServer.force_draw(false)
	var screenshot := root.get_texture().get_image()
	assert(screenshot.get_size() == Vector2i(720, 1280))
	assert(screenshot.save_png(output.path_join(stage + ".png")) == OK)
	snapshots[stage] = {"started": game.is_game_start, "life": game.player.life, "score": game.score, "bullets": game.bullets.get_child_count(), "enemies": game.enemies.get_child_count(), "player_position": [game.player.position.x, game.player.position.y, game.player.position.z]}

func run() -> void:
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(720, 1280)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 320)
	root.mode = Window.MODE_WINDOWED
	var args := OS.get_cmdline_user_args()
	output = args[args.find("--output") + 1]
	if DirAccess.dir_exists_absolute(output):
		printerr("Capture output must be new")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(output)
	create_timer(20).timeout.connect(func():
		if not finished:
			printerr("Capture did not finish; stage: ", stage)
			quit(2)
	)
	game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.random_values = [0.25, 0.5, 0.75, 0.5]
	stage = "menu"
	await capture("menu")
	game.press()
	game.release()
	game.press()
	game.drag(Vector2(100, 0))
	for i in range(90):
		stage = "playing frame " + str(i)
		if i % 10 == 0:
			FileAccess.open(output.path_join("progress.txt"), FileAccess.WRITE).store_string(stage)
		game.advance(1.0 / 60)
		await process_frame
		RenderingServer.force_draw(false)
	stage = "playing capture"
	await capture("playing")
	game.release()
	for i in range(game.player.life):
		game.player.damage()
	game.advance(0)
	stage = "game-over capture"
	await capture("game-over")
	FileAccess.open(output.path_join("render-states.json"), FileAccess.WRITE).store_string(JSON.stringify({"schema_version": 1, "engine": Engine.get_version_info().string, "test_window": {"unfocusable": root.unfocusable, "always_on_top": root.always_on_top, "window_size": [root.size.x, root.size.y], "render_size": [root.content_scale_size.x, root.content_scale_size.y]}, "scope": "rendered ported flow; no source image comparison", "snapshots": snapshots}, "\t"))
	game.free()
	await process_frame
	finished = true
	quit()
