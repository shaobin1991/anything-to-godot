class_name Float32Geometry
extends RefCounted
## Explicit source-space float32 arithmetic; see spec 0034.

static func axis_aligned_bounds_size(center: Vector2, geometry_size: Vector2) -> Vector2:
	if not center.is_finite() or not geometry_size.is_finite() or geometry_size.x < 0 or geometry_size.y < 0:
		return Vector2(NAN, NAN)
	var values := PackedFloat32Array([center.x, center.y, geometry_size.x, geometry_size.y])
	var half := PackedFloat32Array([values[2] * 0.5, values[3] * 0.5])
	var bounds := PackedFloat32Array([values[0] - half[0], values[1] - half[1], values[0] + half[0], values[1] + half[1]])
	for value in bounds:
		if not is_finite(value):
			return Vector2(NAN, NAN)
	var dimensions := PackedFloat32Array([bounds[2] - bounds[0], bounds[3] - bounds[1]])
	if not is_finite(dimensions[0]) or not is_finite(dimensions[1]):
		return Vector2(NAN, NAN)
	return Vector2(dimensions[0], dimensions[1])
