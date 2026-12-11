extends SceneTree

var failures: Array[String] = []
var checks := 0

func check(value: bool, message: String) -> void:
	checks += 1
	if not value:
		failures.append(message)
		printerr(message)

func _initialize() -> void:
	call_deferred("run")

func source_nodes(node: Node) -> int:
	var count := 1 if node.has_meta("creator_source_ids") else 0
	for child in node.get_children():
		count += source_nodes(child)
	return count

func hold_animation(node: Node) -> void:
	if node is AnimationPlayer:
		if not node.autoplay.is_empty():
			node.play(node.autoplay)
			node.seek(0, true)
		node.pause()
	for child in node.get_children():
		hold_animation(child)

func player_red_samples(screenshot: Image) -> int:
	var count := 0
	for y in range(790, 915, 5):
		for x in range(285, 440, 5):
			var pixel := screenshot.get_pixel(x, y)
			if pixel.r > 0.3 and pixel.r > pixel.g * 1.8 and pixel.r > pixel.b * 1.5:
				count += 1
	return count

func run() -> void:
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(720, 1280)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180, 320)
	root.mode = Window.MODE_WINDOWED
	var args := OS.get_cmdline_user_args()
	var output := args[args.find("--output") + 1]
	check(not DirAccess.dir_exists_absolute(output), "Evidence output must be new")
	if not failures.is_empty():
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(output)
	var scene = load("res://Main.tscn").instantiate()
	root.add_child(scene)
	check(source_nodes(scene) == 66, "Source hierarchy contains 67 nodes, with UI camera represented by CanvasLayer")
	var camera: Camera3D = scene.get_node("Main Camera")
	check(camera.projection == Camera3D.PROJECTION_ORTHOGONAL and camera.size == 90, "Source half-height maps to Godot full orthographic height")
	var player: Node3D = scene.get_node("plane01")
	check(player.position == Vector3(0, 0, 15), "Player local position preserved")
	check(player.get_node("body").scale == Vector3(8, 8, 8), "Imported model scale preserved")
	check(player.get_node("body/plane01/Mesh").mesh.get_surface_count() > 0, "Imported mesh has native Godot surfaces")
	check(player.get_node("ContactArea/Shape").shape.size == Vector3(11, 1, 10), "Native trigger shape has original dimensions")
	check(not scene.get_node("Canvas/gameStart").visible and not scene.get_node("Canvas/game").visible and not scene.get_node("Canvas/gameOver").visible, "Authored page visibility preserved before gameplay lifecycle initialization")
	check(scene.get_node("movingSceneBg/stone/AnimationPlayer").has_animation("stoneAni"), "Native stone animation exists")
	check(is_equal_approx(scene.get_node("movingSceneBg/ball/AnimationPlayer").speed_scale, 0.2), "Source animation speed preserved")
	# Preview the source UIMain.start menu state while gameplay scripts remain pending.
	scene.get_node("Canvas/gameStart").visible = true
	hold_animation(scene)
	var target := camera.unproject_position(player.global_position)
	check(target.distance_to(Vector2(360, 853.333333)) < 0.001, "Player projects into the expected 720 by 1280 viewport")
	var screenshot: Image
	var rendered_frames := 0
	for i in range(120):
		await process_frame
		await RenderingServer.frame_post_draw
		screenshot = root.get_texture().get_image()
		rendered_frames += 1
		if player_red_samples(screenshot) > 15:
			break
	check(player_red_samples(screenshot) > 15, "Player aircraft is visibly rendered, not merely present in the tree")
	check(screenshot.get_size() == Vector2i(720, 1280), "Rendered image resolution")
	check(screenshot.get_pixel(360, 200).g > 0.1, "Background is rendered")
	check(screenshot.save_png(output.path_join("menu-preview.png")) == OK, "Screenshot saved")
	FileAccess.open(output.path_join("scene-validation.json"), FileAccess.WRITE).store_string(JSON.stringify({"schema_version": 1, "engine": Engine.get_version_info().string, "checks": checks, "failures": failures, "scope": "static scene at animation time zero; menu preview explicitly initialized; not gameplay or visual equivalence", "rendered_frames": rendered_frames, "player_red_samples": player_red_samples(screenshot), "player_screen_position": [target.x, target.y]}, "\t"))
	print("Creator scene checks: ", checks, "; failures: ", failures.size())
	quit(0 if failures.is_empty() else 1)
