extends SceneTree
## Read-only configuration check; it does not certify exported OS icons.

func _initialize() -> void:
	var errors: Array[String] = []
	var warnings: Array[String] = []
	var report := {"schema_version": 1, "scope": "application-icon-configuration", "errors": errors, "warnings": warnings, "overrides": []}
	var icon := str(ProjectSettings.get_setting("application/config/icon", ""))
	report["icon"] = icon
	var image := Image.new()
	if not icon.begins_with("res://") or image.load(icon) != OK:
		errors.append("Project icon must reference a readable image inside the target project.")
	else:
		report["size"] = [image.get_width(), image.get_height()]
		if image.get_width() != image.get_height():
			errors.append("Project icon must be square.")
		if mini(image.get_width(), image.get_height()) < 192:
			warnings.append("Source is below Android main-icon minimum 192x192; obtain higher-resolution source artwork.")
	var args := OS.get_cmdline_user_args()
	if args.size() == 2 and args[0] == "--source-icon":
		var source := args[1]
		if not FileAccess.file_exists(source) or FileAccess.get_sha256(source) != FileAccess.get_sha256(icon):
			errors.append("Project icon is not a byte-identical copy of the declared source icon.")
	elif not args.is_empty():
		errors.append("Usage: --source-icon <original PNG path> (optional)")
	var presets := ConfigFile.new()
	var result := presets.load("res://export_presets.cfg")
	if result == ERR_FILE_NOT_FOUND:
		warnings.append("No export presets; platform packaging is unverified.")
	elif result != OK:
		errors.append("Cannot parse export presets.")
	else:
		for section in presets.get_sections():
			if not section.begins_with("preset.") or section.ends_with(".options"):
				continue
			var options := section + ".options"
			var platform := str(presets.get_value(section, "platform", ""))
			if platform == "Windows Desktop" and not bool(presets.get_value(options, "application/modify_resources", true)):
				errors.append(section + ": Windows executable icon writing is disabled.")
			for key in presets.get_section_keys(options) if presets.has_section(options) else PackedStringArray():
				if key == "application/icon" or key.begins_with("launcher_icons/") or key.begins_with("icons/"):
					var path := str(presets.get_value(options, key, ""))
					if path.is_empty():
						continue
					report["overrides"].append({"preset": section, "key": key, "path": path})
					if not path.begins_with("res://") or not FileAccess.file_exists(path):
						errors.append(section + ": missing or non-project icon override: " + key)
			if platform == "Android":
				warnings.append(section + ": inspect adaptive foreground/background and themed masks in the installed launcher; fallback is not a layer conversion.")
	report["passed"] = errors.is_empty()
	report["platform_display_verified"] = false
	print(JSON.stringify(report))
	quit(0 if errors.is_empty() else 1)
