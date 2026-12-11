extends SceneTree

var failures: Array[String] = []
var checks := 0
const TOLERANCE = 0.00001

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition: failures.append(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 and args[0] == "--output" and args[1].is_absolute_path())
	assert(not FileAccess.file_exists(args[1]) and DirAccess.dir_exists_absolute(args[1].get_base_dir()))
	var version := Engine.get_version_info()
	assert(version.major == 4 and version.minor == 6 and version.patch == 3)
	assert(ProjectSettings.get_setting("physics/3d/physics_engine", "GodotPhysics3D") == "GodotPhysics3D")
	assert(Engine.physics_ticks_per_second == 60)
	var world := Node3D.new()
	root.add_child(world)
	var configs := [{"name":"baseline", "shape_bias":0.0, "iterations":16},
		{"name":"shape-low-bias", "shape_bias":0.2, "iterations":16},
		{"name":"more-iterations", "shape_bias":0.0, "iterations":32}]
	var results: Array = []
	var baseline := {}
	for config in configs:
		var space := world.get_world_3d().space
		PhysicsServer3D.space_set_param(space, PhysicsServer3D.SPACE_PARAM_SOLVER_ITERATIONS, config.iterations)
		for speed in [1.0, 3.0, 6.0]:
			for separation in [2.0, 2.02]:
				var bodies: Array[RigidBody3D] = []
				for sign_value in [-1.0, 1.0]:
					var body := RigidBody3D.new()
					body.position.x = sign_value * separation / 2.0
					body.linear_velocity.x = -sign_value * speed
					body.gravity_scale = 0
					body.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
					body.angular_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
					body.linear_damp = 0
					body.angular_damp = 0
					body.can_sleep = false
					body.max_contacts_reported = 4
					var material := PhysicsMaterial.new()
					material.friction = 0
					material.bounce = 0.125
					body.physics_material_override = material
					var collider := CollisionShape3D.new()
					var sphere := SphereShape3D.new()
					sphere.radius = 0.125
					sphere.custom_solver_bias = config.shape_bias
					collider.shape = sphere
					body.add_child(collider)
					world.add_child(body)
					bodies.append(body)
				var impact := {}
				for step in 90:
					await physics_frame
					await process_frame
					var state := PhysicsServer3D.body_get_direct_state(bodies[0].get_rid())
					if state.get_contact_count() > 0:
						impact = {"step":step, "x":state.transform.origin.x, "vx":state.linear_velocity.x}
						break
				var key := str([speed, separation])
				check(not impact.is_empty(), config.name + key + " contact")
				if not impact.is_empty():
					check(absf(impact.vx + 0.25 * speed) <= TOLERANCE, config.name + key + " rebound")
					if config.name == "baseline":
						baseline[key] = impact
					elif baseline.has(key):
						check(absf(impact.vx - baseline[key].vx) <= TOLERANCE, config.name + key + " rebound invariant")
				results.append({"config":config, "speed":speed, "separation":separation, "impact":impact})
				for body in bodies: body.free()
	var position_control := false
	for result in results:
		var key := str([result.speed, result.separation])
		if result.config.name == "shape-low-bias" and not result.impact.is_empty() and baseline.has(key):
			position_control = position_control or absf(result.impact.x - baseline[key].x) > 0.0001
	check(position_control, "shape-bias position control must distinguish correction from rebound")
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	assert(output != null, "Cannot write contact-response report")
	output.store_string(JSON.stringify({"passed":failures.is_empty(), "checks":checks, "failures":failures,
		"engine":version.string, "results":results, "position_control":position_control,
		"scope":"GodotPhysics3D equal-mass head-on sphere contacts; no source-engine parity"}))
	world.free()
	quit(0 if failures.is_empty() else 1)
