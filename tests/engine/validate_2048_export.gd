extends Node

func _ready() -> void:
	if OS.get_cmdline_user_args().has("--migration-check"):
		call_deferred("run")

func run() -> void:
	var arguments := OS.get_cmdline_user_args()
	var index := arguments.find("--cases")
	if index < 0 or index + 1 >= arguments.size():
		printerr("Pass --cases with a reference JSON path")
		get_tree().quit(2)
		return
	await get_tree().process_frame
	var current := get_tree().current_scene
	if current != null:
		get_tree().root.remove_child(current)
		current.free()
	var path: String = get_script().resource_path.get_base_dir().path_join("cocos2dx_2048_checks.gd")
	var checks = load(path).new()
	var report: Dictionary = await checks.run(get_tree(), arguments[index + 1])
	get_tree().quit(0 if report.failures.is_empty() else 1)
