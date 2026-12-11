extends SceneTree
const Geometry = preload("float32_geometry.gd")
func _initialize():
 var args := OS.get_cmdline_user_args()
 var native = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
 var mismatches: Array = []
 for index in native.samples.size():
  var sample = native.samples[index]
  var center := Vector2(sample.center.x,sample.center.y)
  var size := Vector2(sample.geometry_size.x,sample.geometry_size.y)
  var actual := Geometry.axis_aligned_bounds_size(center,size)
  if "--negative-size" in args: actual = size
  var expected := Vector2(sample.expected.x,sample.expected.y)
  if actual != expected: mismatches.append({"case":index,"expected_x":expected.x,"expected_y":expected.y,"actual_x":actual.x,"actual_y":actual.y})
 var invalid := not Geometry.axis_aligned_bounds_size(Vector2(NAN,0),Vector2.ONE).is_finite()
 invalid = invalid and not Geometry.axis_aligned_bounds_size(Vector2.ZERO,Vector2(INF,1)).is_finite()
 invalid = invalid and not Geometry.axis_aligned_bounds_size(Vector2.ZERO,Vector2(-1,1)).is_finite()
 invalid = invalid and not Geometry.axis_aligned_bounds_size(Vector2(3e38,0),Vector2(3e38,1)).is_finite()
 var zero := Geometry.axis_aligned_bounds_size(Vector2(2,3),Vector2.ZERO)==Vector2.ZERO
 var passed := mismatches.is_empty() and invalid and zero
 FileAccess.open(args[1],FileAccess.WRITE).store_string(JSON.stringify({"passed":passed,"native_cases":native.samples.size(),"invalid_inputs":invalid,"zero":zero,"mismatches":mismatches,"godot":Engine.get_version_info()},"  "))
 quit(0 if passed else 1)
