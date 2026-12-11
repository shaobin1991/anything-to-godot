extends SceneTree
## Inspect serialized character resources without entering the scene tree.

var errors: Array[String] = []
var gaps: Array[String] = []
var players: Array = []
var skins: Array = []
var checks := 0

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Usage: -- scene.tscn expectations.json")
		quit(2)
		return
	var expected = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	if not expected is Dictionary or not expected.get("players") is Dictionary or expected["players"].is_empty():
		push_error("Expectations require a nonempty players object: node path -> clip names")
		quit(2)
		return
	var packed = load(args[0])
	if not packed is PackedScene:
		push_error("Scene could not be loaded")
		quit(2)
		return
	var scene: Node = packed.instantiate()
	for path in expected["players"]:
		var player = scene.get_node_or_null(NodePath(path))
		checks += 1
		if not player is AnimationPlayer or not expected["players"][path] is Array or expected["players"][path].is_empty():
			errors.append(str(path) + ": expected AnimationPlayer and nonempty clip array")
			continue
		var available := Array(player.get_animation_list())
		players.append({"path": path, "available_clips": available, "expected_clips": expected["players"][path]})
		for clip in expected["players"][path]:
			checks += 1
			if not str(clip) in available:
				errors.append(str(path) + ": missing clip " + str(clip))
		for clip in available:
			var animation: Animation = player.get_animation(clip)
			var base: Node = player.get_node_or_null(player.root_node)
			if animation.get_track_count() == 0 and str(clip) in expected["players"][path]:
				errors.append(str(path) + ": expected clip has no tracks: " + str(clip))
			for track in animation.get_track_count():
				checks += 1
				if animation.track_get_key_count(track) == 0:
					errors.append(str(path) + ": empty track in " + str(clip))
				var track_path := animation.track_get_path(track)
				var target: Node = base.get_node_or_null(NodePath(track_path.get_concatenated_names())) if base != null else null
				if not track_path.is_empty() and not track_path.is_absolute() and track_path.get_name_count() == 0:
					target = base
				var label := str(path) + ": " + str(clip) + ": " + str(track_path)
				if target == null:
					errors.append(label + ": unresolved node")
					continue
				var kind := animation.track_get_type(track)
				if kind in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]:
					if track_path.get_subname_count() > 0:
						if not target is Skeleton3D or track_path.get_subname_count() != 1 or target.find_bone(track_path.get_subname(0)) < 0:
							errors.append(label + ": unresolved bone")
					elif not target is Node3D:
						errors.append(label + ": expected Node3D")
				else:
					gaps.append(label + ": non-transform track requires separate property/event validation")
	var nodes: Array[Node] = [scene]
	while not nodes.is_empty():
		var node: Node = nodes.pop_back()
		for child in node.get_children():
			nodes.append(child)
		if node is MeshInstance3D and node.skin != null:
			checks += 1
			var skeleton = node.get_node_or_null(node.skeleton) if not node.skeleton.is_empty() else null
			skins.append({"path": str(scene.get_path_to(node)), "skeleton": str(node.skeleton), "binds": node.skin.get_bind_count()})
			if not skeleton is Skeleton3D:
				errors.append(str(scene.get_path_to(node)) + ": skin has no valid Skeleton3D")
				continue
			if node.skin.get_bind_count() == 0:
				errors.append(str(scene.get_path_to(node)) + ": skin has no binds")
			for bind in node.skin.get_bind_count():
				var name: StringName = node.skin.get_bind_name(bind)
				var bone: int = skeleton.find_bone(name) if not name.is_empty() else node.skin.get_bind_bone(bind)
				if bone < 0 or bone >= skeleton.get_bone_count():
					errors.append(str(scene.get_path_to(node)) + ": unresolved skin bind " + str(bind))
	var report := {"schema_version": 1, "scope": "serialized-character-structure", "engine": Engine.get_version_info(),
		"scene_sha256": FileAccess.get_sha256(args[0]), "expectations_sha256": FileAccess.get_sha256(args[1]),
		"players": players, "skins": skins, "checks": checks, "errors": errors, "gaps": gaps,
		"passed": errors.is_empty(), "behavior_verified": false, "deformation_verified": false}
	scene.free()
	print(JSON.stringify(report))
	quit(0 if errors.is_empty() else 1)
