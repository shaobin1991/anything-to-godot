extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var arguments := OS.get_cmdline_user_args()
	var index := arguments.find("--cases")
	if index < 0 or index + 1 >= arguments.size():
		printerr("Pass --cases with a reference JSON path")
		quit(2)
		return
	var path: String = get_script().resource_path.get_base_dir().path_join("cocos2dx_2048_checks.gd")
	var checks = load(path).new()
	var report: Dictionary = await checks.run(self, arguments[index + 1])
	quit(0 if report.failures.is_empty() else 1)
