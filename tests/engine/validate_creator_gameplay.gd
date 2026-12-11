extends SceneTree

var failures: Array[String] = []
var checks := 0
var game

func check(value: bool, message: String) -> void:
	checks += 1
	if not value:
		failures.append(message)
		printerr(message)

func _initialize() -> void:
	call_deferred("run")

func click_event(pressed: bool, position: Vector2, device: int = 0) -> void:
	var event := InputEventMouseButton.new()
	event.device = device
	event.button_index = MOUSE_BUTTON_LEFT
	event.pressed = pressed
	event.position = position
	event.global_position = position
	root.push_input(event, true)

func settle() -> void:
	for i in range(6):
		await physics_frame
		await process_frame

func press_button(button: Control) -> void:
	var center := button.get_global_transform_with_canvas() * (button.size * 0.5)
	var motion := InputEventMouseMotion.new()
	motion.position = center
	root.push_input(motion, true)
	click_event(true, center)
	click_event(false, center)

func clear_actors() -> void:
	for actor in game.actors.duplicate():
		if actor != game.player:
			game.pool_actor(actor)

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[args.find("--output") + 1]
	if DirAccess.dir_exists_absolute(output):
		printerr("Evidence output must be new")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(output)
	root.size = Vector2i(720, 1280)
	game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	await process_frame
	check(not game.is_game_start and game.menu.visible, "Menu is opened by the ported startup lifecycle")
	check(game.player.life == 5 and not game.player.is_die, "Initial player life")
	check(game.player.area.collision_layer == 2 and game.player.area.collision_mask == 52, "Native source trigger filtering")
	check(game.audio_players.size() == 6 and game.audio_players.bgm.playing, "Audio resources and background playback initialized")
	click_event(true, Vector2(360, 640))
	click_event(false, Vector2(360, 640))
	check(game.is_game_start and not game.shooting and not game.menu.visible, "First click starts without shooting")
	click_event(true, Vector2(360, 640))
	var motion := InputEventMouseMotion.new()
	motion.position = Vector2(460, 690)
	motion.relative = Vector2(100, 50)
	motion.button_mask = MOUSE_BUTTON_MASK_LEFT
	root.push_input(motion, true)
	check(game.shooting and game.player.position.is_equal_approx(Vector3(5, 0, 17.5)), "Native mouse event drag uses source gain and Y convention")
	game.advance(1.0 / 60)
	check(game.bullets.get_child_count() == 1, "First held shot uses authored 0.1-second interval and initial timer")
	if game.bullets.get_child_count() == 0:
		quit(1)
		return
	var bullet = game.bullets.get_child(0)
	check(bullet.position.is_equal_approx(Vector3(5, 0, 10.5)), "Player bullet starts seven units ahead")
	click_event(false, Vector2(460, 690))
	game.advance(0.001)
	check(not game.shooting and bullet.position.z == 9.5, "Release stops shooting; bullet movement remains per frame")
	clear_actors()
	game.bullet_type = 2
	game.create_player_bullets()
	check(game.bullets.get_child_count() == 2, "H creates two bullets")
	check(is_equal_approx(game.bullets.get_child(0).position.x, 2.5) and is_equal_approx(game.bullets.get_child(1).position.x, 7.5), "H offsets preserved")
	clear_actors()
	game.bullet_type = 3
	game.create_player_bullets()
	check(game.bullets.get_child_count() == 3 and game.bullets.get_child(1).direction == 1 and game.bullets.get_child(2).direction == 3, "S creates center and diagonal bullets")
	clear_actors()
	game.random_values = [0.0, 0.5]
	var enemy = game.create_enemy()
	check(enemy.position == Vector3(0, 0, -50) and enemy.speed == 0.5 and enemy.need_bullet, "Controlled source random range selects enemy kind and integer position")
	enemy.advance(0.5)
	check(game.bullets.get_child_count() == 0, "Enemy firing threshold is strictly greater")
	enemy.advance(0.001)
	check(game.bullets.get_child_count() == 1 and game.bullets.get_child(0).group == 16, "Enemy bullet overrides default prefab collision group")
	enemy.shoot_elapsed = 0.49
	game.pool_actor(enemy)
	var reused = game.spawn("enemy01", game.enemies)
	check(reused == enemy and reused.shoot_elapsed == 0.49, "Object pool preserves source enemy timer state")
	clear_actors()
	game.create_combination1()
	check(game.enemies.get_child_count() == 5 and game.enemies.get_child(4).position == Vector3(20, 0, -50), "First formation")
	clear_actors()
	game.create_combination2()
	check(game.enemies.get_child_count() == 7 and game.enemies.get_child(3).position == Vector3(0, 0, -45), "Second formation")
	clear_actors()
	game.random_values = [0.9]
	var prop = game.create_bullet_prop()
	check(prop.source_name == "bulletM", "Source duplicate-H branch is preserved for the third random outcome")
	prop.advance(0.001)
	check(prop.position.is_equal_approx(Vector3(14.7, 0, -49.7)), "Prop speed and horizontal reversal")
	clear_actors()
	game.player.position = Vector3(0, 0, 15)
	await settle()
	game.create_enemy_bullet(game.player.position - Vector3(0, 0, 6))
	await settle()
	check(game.player.life == 4 and game.bullets.get_child_count() == 0, "Native area contact damages once and pools the enemy bullet")
	game.random_values = [0.0, 0.5]
	enemy = game.create_enemy()
	enemy.position = game.player.position
	await settle()
	check(game.player.life == 3 and game.score == 1 and not enemy.active, "Native enemy contact damages once and scores once")
	clear_actors()
	for i in range(3):
		game.create_enemy_bullet(game.player.position - Vector3(0, 0, 6))
		await settle()
		check(game.player.life == 2 - i, "Reused native trigger enters again after pooling: hit " + str(i + 1))
	check(game.player.life == 0 and game.player.is_die, "Five native contacts kill the player")
	game.advance(0)
	check(not game.is_game_start and game.over_page.visible and game.actors.size() == 1, "Game over displays settlement and clears active pools")
	check(game.over_score.text == "1" and not game.shooting, "Settlement score and shooting state")
	press_button(game.over_page.get_node("reStart/Button"))
	check(game.is_game_start and game.player.life == 5 and game.score == 0 and game.bullet_type == 1 and game.player.position == Vector3(0, 0, 15), "Restart resets round state and life")
	game.game_over()
	press_button(game.over_page.get_node("returnMain/Button"))
	check(not game.is_game_start and game.menu.visible and not game.over_page.visible, "Return to menu")
	click_event(true, Vector2(360, 640))
	click_event(false, Vector2(360, 640))
	check(game.is_game_start and game.player.life == 5, "A new game can start from the returned menu")
	game.game_over()
	game.return_main()
	var touch := InputEventScreenTouch.new()
	touch.position = Vector2(360, 640)
	touch.pressed = true
	root.push_input(touch, true)
	click_event(true, touch.position, InputEvent.DEVICE_ID_EMULATION)
	check(game.is_game_start and not game.shooting, "First touch does not also shoot through mouse emulation")
	touch.pressed = false
	root.push_input(touch, true)
	click_event(false, touch.position, InputEvent.DEVICE_ID_EMULATION)
	touch.pressed = true
	root.push_input(touch, true)
	check(game.shooting, "Second touch enables shooting")
	var touch_drag := InputEventScreenDrag.new()
	touch_drag.position = Vector2(460, 690)
	touch_drag.relative = Vector2(100, 50)
	root.push_input(touch_drag, true)
	motion.device = InputEvent.DEVICE_ID_EMULATION
	root.push_input(motion, true)
	check(game.player.position.is_equal_approx(Vector3(5, 0, 17.5)), "Touch movement is applied once despite emulated mouse motion")
	touch.pressed = false
	root.push_input(touch, true)
	click_event(false, touch_drag.position, InputEvent.DEVICE_ID_EMULATION)
	check(not game.shooting, "Touch release stops shooting")
	FileAccess.open(output.path_join("gameplay-validation.json"), FileAccess.WRITE).store_string(JSON.stringify({"schema_version": 1, "engine": Engine.get_version_info().string, "checks": checks, "failures": failures, "scope": "ported flow and native contacts; source parity, particles and full visuals still pending"}, "\t"))
	print("Creator gameplay checks: ", checks, "; failures: ", failures.size())
	for audio in game.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	# Audio mixing uses wall time even when --fixed-fps advances simulation faster.
	var audio_release_deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < audio_release_deadline:
		await process_frame
	game.free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
