extends SceneTree
## Compare observed no-contact source trajectories with actual Godot rigid bodies.

class ProbeBody extends RigidBody2D:
	var samples: Array = []
	var gravity := Vector2.ZERO
	var sample_limit := 0
	func _integrate_forces(state: PhysicsDirectBodyState2D) -> void:
		if custom_integrator:
			state.linear_velocity += gravity * state.step
		if samples.size() < sample_limit:
			samples.append({"position": [state.transform.origin.x, -state.transform.origin.y], "velocity": [state.linear_velocity.x, -state.linear_velocity.y]})

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference_path := ""
	var output_path := ""
	for i in range(args.size() - 1):
		if args[i] == "--reference": reference_path = args[i + 1]
		if args[i] == "--output": output_path = args[i + 1]
	if reference_path.is_empty() or output_path.is_empty() or FileAccess.file_exists(output_path):
		printerr("Use --reference and a fresh --output JSON")
		quit(2)
		return
	var reference = JSON.parse_string(FileAccess.get_file_as_string(reference_path))
	if not reference is Dictionary or reference.get("version") != "1.0.1" or not reference.get("browser_errors", []).is_empty() or not reference.get("cases") is Array or reference.cases.is_empty():
		printerr("Expected clean Creator 1.0.1 source observations")
		quit(2)
		return
	var corrected := not args.has("--default-integrator")
	var failures: Array = []
	var observations: Array = []
	var checks := 0
	var maximum_error := 0.0
	for case in reference.cases:
		var dt := float(case.dt)
		var fps := roundi(1.0 / dt)
		if fps < 1 or fps > 1000 or absf(dt * fps - 1.0) > 0.000001 or case.samples.is_empty():
			printerr("Reference requires nonempty fixed-step cases")
			quit(2)
			return
		Engine.physics_ticks_per_second = fps
		var body := ProbeBody.new()
		body.position = Vector2(case.initial_position[0], -case.initial_position[1])
		body.linear_velocity = Vector2(case.initial_velocity[0], -case.initial_velocity[1])
		body.gravity = Vector2(case.gravity[0], -case.gravity[1])
		body.sample_limit = case.samples.size()
		body.custom_integrator = corrected
		body.linear_damp_mode = RigidBody2D.DAMP_MODE_REPLACE
		body.angular_damp_mode = RigidBody2D.DAMP_MODE_REPLACE
		body.can_sleep = false
		body.collision_layer = 0
		body.collision_mask = 0
		var shape := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = Vector2(case.shape_size[0], case.shape_size[1])
		shape.shape = rect
		body.add_child(shape)
		root.add_child(body)
		var area := root.world_2d.space
		PhysicsServer2D.area_set_param(area, PhysicsServer2D.AREA_PARAM_GRAVITY, body.gravity.length())
		PhysicsServer2D.area_set_param(area, PhysicsServer2D.AREA_PARAM_GRAVITY_VECTOR, body.gravity.normalized())
		while body.samples.size() < body.sample_limit:
			await physics_frame
		for i in range(case.samples.size()):
			for key in ["position", "velocity"]:
				for axis in range(2):
					checks += 1
					var error := absf(float(body.samples[i][key][axis]) - float(case.samples[i][key][axis]))
					maximum_error = maxf(maximum_error, error)
					if error > 0.002:
						failures.append({"fps":fps,"step":i+1,"field":key,"axis":axis,"error":error})
		observations.append({"fps":fps,"samples":body.samples.duplicate(true)})
		body.queue_free()
		await process_frame
	var report := {"passed":failures.is_empty(),"checks":checks,"maximum_error":maximum_error,"failures":failures,"custom_integrator":corrected,"engine":Engine.get_version_info().string,"observations":observations}
	var file := FileAccess.open(output_path, FileAccess.WRITE)
	if file == null:
		printerr("Cannot write output")
		quit(2)
		return
	file.store_string(JSON.stringify(report,"\t"))
	file.close()
	quit(0 if failures.is_empty() else 1)
