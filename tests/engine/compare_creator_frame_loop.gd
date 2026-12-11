extends SceneTree

var failures: Array[String] = []
var checks := 0
var maximum_numeric_error := 0.0

func compare(expected, actual, path: String) -> void:
	checks += 1
	if expected is Dictionary:
		if not actual is Dictionary:
			failures.append(path + ": expected dictionary")
			return
		for key in expected:
			if key != "cached_game_delta":
				compare(expected[key], actual.get(key), path + "." + key)
	elif expected is Array:
		if not actual is Array or expected.size() != actual.size():
			failures.append(path + ": array count mismatch")
			return
		for i in range(expected.size()):
			compare(expected[i],actual[i],path+"["+str(i)+"]")
	elif typeof(expected) in [TYPE_INT,TYPE_FLOAT]:
		if not typeof(actual) in [TYPE_INT,TYPE_FLOAT]:
			failures.append(path + ": numeric type mismatch")
			return
		var error: float = absf(float(expected)-float(actual))
		maximum_numeric_error = maxf(maximum_numeric_error,error)
		var discrete := path.ends_with(".frame") or path.ends_with(".life") or path.ends_with(".score") or path.ends_with(".combination") or path.ends_with(".bullet_type")
		var tolerance := 0.0 if discrete else 0.00002
		if error > tolerance:
			failures.append(path + ": " + str([expected,actual]))
	elif typeof(expected) != typeof(actual) or expected != actual:
		failures.append(path + ": " + str([expected,actual]))

func vector(value: Vector3) -> Array:
	return [value.x,value.y,value.z]

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference")+1]))
	var output: String = args[args.find("--output")+1]
	assert(not FileAccess.file_exists(output))
	var combat: bool = reference.get("scenario", "opening") == "combat"
	var progression: bool = reference.get("scenario", "opening") == "progression"
	var expected_frames := 1500 if progression else (480 if combat else 48)
	assert(reference.engine == "3.3.2" and int(reference.ticks) == expected_frames and reference.frames.size() == expected_frames)
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	for i in range(2):
		await process_frame
	game.get_node("movingSceneBg/bg01").position = Vector3.ZERO
	game.get_node("movingSceneBg/bg02").position = Vector3(0,0,-90)
	var frames: Array = []
	for decision in reference.get("random_calls", []):
		game.random_values.append(decision.ratio)
	game.set_process(true)
	var start_frame := Engine.get_process_frames()
	for frame in range(reference.frames.size()):
		for event in reference.events:
			if int(event.frame) != frame:
				continue
			match event.kind:
				"press": game.press()
				"release": game.release()
				"restart":
					if game.over_page.visible: game.restart_game()
					else: failures.append("Restart button unavailable at frame " + str(frame))
				"drag": game.drag(Vector2(event.delta[0],event.delta[1]))
		await process_frame
		var bullets: Array = []
		for node in game.bullets.get_children():
			bullets.append({"name":node.source_name,"position":vector(node.position)})
		var enemies: Array = []
		for node in game.enemies.get_children():
			enemies.append({"name":node.source_name,"position":vector(node.position)})
		frames.append({"frame":frame,"started":game.is_game_start,"shooting":game.shooting,
			"player":vector(game.player.position),"life":game.player.life,"score":game.score,
			"hud_score":game.game_score.text,"settlement_score":game.over_score.text,
			"blood_scale":vector(game.player.blood_face.scale),"blood_visible":game.player.blood.visible,
			"explosion_visible":game.player.explosion.visible,
			"pages":[game.menu.visible,game.game_page.visible,game.over_page.visible],
			"shoot_elapsed":game.shoot_elapsed,"enemy_elapsed":game.enemy_elapsed,
			"background":[game.get_node("movingSceneBg/bg01").position.z,game.get_node("movingSceneBg/bg02").position.z],
			"bullets":bullets,"enemies":enemies})
		if progression:
			frames[-1].combination = game.combination
			frames[-1].bullet_type = game.bullet_type
	game.set_process(false)
	compare(reference.frames,frames,"frames")
	if not game.random_values.is_empty() or game.random_calls != reference.get("random_calls", []).size():
		failures.append("Gameplay random tape consumption differs")
	var scope := "480 automatic native frames with controlled enemies, contact score/death, HUD and restart; no arbitrary-seed, formation/prop, device-input or full-image equivalence" if combat else "48 automatic process frames with handler-level inputs before enemy encounters; no device-input or full-image equivalence"
	if progression:
		scope = "1500 automatic native frames with source-recorded input pursuit, two mode changes and controlled formation/prop decisions; no arbitrary-seed, device-input or full-image equivalence"
	var report := {"schema_version":1,"frames":frames,"checks":checks,"failures":failures,"maximum_numeric_error":maximum_numeric_error,"numeric_tolerance":0.00002,"native_process_frames":Engine.get_process_frames()-start_frame,"random_calls":game.random_calls,"engine":Engine.get_version_info().string,"reference_sha256":FileAccess.get_sha256(args[args.find("--reference")+1]),"game_sha256":FileAccess.get_sha256("res://game.gd"),"actor_sha256":FileAccess.get_sha256("res://actor.gd"),"scope":scope}
	report.physics = {"backend_setting":ProjectSettings.get_setting("physics/3d/physics_engine"),"separate_thread":ProjectSettings.get_setting("physics/3d/run_on_separate_thread",false),"ticks_per_second":ProjectSettings.get_setting("physics/common/physics_ticks_per_second",60)}
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(report,"\t"))
	print("Frame-loop checks: ",checks,"; failures: ",failures.size())
	for audio in game.find_children("*","AudioStreamPlayer",true,false):
		audio.stop()
	var deadline := Time.get_ticks_msec()+100
	while Time.get_ticks_msec()<deadline:
		await process_frame
	game.free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
