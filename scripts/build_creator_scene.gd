extends SceneTree

var data: Dictionary
var meshes: Dictionary = {}
var materials: Dictionary = {}
var unresolved: Array = []
var animation_nodes: Array = []
var counts := {"nodes": 0, "meshes": 0, "ui": 0, "colliders": 0, "bezier_channels": 0, "sampled_channels": 0, "label_fonts": 0, "baked_labels": 0, "color_corrected_opaque_materials": 0}

func _initialize() -> void:
	call_deferred("build")

func vector3(value: Dictionary, fallback := Vector3.ZERO) -> Vector3:
	return Vector3(value.get("x", fallback.x), value.get("y", fallback.y), value.get("z", fallback.z))

func color(value: Dictionary) -> Color:
	return Color8(int(value.get("r", 255)), int(value.get("g", 255)), int(value.get("b", 255)), int(value.get("a", 255)))

func add(parent: Node, node: Node, node_name: String) -> Node:
	node.name = node_name
	parent.add_child(node)
	return node

func build_meshes() -> void:
	for uuid in data.meshes:
		var mesh := ArrayMesh.new()
		for surface in data.meshes[uuid].surfaces:
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			for field in ["vertices", "normals", "uv", "uv2", "tangents", "colors", "indices"]:
				if not surface.has(field):
					continue
				var values: Array = surface[field]
				var slot: int = {"vertices": Mesh.ARRAY_VERTEX, "normals": Mesh.ARRAY_NORMAL, "uv": Mesh.ARRAY_TEX_UV, "uv2": Mesh.ARRAY_TEX_UV2, "tangents": Mesh.ARRAY_TANGENT, "colors": Mesh.ARRAY_COLOR, "indices": Mesh.ARRAY_INDEX}[field]
				if field in ["vertices", "normals"]:
					var packed := PackedVector3Array()
					for i in range(0, values.size(), 3):
						packed.append(Vector3(values[i], values[i + 1], values[i + 2]))
					arrays[slot] = packed
				elif field in ["uv", "uv2"]:
					var packed := PackedVector2Array()
					for i in range(0, values.size(), 2):
						packed.append(Vector2(values[i], values[i + 1]))
					arrays[slot] = packed
				elif field == "colors":
					var packed := PackedColorArray()
					for i in range(0, values.size(), 4):
						packed.append(Color(values[i], values[i + 1], values[i + 2], values[i + 3]))
					arrays[slot] = packed
				elif field == "indices":
					arrays[slot] = PackedInt32Array(values)
				else:
					arrays[slot] = PackedFloat32Array(values)
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		meshes[uuid] = mesh

func build_materials() -> void:
	var version := Engine.get_version_info()
	var compatibility: bool = version.major == 4 and version.minor == 6 and version.patch == 3 and ProjectSettings.get_setting("rendering/renderer/rendering_method") == "gl_compatibility"
	var color_lut: ImageTexture
	for uuid in data.materials:
		var source: Dictionary = data.materials[uuid]
		assert(source._effectAsset.__uuid__ == "a3cd009f-0ab0-420d-9278-b9fdab939bbc", "Only builtin-unlit is implemented")
		assert(int(source.get("_techIdx", 0)) in [0, 3], "Only opaque and alpha-blend unlit techniques are implemented")
		var material := StandardMaterial3D.new()
		material.set_meta("creator_source_material", str(uuid))
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		if int(source.get("_techIdx", 0)) == 3:
			material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			material.cull_mode = BaseMaterial3D.CULL_DISABLED
		var properties: Dictionary = source.get("_props", [{}])[0]
		if properties.has("mainTexture"):
			var path = data.textures[properties.mainTexture.__uuid__]
			assert(path != null, "Missing material texture")
			material.albedo_texture = load(path)
		if properties.has("mainColor"):
			material.albedo_color = color(properties.mainColor)
		if compatibility and int(source.get("_techIdx", 0)) == 0 and material.albedo_color == Color.WHITE and material.albedo_texture:
			if not color_lut:
				var adapter = load("res://creator_particles.gd").new()
				color_lut = adapter.compatibility_color_lut()
				adapter.free()
			var corrected := ShaderMaterial.new()
			corrected.set_meta("creator_source_material", str(uuid))
			corrected.shader = load("res://creator_unlit.gdshader")
			corrected.set_shader_parameter("source_texture", material.albedo_texture)
			corrected.set_shader_parameter("tint", material.albedo_color)
			corrected.set_shader_parameter("color_roundtrip_lut", color_lut)
			corrected.set_shader_parameter("color_roundtrip_enabled", true)
			materials[uuid] = corrected
			counts.color_corrected_opaque_materials += 1
		else:
			materials[uuid] = material

func make_sprite(source: Dictionary, owner_node: Node, size: Vector2, anchor: Vector2) -> void:
	var frame: Dictionary = data.sprites[source._spriteFrame.__uuid__]
	assert(not frame.rotated, "Rotated sprite frames need an explicit rule")
	var texture := AtlasTexture.new()
	texture.atlas = load(data.textures[frame.texture])
	texture.region = Rect2(frame.rect.x, frame.rect.y, frame.rect.width, frame.rect.height)
	var rect := TextureRect.new()
	rect.texture = texture
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_SCALE
	rect.position = Vector2(-anchor.x * size.x, -(1.0 - anchor.y) * size.y)
	rect.size = size
	rect.modulate = color(source._color)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add(owner_node, rect, "Sprite")
	counts.ui += 1

func make_label(source: Dictionary, owner_node: Node, size: Vector2, anchor: Vector2) -> void:
	var label := Label.new()
	label.text = source._string
	label.add_theme_font_size_override("font_size", int(source._fontSize))
	label.add_theme_color_override("font_color", color(source._color))
	var font: Font
	var source_path := str(owner_node.get_path()).trim_prefix("/root/")
	if data.get("label_fonts", {}).has(source_path):
		var captured: Dictionary = data.label_fonts[source_path]
		assert(int(captured.font_size) == int(source._fontSize))
		assert(captured.original_text == source._string and absf(float(captured.content_height) - size.y) < 0.00001)
		counts.label_fonts += 1
		var bitmap: FontFile = load("res://label-fonts/" + captured.font_file).duplicate(true)
		bitmap.allow_system_fallback = false
		var scale_y: float = captured.content_height / captured.canvas_height
		var baseline: float = captured.baseline * scale_y
		var line_height: float = float(source._lineHeight) * scale_y
		var ascent := baseline - (float(captured.content_height) - line_height) * 0.5
		var original_size := int(captured.font_size)
		var original_key := Vector2i(original_size, 0)
		var textures: Array[Image] = []
		for i in range(bitmap.get_texture_count(0, original_key)):
			textures.append(bitmap.get_texture_image(0, original_key, i))
		var glyph_rects := {}
		var glyph_textures := {}
		for glyph in captured.glyphs:
			glyph_rects[int(glyph.code)] = bitmap.get_glyph_uv_rect(0, original_key, int(glyph.code))
			glyph_textures[int(glyph.code)] = bitmap.get_glyph_texture_idx(0, original_key, int(glyph.code))
		# Fixed-point font units preserve browser fractional advances through native bitmap rounding.
		var units := 1024
		var cache_size := original_size * units
		var cache_key := Vector2i(cache_size, 0)
		bitmap.fixed_size = cache_size
		bitmap.fixed_size_scale_mode = TextServer.FIXED_SIZE_SCALE_ENABLED
		bitmap.set_cache_ascent(0, cache_size, ascent * units)
		bitmap.set_cache_descent(0, cache_size, (line_height - ascent) * units)
		for i in range(textures.size()): bitmap.set_texture_image(0, cache_key, i, textures[i])
		for glyph in captured.glyphs:
			var index := int(glyph.code)
			bitmap.set_glyph_advance(0, cache_size, index, Vector2(float(glyph.advance) * units, 0))
			bitmap.set_glyph_offset(0, cache_key, index, Vector2(0, -baseline * units))
			bitmap.set_glyph_size(0, cache_key, index, Vector2(float(glyph.width) * units, float(captured.content_height) * units))
			bitmap.set_glyph_uv_rect(0, cache_key, index, glyph_rects[index])
			bitmap.set_glyph_texture_idx(0, cache_key, index, glyph_textures[index])
		bitmap.remove_size_cache(0, original_key)
		# External .fnt references otherwise reload the unnormalized imported metrics at runtime.
		var normalized_path := "res://label-fonts/" + str(captured.font_file).get_basename() + ".res"
		assert(not FileAccess.file_exists(normalized_path))
		assert(ResourceSaver.save(bitmap, normalized_path) == OK)
		font = load(normalized_path)
	else:
		var system := SystemFont.new()
		system.font_names = PackedStringArray([source.get("_fontFamily", "Arial")])
		font = system
	label.add_theme_font_override("font", font)
	label.horizontal_alignment = int(source._horizontalAlign)
	label.vertical_alignment = int(source._verticalAlign)
	if int(source.get("_overflow", 0)) == 1:
		label.clip_text = true
		label.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
		if source.get("_enableWrapText", false):
			label.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	label.position = Vector2(-anchor.x * size.x, -(1.0 - anchor.y) * size.y)
	label.size = size
	var captured: Dictionary = data.get("label_fonts", {}).get(source_path, {})
	if captured.has("static_texture"):
		counts.baked_labels += 1
		label.set_script(load("res://creator_baked_label.gd"))
		label.source_text = captured.original_text
		label.source_color = color(source._color)
		var raster := TextureRect.new()
		raster.texture = load("res://label-fonts/" + captured.static_texture)
		raster.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		raster.size = size
		raster.modulate = color(source._color)
		raster.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add(label, raster, "SourceRaster")
	elif not captured.is_empty() and int(source.get("_overflow", 0)) == 1 and source.get("_enableWrapText", false):
		label.set_script(load("res://creator_clamped_label.gd"))
		label.source_color = color(source._color)
		label.source_line_height = float(source._lineHeight) * float(captured.content_height) / float(captured.canvas_height)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add(owner_node, label, "Label")
	counts.ui += 1

func build_animations() -> void:
	for binding in animation_nodes:
		var parent: Node = binding.node
		var settings: Dictionary = binding.settings
		var player := AnimationPlayer.new()
		if data.get("animation_clock", {}).get("first_update_zero", false):
			player.set_script(load("res://creator_animation_player.gd"))
		var library := AnimationLibrary.new()
		for reference in settings._clips:
			if not reference:
				continue
			var source: Dictionary = data.animations[reference.__uuid__]
			var animation := Animation.new()
			animation.length = source.duration
			animation.loop_mode = Animation.LOOP_LINEAR if source.loop else Animation.LOOP_NONE
			for channel in source.tracks:
				var target: Node = parent if channel.node.is_empty() else parent.get_node(channel.node)
				var property_name: String = {"position": "position", "scale": "scale", "eulerAngles": "rotation_degrees", "color": "modulate"}[channel.property]
				var axis := int(channel.axis)
				if target is Node2D and property_name in ["position", "scale"] and axis == 2:
					continue
				var subfield: String = ["r", "g", "b", "a"][axis] if property_name == "modulate" else ["x", "y", "z"][axis]
				var native_bezier: bool = channel.get("native_bezier", false)
				var track := animation.add_track(Animation.TYPE_BEZIER if native_bezier else Animation.TYPE_VALUE)
				animation.track_set_path(track, NodePath(str(parent.get_path_to(target)) + ":" + property_name + ":" + subfield))
				var factor := -1.0 if target is Node2D and property_name == "position" and axis == 1 else 1.0
				if property_name == "modulate":
					factor /= 255.0
				if native_bezier:
					counts.bezier_channels += 1
					var curve: Dictionary = channel.source_curve
					for i in range(curve._times.size()):
						var key: Dictionary = curve._values[i]
						var incoming := Vector2.ZERO
						var outgoing := Vector2.ZERO
						if i > 0:
							var span: float = curve._times[i] - curve._times[i - 1]
							var slope: float = (key.value - curve._values[i - 1].value) / span if int(curve._values[i - 1].interpolationMode) == 0 else key.get("leftTangent", 0)
							incoming = Vector2(-span / 3, -span * slope * factor / 3)
						if i + 1 < curve._times.size():
							var span: float = curve._times[i + 1] - curve._times[i]
							var slope: float = (curve._values[i + 1].value - key.value) / span if int(key.interpolationMode) == 0 else key.get("rightTangent", 0)
							outgoing = Vector2(span / 3, span * slope * factor / 3)
						animation.bezier_track_insert_key(track, curve._times[i], key.value * factor, incoming, outgoing)
				else:
					counts.sampled_channels += 1
					for i in range(channel.times.size()):
						animation.track_insert_key(track, channel.times[i], channel.values[i] * factor)
			library.add_animation(source.name, animation)
			if reference.__uuid__ == settings._defaultClip.__uuid__:
				player.speed_scale = source.speed
				if settings.playOnLoad:
					player.autoplay = source.name
		player.add_animation_library("", library)
		add(parent, player, "AnimationPlayer")
	animation_nodes.clear()

func make_node(source: Dictionary, parent: Node, ui := false) -> Node:
	var properties: Dictionary = source.properties
	var canvas := false
	var camera: Dictionary = {}
	var size := Vector2.ZERO
	var anchor := Vector2(0.5, 0.5)
	for component in source.components:
		if component.type == "cc.Canvas":
			canvas = true
		elif component.type == "cc.Camera":
			camera = component.properties
		elif component.type == "cc.UITransform":
			size = Vector2(component.properties._contentSize.width, component.properties._contentSize.height)
			anchor = Vector2(component.properties._anchorPoint.x, component.properties._anchorPoint.y)
	if ui and not camera.is_empty():
		return null
	var node: Node
	if canvas:
		node = CanvasLayer.new()
		node.transform.origin = Vector2(360, 640)
		ui = true
	elif ui:
		node = Node2D.new()
		var position := vector3(properties.get("_lpos", {}))
		node.position = Vector2(position.x, -position.y)
		var scale := vector3(properties.get("_lscale", {}), Vector3.ONE)
		node.scale = Vector2(scale.x, scale.y)
	else:
		node = Camera3D.new() if not camera.is_empty() else Node3D.new()
		node.rotation_order = EULER_ORDER_YZX
		node.position = vector3(properties.get("_lpos", {}))
		var rotation: Dictionary = properties.get("_lrot", {})
		node.quaternion = Quaternion(rotation.get("x", 0), rotation.get("y", 0), rotation.get("z", 0), rotation.get("w", 1))
		node.scale = vector3(properties.get("_lscale", {}), Vector3.ONE)
		if not camera.is_empty():
			assert(int(camera._projection) == 0)
			node.projection = Camera3D.PROJECTION_ORTHOGONAL
			node.size = float(camera._orthoHeight) * 2.0
			node.near = camera._near
			node.far = camera._far
			node.current = true
	add(parent, node, properties.get("_name", "SourceNode"))
	node.set_meta("creator_source_ids", source.source_ids)
	node.set_meta("creator_components", source.components)
	if node is CanvasItem or node is Node3D:
		node.visible = properties.get("_active", true)
	counts.nodes += 1
	var collider_added := false
	for component in source.components:
		var settings: Dictionary = component.properties
		if component.type == "cc.MeshRenderer":
			var instance := MeshInstance3D.new()
			instance.mesh = meshes[settings._mesh.__uuid__]
			for i in range(settings._materials.size()):
				if settings._materials[i]:
					instance.set_surface_override_material(i, materials[settings._materials[i].__uuid__])
			add(node, instance, "Mesh")
			counts.meshes += 1
		elif component.type == "cc.Sprite":
			make_sprite(settings, node, size, anchor)
		elif component.type == "cc.Label":
			make_label(settings, node, size, anchor)
		elif component.type == "cc.BoxCollider" and not collider_added:
			var area := Area3D.new()
			var shape := CollisionShape3D.new()
			var box := BoxShape3D.new()
			box.size = vector3(settings._size)
			shape.shape = box
			shape.position = vector3(settings._center)
			add(node, area, "ContactArea")
			add(area, shape, "Shape")
			area.collision_layer = 0
			area.collision_mask = 0
			collider_added = true
			counts.colliders += 1
		elif component.type == "cc.Animation":
			animation_nodes.append({"node": node, "settings": settings})
		elif component.type == "cc.ParticleSystem":
			var emitter := Node3D.new()
			emitter.set_meta("creator_source_version", str(data.get("source_creator_version", "")))
			emitter.set_script(load("res://creator_particles.gd"))
			emitter.set_meta("creator_particle_settings", settings)
			var reference: Dictionary = settings._materials[0]
			emitter.set_meta("creator_particle_material", data.particle_materials[reference.__uuid__])
			emitter.set_meta("creator_particle_texture", data.textures[settings.renderer._mainTexture.__uuid__])
			emitter.set_meta("creator_particle_gravity", Vector3(data.particle_gravity[0], data.particle_gravity[1], data.particle_gravity[2]))
			add(node, emitter, "Particles")
			unresolved.append({"node": str(node.get_path()), "type": component.type, "state": "native_cpu_adapter_requires_visual_comparison"})
		elif component.type in ["cc.BoxCollider", "cc.RigidBody", "cc.AudioSource", "cc.Button", "cc.BlockInputEvents"] or component.get("script"):
			unresolved.append({"node": str(node.get_path()), "type": component.type, "script": component.get("script"), "state": "pending"})
	for child in source.children:
		make_node(child, node, ui)
	return node

func set_owners(node: Node, owner_root: Node) -> void:
	for child in node.get_children():
		child.owner = owner_root
		set_owners(child, owner_root)

func build() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://scene-data.json"))
	if not data.get("label_fonts", {}).is_empty():
		ProjectSettings.set_setting("gui/common/snap_controls_to_pixels", false)
	for key in data.trees:
		var path: String = "res://Main.tscn" if key == "scene" else "res://prefabs/" + key + ".tscn"
		if FileAccess.file_exists(path):
			printerr("Refusing to overwrite an existing scene: ", path)
			quit(2)
			return
	build_meshes()
	build_materials()
	DirAccess.make_dir_recursive_absolute("res://prefabs")
	for key in data.trees:
		var node := make_node(data.trees[key], root)
		build_animations()
		set_owners(node, node)
		var packed := PackedScene.new()
		assert(packed.pack(node) == OK)
		var path: String = "res://Main.tscn" if key == "scene" else "res://prefabs/" + key + ".tscn"
		assert(ResourceSaver.save(packed, path) == OK)
		node.free()
	assert(counts.label_fonts == data.get("label_fonts", {}).size(), "Not all supplied label fonts matched scene nodes")
	var report := {"schema_version": 1, "counts": counts, "pending_components": unresolved, "verification": "scene_generated_only"}
	FileAccess.open("res://scene-build-report.json", FileAccess.WRITE).store_string(JSON.stringify(report, "\t"))
	ProjectSettings.set_setting("application/run/main_scene", "res://Main.tscn")
	assert(ProjectSettings.save() == OK)
	print(JSON.stringify(counts))
	quit()
