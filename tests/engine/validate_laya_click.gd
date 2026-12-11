extends SceneTree

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var adapter = load(args[0]).new()
	var checks = []
	checks.append(adapter.release(Vector2.ZERO) == "")
	adapter.press("start", Vector2(20, 20))
	checks.append(adapter.release(Vector2(20, 20)) == "start")
	adapter.press("start", Vector2(20, 20))
	adapter.motion(Vector2(200, 200))
	adapter.motion(Vector2(20, 20))
	checks.append(adapter.release(Vector2(20, 20)) == "")
	adapter.press("start", Vector2(20, 20))
	checks.append(adapter.release(Vector2(30, 30)) == "start")
	adapter.press("start", Vector2(20, 20))
	checks.append(adapter.release(Vector2(30.5, 20)) == "")
	adapter.press("start", Vector2(20, 20))
	adapter.reset()
	checks.append(adapter.release(Vector2(20, 20)) == "")
	var passed: bool = checks.all(func(value): return value)
	print(JSON.stringify({"passed": passed, "checks": checks.size(), "scope": "CLICK threshold and original press token; scene hierarchy fallback is not implemented"}))
	quit(0 if passed else 1)
