extends SceneTree

func digest(bytes: PackedByteArray) -> String:
	var context := HashingContext.new()
	assert(context.start(HashingContext.HASH_SHA256) == OK)
	assert(context.update(bytes) == OK)
	return context.finish().hex_encode()

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.has("--source") and args.has("--output"))
	var source: String = args[args.find("--source") + 1]
	var output: String = args[args.find("--output") + 1]
	assert(not FileAccess.file_exists(output), "Validation output must be new")
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scene-data.json"))
	var results: Array = []
	var passed: bool = not data.get("texture_imports", {}).is_empty()
	for path: String in data.get("texture_imports", {}):
		var config := ConfigFile.new()
		var settings_match := config.load(path + ".import") == OK
		for key: String in data.texture_imports[path]:
			settings_match = settings_match and config.get_value("params", key, null) == data.texture_imports[path][key]
		var texture: Texture2D = load(path)
		var native := texture.get_image()
		var original := Image.load_from_file(source.path_join(path.trim_prefix("res://")))
		assert(original != null and native != null, "Texture inputs must be readable")
		native.convert(Image.FORMAT_RGBA8)
		original.convert(Image.FORMAT_RGBA8)
		var pixels_match := native.get_size() == original.get_size() and native.get_data() == original.get_data()
		passed = passed and settings_match and pixels_match
		results.append({"path": path, "settings_match": settings_match, "pixels_match": pixels_match,
			"source_rgba8_sha256": digest(original.get_data()), "native_rgba8_sha256": digest(native.get_data())})
	FileAccess.open(output, FileAccess.WRITE).store_string(JSON.stringify({"passed": passed, "engine": Engine.get_version_info().string,
		"textures": results, "scope": "Declared particle PNG import settings and decoded RGBA8 pixel equality; not rendering equivalence"}, "\t"))
	quit(0 if passed else 1)
