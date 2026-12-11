extends SceneTree


func _initialize():
	call_deferred("check")


func check():
	var args := OS.get_cmdline_user_args()
	var context = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var report = JSON.parse_string(FileAccess.get_file_as_string("res://sprite-draft-report.json"))
	var scene = load("res://Sprites.tscn").instantiate()
	if report.has("camera"):
		root.size = Vector2i(report.camera.width, report.camera.height)
	elif report.has("ui"):
		root.size = Vector2i(report.ui.width, report.ui.height)
	root.add_child(scene)
	await process_frame
	if report.has("camera"):
		scene.get_node(report.camera.target).force_update_scroll()
	var observed := []
	var passed := true
	var pixels = JSON.parse_string(FileAccess.get_file_as_string(args[2])) if args.size() > 2 else null
	var camera_source
	if report.has("camera"):
		for entry in context.scenes:
			if entry.asset == report.source_scene:
				for camera in entry.cameras:
					if camera.object_id == report.camera.object_id:
						camera_source = camera
	for mapping in report.mapping:
		var source
		for entry in context.scenes:
			if entry.asset == report.source_scene:
				for sprite in entry.sprites:
					if sprite.object_id == mapping.object_id:
						source = sprite
		var node = scene.get_node(mapping.target)
		passed = passed and node.texture.get_width() == source.source_width and node.texture.get_height() == source.source_height
		var rect: Rect2 = node.get_rect()
		var transform: Transform2D = node.get_global_transform()
		var corners := [rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)]
		var bounds := Rect2(transform * corners[0], Vector2.ZERO)
		for corner in corners:
			bounds = bounds.expand(transform * corner)
		var center = source.bounds_center
		var extent = source.bounds_extents
		var units: float = report.pixels_per_unit
		var expected := Rect2((center.x - extent.x) * units, -(center.y + extent.y) * units, extent.x * 2 * units, extent.y * 2 * units)
		var error: float = max((bounds.position - expected.position).length(), (bounds.size - expected.size).length())
		passed = passed and error < 0.002
		var tint := Color(source.color.r * source.material_tint.r, source.color.g * source.material_tint.g, source.color.b * source.material_tint.b, source.color.a * source.material_tint.a)
		var tint_error: float = max(abs(node.modulate.r - tint.r), abs(node.modulate.g - tint.g), abs(node.modulate.b - tint.b), abs(node.modulate.a - tint.a))
		passed = passed and tint_error < 0.000001
		if camera_source != null:
			var depth: float = source.world_position.z - camera_source.position.z
			var visible: bool = source.visible and (int(camera_source.culling_mask) & (1 << int(source.layer))) != 0 and depth >= camera_source.near and depth <= camera_source.far
			passed = passed and node.is_visible_in_tree() == visible
		var pixel_error := 0.0
		if pixels != null:
			var matched := false
			for sample in pixels.sprites:
				if sample.local_id == source.local_id and sample.asset == source.asset:
					matched = true
					var image: Image = node.texture.get_image()
					var actual: Color = image.get_pixel(int(node.region_rect.position.x + 1.5 * image.get_width() / source.texture_width), int(node.region_rect.end.y - 1.5 * image.get_height() / source.texture_height))
					var wanted := Color(sample.color.r, sample.color.g, sample.color.b, sample.color.a)
					pixel_error = max(abs(actual.r - wanted.r), abs(actual.g - wanted.g), abs(actual.b - wanted.b), abs(actual.a - wanted.a))
			var pixel_tolerance := 0.01 if source.asset.to_lower().ends_with(".jpg") else 0.005
			passed = passed and matched and pixel_error < pixel_tolerance
		observed.append({"id": mapping.object_id, "bounds": str(bounds), "expected": str(expected), "error": error, "tint_error": tint_error, "pixels_checked": pixels != null, "pixel_error": pixel_error if pixels != null else null})
	var projections := []
	if camera_source != null:
		for sample in camera_source.points:
			var actual: Vector2 = root.canvas_transform * Vector2(sample.world.x * report.pixels_per_unit, -sample.world.y * report.pixels_per_unit)
			var expected := Vector2(sample.viewport.x * report.camera.width, (1.0 - sample.viewport.y) * report.camera.height)
			var error: float = (actual - expected).length()
			passed = passed and error < 0.002
			projections.append({"actual": str(actual), "expected": str(expected), "error": error})
	var ui_frames := []
	var ui_images := []
	if report.has("ui"):
		var originals := {}
		for entry in context.scenes:
			if entry.asset == report.source_scene:
				for rect in entry.ui.rects:
					originals[rect.object_id] = rect
		for mapping in report.ui.mapping:
			var source = originals[mapping.object_id]
			var frame: Control = scene.get_node("UI/" + mapping.target)
			var basis: Transform2D = frame.get_global_transform_with_canvas()
			var corners := [Vector2(0, frame.size.y), Vector2.ZERO, Vector2(frame.size.x, 0), frame.size]
			var error := 0.0
			for i in 4:
				var wanted := Vector2(source.screen_corners[i].x, source.screen_corners[i].y)
				error = max(error, (basis * corners[i] - wanted).length())
			passed = passed and error < 0.002
			var text_ok := true
			if mapping.has("image_target"):
				var image: MeshInstance2D = scene.get_node("UI/" + mapping.image_target)
				var wanted = source.image
				var image_ok: bool = image.mesh != null and image.mesh.get_surface_count() == 1
				var error_image := 0.0
				if image_ok:
					var arrays: Array = image.mesh.surface_get_arrays(0)
					var vertices = arrays[Mesh.ARRAY_VERTEX]
					var uvs = arrays[Mesh.ARRAY_TEX_UV]
					var colors = arrays[Mesh.ARRAY_COLOR]
					var indices = arrays[Mesh.ARRAY_INDEX]
					image_ok = vertices.size() == wanted.vertices.size() and uvs.size() == wanted.uvs.size() and indices.size() == wanted.triangles.size()
					if image_ok:
						for i in vertices.size():
							error_image = max(error_image, (Vector2(vertices[i].x, vertices[i].y) - Vector2(wanted.vertices[i].x, wanted.vertices[i].y)).length())
							error_image = max(error_image, (uvs[i] - Vector2(wanted.uvs[i].x, 1.0 - wanted.uvs[i].y)).length())
							var color = wanted.colors[i]
							error_image = max(error_image, abs(colors[i].r - color.r), abs(colors[i].g - color.g), abs(colors[i].b - color.b), abs(colors[i].a - color.a))
						for i in indices.size():
							image_ok = image_ok and indices[i] == wanted.triangles[i]
				image_ok = image_ok and error_image < 0.00001 and abs(image.modulate.a - wanted.inherited_alpha) < 0.000001 and image.visible == wanted.active
				image_ok = image_ok and max(abs(image.modulate.r - wanted.renderer_color.r), abs(image.modulate.g - wanted.renderer_color.g), abs(image.modulate.b - wanted.renderer_color.b)) < 0.000001
				if wanted.has_sprite:
					image_ok = image_ok and image.texture != null and image.texture.get_width() == wanted.source_width and image.texture.get_height() == wanted.source_height
				passed = passed and image_ok
				ui_images.append({"id": mapping.image_id, "matched": image_ok, "mesh_error": error_image})
			if mapping.has("text_target"):
				var label: Label = scene.get_node("UI/" + mapping.text_target)
				text_ok = label.text == source.text.content and label.horizontal_alignment == int(source.text.alignment) % 3 and label.vertical_alignment == floori(float(source.text.alignment) / 3.0) and label.get_theme_font_size("font_size") == int(source.text.font_size)
				var color: Color = label.get_theme_color("font_color")
				text_ok = text_ok and max(abs(color.r - source.text.color.r), abs(color.g - source.text.color.g), abs(color.b - source.text.color.b), abs(color.a - source.text.color.a)) < 0.000001
				passed = passed and text_ok
			ui_frames.append({"id": mapping.object_id, "corner_error": error, "text_properties_matched": text_ok})
	FileAccess.open(args[1], FileAccess.WRITE).store_string(JSON.stringify({"passed": passed, "sprites": observed, "camera_points": projections, "ui_frames": ui_frames, "ui_images": ui_images}, "  "))
	scene.free()
	quit(0 if passed else 1)
