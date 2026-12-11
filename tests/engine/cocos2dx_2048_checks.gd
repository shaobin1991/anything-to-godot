extends RefCounted

var failures: Array[String] = []
var checks := 0

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)
		printerr("FAIL: ", message)

func run(tree: SceneTree, cases_path: String) -> Dictionary:
	var cases = JSON.parse_string(FileAccess.get_file_as_string(cases_path))
	if not cases is Array or cases.is_empty():
		printerr("Expected a nonempty reference-case array")
		return {"failures": ["invalid reference cases"]}
	var Board = load("res://board.gd")
	for entry in cases:
		var board = Board.new()
		board.cells.assign(entry["before"])
		var changed: bool = board.move(entry["direction"])
		var expected: Array[int] = []
		expected.assign(entry["after"])
		check(board.cells == expected and board.score == int(entry["score"]) and changed == entry["changed"] and board.is_game_over() == entry["over"], "C++ parity case " + str(checks))
	var game = load("res://Main.tscn").instantiate()
	game.save_path = cases_path.get_base_dir().path_join("test-best.cfg")
	tree.root.add_child(game)
	await tree.process_frame
	check(not game.playing and game.content.has_node("Start"), "menu visible")
	for pressed in [true, false]:
		var click := InputEventMouseButton.new()
		click.button_index = MOUSE_BUTTON_LEFT
		click.pressed = pressed
		click.position = tree.root.get_final_transform() * Vector2(320, 568)
		click.global_position = click.position
		Input.parse_input_event(click)
		await tree.process_frame
	await tree.create_timer(1.6).timeout
	check(game.playing and not game.transitioning, "menu starts game after fade")
	check(game.board.cells.filter(func(value): return value > 0).size() == 2, "two initial tiles")
	check(game.tiles.size() == 16 and game.numbers.size() == 16, "code creates all UI tiles")
	game.board.cells.assign([2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
	game.board.score = 0
	var key := InputEventKey.new()
	key.keycode = KEY_LEFT
	key.pressed = true
	Input.parse_input_event(key)
	await tree.process_frame
	check(game.board.score == 4 and game.best >= 4, "keyboard merge and score")
	check(game.board.cells.filter(func(value): return value > 0).size() == 2, "one tile spawned after merge")
	game.board.cells.assign([2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
	check(not game.apply_move("left") and game.board.cells.count(0) == 15, "invalid move spawns nothing")
	check(game.swipe_direction(Vector2(200, 200), Vector2(100, 200)) == "left", "swipe left")
	check(game.swipe_direction(Vector2(200, 200), Vector2(300, 200)) == "right", "swipe right")
	check(game.swipe_direction(Vector2(200, 200), Vector2(200, 100)) == "up", "swipe up with Y inversion")
	check(game.swipe_direction(Vector2(200, 200), Vector2(200, 300)) == "down", "swipe down")
	check(game.swipe_direction(Vector2(200, 200), Vector2(210, 200)) == "left", "source small-swipe bias retained")
	game.board.cells.assign([2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])
	game.board.score = 0
	for pressed in [true, false]:
		var touch := InputEventScreenTouch.new()
		touch.index = 0
		touch.pressed = pressed
		touch.position = Vector2(300 if pressed else 100, 500)
		Input.parse_input_event(touch)
		await tree.process_frame
	check(game.board.score == 4, "touch event path merges")
	for pressed in [true, false]:
		var mouse := InputEventMouseButton.new()
		mouse.button_index = MOUSE_BUTTON_LEFT
		mouse.pressed = pressed
		mouse.position = Vector2(100 if pressed else 300, 500)
		Input.parse_input_event(mouse)
		await tree.process_frame
	check(game.board.cells[3] > 0, "mouse swipe event path")
	game.best = 128
	check(game._save_best() == OK, "save high score")
	var saved := ConfigFile.new()
	check(saved.load(game.save_path) == OK and saved.get_value("game", "best") == 128, "high score persisted")
	# The source only checks game over after a successful move and spawn.
	# A single empty cell plus a slide forces a full terminal board after spawning.
	game.board.cells.assign([0, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536])
	game.rng.seed = 1
	check(game.apply_move("left"), "terminal move accepted")
	check(game.transitioning, "terminal board starts round transition")
	await tree.create_timer(1.6).timeout
	check(not game.transitioning and game.board.score == 0 and game.board.cells.count(0) == 14, "game over restarts with two tiles")
	game.board.score = 16
	key = InputEventKey.new()
	key.keycode = KEY_R
	key.pressed = true
	Input.parse_input_event(key)
	await tree.process_frame
	check(game.board.score == 0 and game.board.cells.count(0) == 14, "manual restart")
	var full = Board.new()
	full.cells.fill(2)
	check(not full.spawn(game.rng), "full board cannot spawn or recurse forever")
	var report := {"checks": checks, "failures": failures, "parity_cases": cases.size(), "engine": Engine.get_version_info()}
	var notices := FileAccess.open(cases_path.get_base_dir().path_join("godot-notices.json"), FileAccess.WRITE)
	notices.store_string(JSON.stringify({"engine_license": Engine.get_license_text(), "licenses": Engine.get_license_info(), "copyrights": Engine.get_copyright_info()}, "\t"))
	notices.close()
	var output := FileAccess.open(cases_path.get_base_dir().path_join("godot-validation.json"), FileAccess.WRITE)
	output.store_string(JSON.stringify(report, "\t"))
	print(JSON.stringify(report))
	game.queue_free()
	await tree.process_frame
	return report
