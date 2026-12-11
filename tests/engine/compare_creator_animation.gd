extends SceneTree

var failures: Array[String] = []
var samples := 0
var nodes := 0
var maximum := {"position": 0.0, "scale": 0.0, "quaternion_components": 0.0, "color": 0.0}

func _initialize() -> void:
	call_deferred("run")

func vector(value: Array) -> Vector3:
	return Vector3(value[0], value[1], value[2])

func record(kind: String, error: float, tolerance: float, context: String) -> void:
	maximum[kind] = maxf(maximum[kind], error)
	if not is_finite(error) or error > tolerance:
		failures.append(context + " " + kind + ": " + str(error))

func clear_animation_caches(node: Node) -> void:
	if node is AnimationPlayer:
		node.stop(true)
		node.clear_caches()
	for child in node.get_children():
		clear_animation_caches(child)

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var source_path := args[args.find("--reference") + 1]
	var output := args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Comparison output must be new")
		quit(2)
		return
	var source = JSON.parse_string(FileAccess.get_file_as_string(source_path))
	if source.get("engine") != "3.3.2" or not source.has("visual") or not source.get("browser_errors", ["missing"]).is_empty():
		printerr("Expected a valid original runtime animation oracle")
		quit(2)
		return
	var scene = load("res://Main.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	await process_frame
	for animation in source.visual.animations:
		var animation_root: Node = scene.get_node(animation.path)
		var player: AnimationPlayer = animation_root.get_node("AnimationPlayer")
		player.play(animation.name)
		player.pause()
		for sample in animation.samples:
			player.seek(sample.time, true)
			samples += 1
			for expected in sample.nodes:
				var node: Node = animation_root if expected.path.is_empty() else animation_root.get_node(expected.path)
				var position: Vector3
				var scale: Vector3
				var rotation: Quaternion
				if node is Node3D:
					position = node.position
					scale = node.scale
					rotation = node.quaternion
				else:
					position = Vector3(node.position.x, -node.position.y, 0)
					scale = Vector3(node.scale.x, node.scale.y, 1)
					rotation = Quaternion(Vector3(0, 0, 1), -node.rotation)
				var context: String = animation.path + "/" + expected.path + "@" + str(sample.time)
				record("position", position.distance_to(vector(expected.position)), 0.0002, context)
				record("scale", scale.distance_to(vector(expected.scale)), 0.0002, context)
				var quaternion := Quaternion(expected.rotation[0], expected.rotation[1], expected.rotation[2], expected.rotation[3])
				var sign_value := 1.0 if quaternion.dot(rotation) >= 0 else -1.0
				var difference := Vector4(rotation.x - quaternion.x * sign_value, rotation.y - quaternion.y * sign_value, rotation.z - quaternion.z * sign_value, rotation.w - quaternion.w * sign_value).length()
				record("quaternion_components", difference, 0.00001, context)
				if expected.color != null:
					var actual: Color = node.modulate
					for axis in range(4):
						record("color", absf(actual[axis] - float(expected.color[axis]) / 255.0), 1.0 / 255 + 0.000001, context)
				nodes += 1
	DirAccess.make_dir_recursive_absolute(output.get_base_dir())
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"schema_version": 1, "source_engine": source.engine, "target_engine": Engine.get_version_info().string, "source_sha256": FileAccess.get_sha256(source_path), "target_sha256": {"Main.tscn": FileAccess.get_sha256("res://Main.tscn"), "scene-data.json": FileAccess.get_sha256("res://scene-data.json")}, "samples": samples, "node_poses": nodes, "maximum_errors": maximum, "tolerances": {"position": 0.0002, "scale": 0.0002, "quaternion_components": 0.00001, "color": 1.0 / 255 + 0.000001}, "failures": failures, "scope": "Explicit animation clip-time poses; not full runtime clock or image equivalence"}, "\t"))
	for failure in failures.slice(0, 20):
		printerr(failure)
	print("Animation samples: ", samples, "; poses: ", nodes, "; failures: ", failures.size(), "; maximum errors: ", maximum)
	clear_animation_caches(scene)
	for audio in scene.find_children("*", "AudioStreamPlayer", true, false):
		audio.stop()
	# Audio mixing uses wall time even when --fixed-fps advances simulation faster.
	var audio_release_deadline := Time.get_ticks_msec() + 100
	while Time.get_ticks_msec() < audio_release_deadline:
		await process_frame
	# Release sampled children before the controller and its shared animation resources.
	for child in scene.get_children():
		child.free()
	scene.free()
	await process_frame
	quit(0 if failures.is_empty() else 1)
