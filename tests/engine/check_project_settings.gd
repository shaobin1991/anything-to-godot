extends SceneTree

# Run against a disposable project with --headless; no scene/pixel parity claim.
func encode(value: Variant) -> Variant:
	if value is Color:
		return {"$type": "Color", "values": [value.r, value.g, value.b, value.a]}
	return value

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or FileAccess.file_exists(args[1]):
		push_error("Provide expected-settings.json and a new report path")
		quit(2)
		return
	var parser := JSON.new()
	if parser.parse(FileAccess.get_file_as_string(args[0])) != OK or not parser.data is Dictionary:
		push_error("Expected a nonempty JSON settings object")
		quit(2)
		return
	var expected: Dictionary = parser.data
	if expected.is_empty() or expected.size() > 64:
		push_error("Expected 1..64 named settings")
		quit(2)
		return
	var config := ConfigFile.new()
	var parse_error := config.load("res://project.godot")
	var checks: Array = []
	var passed: bool = parse_error == OK
	for key in expected:
		var wanted: Variant = expected[key]
		var supported: bool = typeof(wanted) in [TYPE_NIL, TYPE_BOOL, TYPE_INT, TYPE_FLOAT, TYPE_STRING]
		if wanted is Dictionary and wanted.get("$type") == "Color":
			var values: Variant = wanted.get("values")
			if values is Array and values.size() == 4:
				supported = true
				for value in values:
					if typeof(value) != TYPE_INT and typeof(value) != TYPE_FLOAT: supported = false
			if supported: wanted = Color(values[0], values[1], values[2], values[3])
		var present := ProjectSettings.has_setting(key)
		var actual: Variant = ProjectSettings.get_setting_with_override(key) if present else null
		var same_type: bool = typeof(actual) == typeof(wanted) or (typeof(actual) in [TYPE_INT, TYPE_FLOAT] and typeof(wanted) in [TYPE_INT, TYPE_FLOAT])
		var valid: bool = supported and present and same_type and actual == wanted
		checks.append({"key": key, "expected": encode(wanted), "actual": encode(actual), "passed": valid})
		passed = passed and valid
	var report := {"passed": passed, "checks": checks.size(), "details": checks,
		"config_parse_error": parse_error, "engine": Engine.get_version_info(),
		"project_sha256": FileAccess.get_sha256("res://project.godot"),
		"expectations_sha256": FileAccess.get_sha256(args[0]),
		"scope": "Effective scalar/Color project settings only; not rendered output"}
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	if output == null:
		push_error("Cannot create settings report")
		quit(1)
		return
	output.store_string(JSON.stringify(report, "  "))
	output.close()
	quit(0 if passed else 1)
