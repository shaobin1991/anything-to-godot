extends SceneTree

var checks := 0
var failures: Array[String] = []

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output))
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	game.random_values = [0.5]
	var prop = game.create_bullet_prop()
	prop.motion_initialized = true
	prop.motion_position.assign([0.0, 0.0, 8.49999999999988])
	prop.write_motion_position()
	await physics_frame
	await process_frame
	check(prop.position.z == 8.5, "Native position rounds to touching while source remains separated")
	var shape: CollisionShape3D = prop.area.get_node("Shape")
	prop.area.force_update_transform()
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape.shape
	query.transform = shape.global_transform
	query.collision_mask = 2
	query.collide_with_areas = true
	query.collide_with_bodies = false
	check(not game.get_world_3d().direct_space_state.intersect_shape(query).is_empty(), "Native query returns rounded touching candidate")
	check(prop.rounded_box_candidate_is_separated(game.player), "Source doubles reject native false positive")
	game.resolve_contact(game.player, game.player.generation, prop, prop.generation, true)
	check(prop.active and game.bullet_type == 1, "Rejected native candidate does not pick up the prop")
	prop.motion_position[2] = 8.5
	prop.write_motion_position()
	check(not prop.rounded_box_candidate_is_separated(game.player), "Exact touching is retained")
	prop.motion_position[2] = 8.50000000000012
	prop.write_motion_position()
	check(not prop.rounded_box_candidate_is_separated(game.player), "Small genuine overlap is retained")
	game.resolve_contact(game.player, game.player.generation, prop, prop.generation, true)
	check(not prop.active and game.bullet_type == 2, "Accepted native candidate changes the weapon once")
	game.resolve_contact(game.player, game.player.generation, prop, prop.generation, true)
	check(game.bullet_type == 2, "Stale pooled candidate has no second effect")
	var report := {"schema_version":1,"checks":checks,"failures":failures,"scope":"Native float32 false-positive rejection for untransformed tutorial boxes; exact touch, overlap and stale generation handling","game_sha256":FileAccess.get_sha256("res://game.gd"),"actor_sha256":FileAccess.get_sha256("res://actor.gd")}
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify(report,"\t"))
	for audio in game.find_children("*","AudioStreamPlayer",true,false):
		audio.stop()
	var deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < deadline:
		await process_frame
	game.free()
	await process_frame
	print("Contact precision checks: ", checks, "; failures: ", failures.size())
	quit(0 if failures.is_empty() else 1)
