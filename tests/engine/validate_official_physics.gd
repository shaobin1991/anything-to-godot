extends SceneTree

var failures: Array[String] = []
var checks := 0

func check(value: bool, description: String) -> void:
	checks += 1
	if not value:
		failures.append(description)
		printerr(description)

func _initialize() -> void:
	call_deferred("run")

func snapshot(frame: int, game: Node) -> Dictionary:
	var p: Vector2 = game.ball.position
	var v: Vector2 = game.ball.linear_velocity
	return {"frame": frame, "physics_frame": Engine.get_physics_frames(), "x": p.x, "y": p.y, "vx": v.x, "vy": v.y}

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[args.find("--output") + 1]
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	check(game.ball.position == Vector2(480, 370), "initial ball position")
	check(game.ball.linear_velocity == Vector2(0, -150), "source Y velocity inverted")
	check(game.platform.position == Vector2(480, 320), "initial platform position")
	var trace: Array = []
	var minimum_y := 1000.0
	for frame in range(301):
		# Capture after the completed physics step, before the following step.
		trace.append(snapshot(frame, game))
		minimum_y = minf(minimum_y, game.ball.position.y)
		if frame < 300:
			await physics_frame
			await process_frame
	check(minimum_y < 274.2, "ball passes through platform from below")
	check(absf(game.ball.position.y - 274.2) < 2.0, "ball lands on platform from above")
	check(absf(game.ball.linear_velocity.y) < 2.0, "landing stabilizes")
	check(not game.begin_drag(1, Vector2.ZERO), "empty point does not create drag")
	check(game.begin_drag(1, game.ball.position), "ball can be dragged")
	check(game.drags[1].pin is PinJoint2D, "drag uses the native point constraint")
	check(not game.begin_drag(1, game.ball.position), "duplicate pointer rejected")
	await physics_frame
	await process_frame
	trace.append(snapshot(301, game))
	game.move_drag(1, Vector2(600, 230))
	for frame in range(302, 331):
		await physics_frame
		await process_frame
		trace.append(snapshot(frame, game))
	check(game.ball.position.x > 550, "joint moves the ball")
	game.end_drag(1)
	for frame in range(331, 361):
		await physics_frame
		await process_frame
		trace.append(snapshot(frame, game))
	check(game.drags.is_empty(), "released pointer removes joint")
	var aligned := true
	for index in range(1, trace.size()):
		aligned = aligned and trace[index].physics_frame == trace[index - 1].physics_frame + 1
	check(aligned, "trace sampled exactly one physics tick per frame; use --fixed-fps 60")
	var source_comparison: Dictionary = {"status": "not_run"}
	if args.has("--reference"):
		var reference = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference") + 1]))
		var max_error := 0.0
		check(reference.trace.size() == trace.size(), "source and target trace lengths match")
		if reference.trace.size() == trace.size():
			for index in range(trace.size()):
				var actual := Vector2(trace[index].x, trace[index].y)
				var expected := Vector2(reference.trace[index].x, reference.trace[index].y)
				max_error = maxf(max_error, actual.distance_to(expected))
			check(max_error < 0.5, "all source positions within half a pixel, including drag")
			source_comparison = {"status": "position_compared", "frames": trace.size(), "max_position_error": max_error, "position_tolerance": 0.5, "source_commit": reference.source_commit, "velocity_parity": "not_claimed; inspect strict comparison and solver phase"}
	check(game.begin_drag(2, game.ball.position), "drag can restart")
	game._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	await process_frame
	check(game.drags.is_empty(), "focus loss cleans up drag")
	var report := {"schema_version": 1, "checks": checks, "failures": failures, "engine": Engine.get_version_info(), "trace": trace, "minimum_y": minimum_y, "source_comparison": source_comparison, "verification_scope": "Runtime checks and optional bounded source position comparison; no full equivalence claim"}
	var file := FileAccess.open(output.path_join("godot-validation.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(report, "\t"))
	print(JSON.stringify({"checks": checks, "failures": failures, "minimum_y": minimum_y}))
	game.queue_free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
