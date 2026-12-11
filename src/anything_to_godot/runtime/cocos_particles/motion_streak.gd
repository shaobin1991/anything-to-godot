class_name CocosMotionStreak
extends Node2D
## Cocos2d-x 3.16 fast-mode strip; see MOTION-STREAK-NOTICE.txt.
@export var texture: Texture2D
## Enable for ordinary PNGs loaded with Cocos 3.16's default premultiplication.
## Disable for already-premultiplied assets or a source loader with it disabled.
@export var source_png_premultiplied := true
@export var fade := 0.4
@export var minimum_segment := 5.0
@export var stroke := 20.0
@export var source_frames_per_second := 60.0
var points: Array[Vector2] = []
var lifetimes: Array[float] = []
var edges: Array[Vector2] = []
var previous_count := 0
var uv: Array[Vector2] = []
var scalar := PackedFloat32Array([0])
var rendered_mesh: ArrayMesh
var prepared_texture: Texture2D
var prepared_source: Texture2D
var prepared_premultiplication := false

func f32(value: float) -> float:
	scalar[0] = value
	return scalar[0]

func step(delta: float, screen_point: Vector2) -> void:
	var point := Vector2(screen_point.x,-screen_point.y)
	var decay := f32(delta*f32(1.0/fade))
	var kept_points: Array[Vector2] = []
	var kept_lives: Array[float] = []
	var kept_edges: Array[Vector2] = []
	for i in points.size():
		var life := f32(lifetimes[i]-decay)
		if life > 0:
			kept_points.append(points[i])
			kept_lives.append(life)
			kept_edges.append_array([edges[i*2],edges[i*2+1]])
	points = kept_points
	lifetimes = kept_lives
	edges = kept_edges
	var count := points.size()
	# Director stores a float interval; its float reciprocal is then promoted
	# to double before multiplying fade. At 60 Hz this truncates to 25 points.
	var source_interval := f32(1.0/source_frames_per_second)
	var source_fps := f32(1.0/source_interval)
	var append_point := count < int(f32(fade)*source_fps)+2
	var segment := stroke/5.0 if minimum_segment == -1.0 else minimum_segment
	var minimum_squared := segment*segment
	if count > 0:
		if points[-1].distance_squared_to(point) < minimum_squared:
			append_point = false
		if count > 1 and points[-2].distance_squared_to(point) < minimum_squared*2:
			append_point = false
	if append_point:
		points.append(point)
		lifetimes.append(1.0)
		edges.append_array([Vector2.ZERO,Vector2.ZERO])
		if count > 0:
			polygon(count if count > 1 else 0,1 if count > 1 else 2)
	if not points.is_empty() and previous_count != points.size():
		uv.clear()
		var interval := f32(1.0/points.size())
		for i in points.size():
			uv.append_array([Vector2(0,f32(interval*i)),Vector2(1,f32(interval*i))])
		previous_count = points.size()
	queue_redraw()

func perpendicular(value: Vector2) -> Vector2:
	return Vector2(-value.y,value.x)

func polygon(offset: int, length: int) -> void:
	var end := offset+length
	if end <= 1: return
	for i in range(offset,end):
		var p := points[i]
		var normal := Vector2.ZERO
		if i == 0:
			normal = perpendicular((p-points[i+1]).normalized())
		elif i == end-1:
			normal = perpendicular((points[i-1]-p).normalized())
		else:
			var forward := (points[i+1]-p).normalized()
			var backward := (points[i-1]-p).normalized()
			var angle := acos(clampf(forward.dot(backward),-1,1))
			if angle < deg_to_rad(70):
				normal = perpendicular(((forward+backward)*.5).normalized())
			elif angle < deg_to_rad(170):
				normal = ((forward+backward)*.5).normalized()
			else:
				normal = perpendicular((points[i+1]-points[i-1]).normalized())
		normal *= stroke*.5
		edges[i*2] = p+normal
		edges[i*2+1] = p-normal
	for i in range(maxi(0,offset-1),end-1):
		var a := edges[i*2]
		var b := edges[i*2+3]
		var c := edges[i*2+1]
		var d := edges[i*2+2]
		var ab := b-a
		var cd := d-c
		var denominator := ab.cross(cd)
		var valid := a != b and c != d and denominator != 0
		var crossing := (c-a).cross(cd)/denominator if valid else -1.0
		if not valid or crossing < 0 or crossing > 1:
			var swap := edges[i*2+2]
			edges[i*2+2] = edges[i*2+3]
			edges[i*2+3] = swap

func prepare_texture() -> Texture2D:
	if texture == prepared_source and source_png_premultiplied == prepared_premultiplication:
		return prepared_texture
	prepared_source = texture
	prepared_premultiplication = source_png_premultiplied
	prepared_texture = texture
	if texture != null and source_png_premultiplied:
		prepared_texture = null
		var image := texture.get_image()
		if image == null or image.is_empty():
			push_error("MotionStreak requires a readable PNG texture")
			return null
		if image.is_compressed() and image.decompress() != OK:
			push_error("MotionStreak texture decompression failed")
			return null
		image.convert(Image.FORMAT_RGBA8)
		var data := image.get_data()
		# Premultiply texels before filtering, using Cocos 3.16's integer formula.
		for i in range(0, data.size(), 4):
			for channel in 3:
				data[i + channel] = (int(data[i + channel]) * (int(data[i + 3]) + 1)) >> 8
		prepared_texture = ImageTexture.create_from_image(Image.create_from_data(image.get_width(), image.get_height(), image.has_mipmaps(), Image.FORMAT_RGBA8, data))
	return prepared_texture

func _draw() -> void:
	if points.size() < 2 or texture == null: return
	var drawing_texture := prepare_texture()
	if drawing_texture == null: return
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	for i in edges.size():
		vertices.append(Vector2(edges[i].x,-edges[i].y))
		colors.append(Color(1,1,1,floorf(lifetimes[i/2]*255)/255.0))
	var indices := PackedInt32Array()
	for i in range(edges.size()-2):
		indices.append_array([i,i+1,i+2])
	# Canvas drawing keeps a RID, so retain the mesh until the next redraw.
	rendered_mesh = make_mesh(vertices,colors,indices)
	draw_mesh(rendered_mesh,drawing_texture)

func make_mesh(vertices: PackedVector2Array, colors: PackedColorArray, indices: PackedInt32Array) -> ArrayMesh:
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = PackedVector2Array(uv)
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return mesh
