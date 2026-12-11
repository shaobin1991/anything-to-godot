extends SceneTree

var failures: Array[String] = []
var checks := 0

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition: failures.append(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 and args[0] == "--output" and not FileAccess.file_exists(args[1]))
	assert(args[1].is_absolute_path() and DirAccess.dir_exists_absolute(args[1].get_base_dir()))
	var version := Engine.get_version_info()
	assert(version.major == 4 and version.minor == 6 and version.patch == 3)
	assert(ProjectSettings.get_setting("physics/3d/physics_engine", "GodotPhysics3D") == "GodotPhysics3D")
	assert(Engine.physics_ticks_per_second == 60)
	var world := Node3D.new()
	root.add_child(world)
	var bodies: Array[RigidBody3D] = []
	for direction in [-1.0, 1.0]:
		var body := RigidBody3D.new()
		body.position = Vector3(direction, 0, 0)
		body.gravity_scale = 0
		body.linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
		body.linear_damp = 0
		body.linear_velocity = Vector3(-3.0 * direction, 0, 0)
		body.contact_monitor = true
		body.max_contacts_reported = 4
		body.set_meta("contact_seen", false)
		body.body_entered.connect(func(_other): body.set_meta("contact_seen", true))
		var collider := CollisionShape3D.new()
		var sphere := SphereShape3D.new()
		sphere.radius = 0.125
		collider.shape = sphere
		body.add_child(collider)
		world.add_child(body)
		bodies.append(body)
	var samples: Array = []
	for step in 40:
		await physics_frame
		await process_frame
		var body := bodies[0]
		var state := PhysicsServer3D.body_get_direct_state(body.get_rid())
		samples.append({"server_x":state.transform.origin.x, "node_x":body.position.x,
			"server_vx":state.linear_velocity.x, "node_vx":body.linear_velocity.x,
			"contacts":state.get_contact_count(), "callback":body.get_meta("contact_seen")})
	var contact := -1
	var callback := -1
	for i in samples.size():
		if contact < 0 and samples[i].contacts > 0: contact = i
		if callback < 0 and samples[i].callback: callback = i
		if i > 0:
			check(absf(samples[i].node_x - samples[i-1].server_x) < 0.000001, "published transform phase " + str(i))
			check(absf(samples[i].node_vx - samples[i-1].server_vx) < 0.000001, "published velocity phase " + str(i))
	check(contact >= 0, "native contact observed")
	check(callback == contact + 1, "callback publication phase")
	var wrong_phase_rejected := contact >= 0 and absf(samples[contact].server_vx - samples[contact].node_vx) > 1.0
	check(wrong_phase_rejected, "same-row mixed-phase control must differ at impact")
	var report := {"passed":failures.is_empty(), "checks":checks, "failures":failures,
		"engine":version.string, "server_contact":contact, "published_callback":callback,
		"wrong_phase_rejected":wrong_phase_rejected, "samples":samples,
		"scope":"GodotPhysics3D 4.6.3, 60 Hz, physics_frame/process_frame probe phases; no cross-engine collision parity"}
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	assert(output != null, "Cannot write physics phase report")
	output.store_string(JSON.stringify(report))
	world.free()
	quit(0 if failures.is_empty() else 1)
