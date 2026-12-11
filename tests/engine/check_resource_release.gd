extends SceneTree

const ReleaseCheck = preload("resource_release.gd")
var checks: Array = []


func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var retained = RefCounted.new()
	var reference = weakref(retained)
	checks.append({"name": "retained-reference-times-out", "passed": not await ReleaseCheck.wait_for_release(self, [reference], 0)})
	retained = null
	checks.append({"name": "released-reference-succeeds", "passed": await ReleaseCheck.wait_for_release(self, [reference], 0)})

	var player := AudioStreamPlayer.new()
	var clip := AudioStreamWAV.new()
	clip.format = AudioStreamWAV.FORMAT_16_BITS
	clip.mix_rate = 48000
	var pcm := PackedByteArray()
	pcm.resize(96000)
	pcm.fill(1)
	clip.data = pcm
	player.stream = clip
	root.add_child(player)
	player.play()
	var playback_reference = weakref(player.get_stream_playback())
	var stream_reference = weakref(clip)
	clip = null
	checks.append({"name": "audio-resources-live-before-stop", "passed": not ReleaseCheck.all_released([playback_reference, stream_reference])})
	player.stop()
	player.queue_free()
	await process_frame
	await process_frame
	checks.append({"name": "private-audio-released-after-stop", "passed": await ReleaseCheck.wait_for_release(self, [playback_reference, stream_reference])})
	var passed := true
	for check in checks:
		passed = passed and check.passed
	print("RESOURCE_RELEASE:" + JSON.stringify({"passed": passed, "checks": checks, "engine": Engine.get_version_info()}))
	quit(0 if passed else 1)
