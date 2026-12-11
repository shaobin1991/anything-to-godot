extends SceneTree

class Receiver extends Node:
	var events: Array
	func receive(result: Dictionary) -> void:
		events.append(result)

var checks: Array = []
var events: Array = []

func _initialize() -> void:
	call_deferred("run")

func check(name: String, passed: bool) -> void:
	checks.append({"name": name, "passed": passed})

func receive(result: Dictionary) -> void:
	events.append(result)

func request(service: Node, expected: String, reward: bool, simulated: bool) -> void:
	events.clear()
	service.show_rewarded_video("revive", receive)
	check(expected + "-deferred", events.is_empty())
	await process_frame
	await process_frame
	check(expected + "-once", events.size() == 1)
	if events.size() == 1:
		check(expected + "-result", events[0] == {"placement": "revive", "backend": "mock" if simulated else "stub",
			"simulated": simulated, "status": expected, "reward_earned": reward})

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.has("--output") or args.find("--output") + 1 >= args.size():
		printerr("Expected --output NEW_JSON")
		quit(2)
		return
	var output: String = args[args.find("--output") + 1]
	if FileAccess.file_exists(output):
		printerr("Ad service evidence must use a fresh path")
		quit(2)
		return
	var script = load("res://ad_service.gd")
	var service = script.new()
	root.add_child(service)
	check("stub-unavailable", not service.is_ad_available("revive"))
	await request(service, "unsupported", false, false)
	service.backend = service.Backend.MOCK
	service.mock_available = false
	check("mock-unavailable", not service.is_ad_available("revive"))
	await request(service, "unavailable", false, true)
	service.mock_available = true
	check("mock-available", service.is_ad_available("revive"))
	for test in [[service.MockOutcome.COMPLETED, "completed", true],
		[service.MockOutcome.FAILED, "failed", false], [service.MockOutcome.CANCELLED, "cancelled", false]]:
		service.mock_outcome = test[0]
		await request(service, test[1], test[2], true)
	service.mock_outcome = service.MockOutcome.COMPLETED
	events.clear()
	service.show_rewarded_video("revive", receive)
	check("busy-unavailable", not service.is_ad_available("revive"))
	service.show_rewarded_video("second", receive)
	service.mock_outcome = service.MockOutcome.FAILED
	service.backend = service.Backend.STUB
	await process_frame
	await process_frame
	check("overlap-and-config-capture", events.size() == 2 and events[0].status == "completed" and events[0].reward_earned
		and events[0].backend == "mock" and events[1].status == "busy" and not events[1].reward_earned)
	service.backend = service.Backend.MOCK
	check("busy-cleared", service.is_ad_available("revive"))
	events.clear()
	service.show_rewarded_video("", receive)
	await process_frame
	check("empty-placement", not service.is_ad_available("") and events.size() == 1 and events[0].status == "invalid_placement")
	events.clear()
	var receiver := Receiver.new()
	receiver.events = events
	root.add_child(receiver)
	service.show_rewarded_video("revive", receiver.receive)
	receiver.free()
	await process_frame
	check("destroyed-callback-owner", events.is_empty() and service.is_ad_available("revive"))
	receiver = Receiver.new()
	receiver.events = events
	root.add_child(receiver)
	service.show_rewarded_video("revive", receiver.receive)
	receiver.queue_free()
	await process_frame
	check("queued-callback-owner", events.is_empty())
	service.show_rewarded_video("revive", receive)
	root.remove_child(service)
	root.add_child(service)
	await process_frame
	check("service-exit-invalidates", events.is_empty() and service.is_ad_available("revive"))
	service.show_rewarded_video("revive", receive)
	service.free()
	await process_frame
	check("destroyed-service", events.is_empty())
	var report := FileAccess.open(output, FileAccess.WRITE)
	if report == null:
		printerr("Cannot create ad evidence: ", FileAccess.get_open_error())
		quit(2)
		return
	report.store_string(JSON.stringify({"schema_version": 1, "engine": Engine.get_version_info().string,
		"checks": checks, "passed": checks.all(func(test): return test.passed),
		"scope": "Local stub/mock branches only; no real SDK or advertisement"}, "\t"))
	report.close()
	quit(0 if checks.all(func(test): return test.passed) else 1)
