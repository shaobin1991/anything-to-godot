@tool
extends MeshInstance2D
## Static native UI geometry. Edit the exported arrays, not the derived mesh.

@export var points := PackedVector2Array():
	set(value):
		points = value
		_rebuild()
@export var texcoords := PackedVector2Array():
	set(value):
		texcoords = value
		_rebuild()
@export var vertex_colors := PackedColorArray():
	set(value):
		vertex_colors = value
		_rebuild()
@export var triangles := PackedInt32Array():
	set(value):
		triangles = value
		_rebuild()


func _ready():
	_rebuild()


func _rebuild():
	if not is_inside_tree():
		return
	if points.is_empty() or texcoords.size() != points.size() or vertex_colors.size() != points.size() or triangles.is_empty() or triangles.size() % 3 != 0:
		mesh = null
		return
	for index in triangles:
		if index < 0 or index >= points.size():
			mesh = null
			return
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_TEX_UV] = texcoords
	arrays[Mesh.ARRAY_COLOR] = vertex_colors
	arrays[Mesh.ARRAY_INDEX] = triangles
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	mesh = result
