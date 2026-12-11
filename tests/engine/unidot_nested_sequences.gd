extends SceneTree
class FakeObject extends RefCounted:
	var keys := {}
class FakeMeta extends RefCounted:
	var guid := "probe"
	var dependency_guids := {}
	var meta_dependency_guids := {}
	var prefab_dependency_guids := {}
	func log_debug(_id, _message): pass
	func log_fail(_id, message): push_error(message)
func instantiate(_meta, _id, _utype, _type):
	return FakeObject.new()
func _initialize():
	call_deferred("run")
func run():
	var parser = load("res://yaml_parser.gd").new()
	var meta := FakeMeta.new()
	var yaml := "fileFormatVersion: 2\nguid: abc\nTextureImporter:\n  spriteSheet:\n    sprites: []\n    outline:\n    - - {x: -2, y: -2}\n      - {x: -2, y: 2}\n    - - {x: 3, y: 4}\n      - {x: 5, y: 6}\n    physicsShape:\n    - - {x: 1, y: 2}\n      - {x: 3, y: 4}\n    bones: []\n  userData: after\n"
	var output
	for line in yaml.split("\n"):
		var found = parser.parse_line(line,meta,true,instantiate)
		if found != null:
			output = found
	var passed := false
	if output != null:
		var sheet = output.keys.get("spriteSheet",{})
		passed = sheet.get("outline") == [[Vector2(-2,-2),Vector2(-2,2)],[Vector2(3,4),Vector2(5,6)]] and sheet.get("physicsShape") == [[Vector2(1,2),Vector2(3,4)]] and sheet.get("bones") == [] and output.keys.get("userData") == "after"
	var args := OS.get_cmdline_user_args()
	FileAccess.open(args[0],FileAccess.WRITE).store_string(JSON.stringify({"passed":passed,"keys":str(output.keys) if output != null else "null"}))
	quit(0 if passed else 1)
