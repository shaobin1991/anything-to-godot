extends SceneTree

var game
var mismatches: Array[String] = []
var scalar_checks := 0

func _initialize() -> void:
	call_deferred("run")

func vec(value: Vector3) -> Array:
	return [value.x, value.y, value.z]

func bullets() -> Array:
	var result := []
	for bullet in game.bullets.get_children():
		result.append({"position": vec(bullet.position), "speed": bullet.speed, "direction": bullet.direction, "enemy": bullet.enemy_bullet, "group": bullet.group})
	return result

func clear() -> void:
	for actor in game.actors.duplicate():
		if actor != game.player:
			game.pool_actor(actor)

func formation() -> Array:
	var result := []
	for enemy in game.enemies.get_children():
		result.append({"position": vec(enemy.position), "speed": enemy.speed, "need_bullet": enemy.need_bullet})
	return result

func compare(expected, actual, path: String) -> void:
	if expected is Dictionary and actual is Dictionary:
		if expected.size() != actual.size():
			mismatches.append(path + ": dictionary size")
		for key in expected:
			if not actual.has(key):
				mismatches.append(path + ": missing " + key)
			else:
				compare(expected[key], actual[key], path + "." + key)
	elif expected is Array and actual is Array:
		if expected.size() != actual.size():
			mismatches.append(path + ": array length")
		else:
			for i in range(expected.size()):
				compare(expected[i], actual[i], path + "[" + str(i) + "]")
	else:
		scalar_checks += 1
		if (expected is float or expected is int) and (actual is float or actual is int):
			if not is_finite(float(actual)) or abs(float(expected) - float(actual)) > 0.00001:
				mismatches.append(path + ": " + str(expected) + " != " + str(actual))
		elif expected != actual:
			mismatches.append(path + ": " + str(expected) + " != " + str(actual))

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference_path := args[args.find("--reference") + 1]
	var output := args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Comparison output must be new")
		quit(2)
		return
	var reference = JSON.parse_string(FileAccess.get_file_as_string(reference_path))
	if reference.get("engine") != "3.3.2" or reference.get("source_commit") != "2aa02adc51144327a163356f019a77560eb04460" or not reference.get("browser_errors", ["missing"]).is_empty():
		printerr("Invalid source oracle identity or source runtime errors")
		quit(2)
		return
	game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	await process_frame
	var cases := {}
	cases.initial = {"position": vec(game.player.position), "life": game.player.life, "shoot_time": game.settings.shootTime, "plane_speed": game.plane_speed}
	game.press()
	game.release()
	cases.first_click = {"started": game.is_game_start, "shooting": game.shooting, "menu": game.menu.visible}
	game.press()
	game.drag(Vector2(100, 50))
	cases.drag = vec(game.player.position)
	game.advance(1.0 / 60)
	cases.first_shot = bullets()
	game.release()
	clear()
	for kind in range(1, 4):
		game.bullet_type = kind
		game.create_player_bullets()
		var before := bullets()
		for actor in game.bullets.get_children():
			actor.advance(0.001)
		cases[["m", "h", "s"][kind - 1]] = {"before": before, "after": bullets()}
		clear()
	game.restart_game()
	game.shooting = true
	game.advance(0.1)
	var exact: int = game.bullets.get_child_count()
	game.advance(0.0001)
	cases.timer_boundary = [exact, game.bullets.get_child_count()]
	game.shooting = false
	clear()
	var source_enemy: Dictionary = reference.cases.enemy
	game.random_values = [0.25 if source_enemy.name == "plane02" else 0.75, (float(source_enemy.position[0]) + 25.5) / 51.0]
	var enemy = game.create_enemy()
	cases.enemy = {"name": enemy.source_name, "position": vec(enemy.position), "speed": enemy.speed, "need_bullet": enemy.need_bullet}
	enemy.advance(0.5)
	cases.enemy.exact_threshold_shots = game.bullets.get_child_count()
	enemy.advance(0.001)
	cases.enemy.after = vec(enemy.position)
	cases.enemy.bullets = bullets()
	enemy.shoot_elapsed = 0.49
	game.pool_actor(enemy)
	enemy = game.spawn("enemy01" if source_enemy.name == "plane02" else "enemy02", game.enemies)
	cases.enemy.retained_timer = enemy.shoot_elapsed
	clear()
	game.create_combination1()
	cases.formation1 = formation()
	clear()
	game.create_combination2()
	cases.formation2 = formation()
	clear()
	game.random_values = [0.5 if reference.cases.prop.name == "bulletH" else 0.1]
	var prop = game.create_bullet_prop()
	prop.advance(0.001)
	cases.prop = {"name": prop.source_name, "position": vec(prop.position), "speed": prop.speed, "x_speed": prop.prop_x_speed}
	game.resolve_contact(game.player, game.player.generation, prop, prop.generation)
	cases.prop.bullet_type = game.bullet_type
	clear()
	game.player.init_player()
	cases.life = []
	cases.blood_scale = []
	for i in range(5):
		game.player.damage()
		cases.life.append(game.player.life)
		cases.blood_scale.append(game.player.blood_face.scale.x)
	game.add_score()
	game.add_score()
	game.advance(0)
	cases.game_over = {"started": game.is_game_start, "visible": game.over_page.visible, "score": game.over_score.text, "bullets": game.bullets.get_child_count(), "enemies": game.enemies.get_child_count()}
	game.restart_game()
	cases.restart = {"started": game.is_game_start, "life": game.player.life, "score": game.score, "bullet_type": game.bullet_type, "position": vec(game.player.position)}
	game.game_over()
	game.return_main()
	cases.return_main = {"started": game.is_game_start, "menu": game.menu.visible, "over": game.over_page.visible}
	var expected: Dictionary = reference.cases.duplicate(true)
	expected.erase("ignored_contact_life")
	compare(expected, cases, "cases")
	DirAccess.make_dir_recursive_absolute(output.get_base_dir())
	var report := {"schema_version": 1, "source_engine": reference.engine, "target_engine": Engine.get_version_info().string, "source_oracle_sha256": FileAccess.get_sha256(reference_path), "target_script_sha256": {"game.gd": FileAccess.get_sha256("res://game.gd"), "actor.gd": FileAccess.get_sha256("res://actor.gd")}, "cases": cases.size(), "scalar_checks": scalar_checks, "numeric_tolerance": 0.00001, "mismatches": mismatches, "excluded": {"ignored_contact_life": "Source backend's duplicate-collider workaround has no direct target callback; semantic native contacts checked separately"}, "scope": "Original component-method outputs; not full frame-loop, physics, audio or visual parity", "actual": cases}
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify(report, "\t"))
	for message in mismatches:
		printerr(message)
	print("Creator source comparisons: ", cases.size(), "; scalar checks: ", scalar_checks, "; mismatches: ", mismatches.size())
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	var audio_release_deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < audio_release_deadline:
		await process_frame
	game.free()
	await process_frame
	quit(0 if mismatches.is_empty() else 1)
