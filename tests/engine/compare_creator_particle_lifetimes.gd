extends SceneTree

class SeedInput:
	extends RefCounted
	var seed := 0
	var calls := 0
	var last_call := 2
	func next() -> float:
		calls += 1
		return (float(seed)+0.5)/233280 if calls == last_call else 0.5

var failures: Array[String] = []
var checks := 0
var maximum_error := 0.0

func constant(value: float) -> Dictionary:
	return {"mode":0,"constant":value}

func ranged() -> Dictionary:
	return {"mode":3,"constantMin":0.0,"constantMax":1.0}

func keys(kind: String) -> Array:
	return ["velocity_x","velocity_y","velocity_z"] if kind == "velocity" else [kind]

func compare(value: float, actual: float, name: String) -> void:
	checks += 1
	var error := absf(value-actual)
	maximum_error = maxf(maximum_error,error)
	if not is_finite(error) or error > 0.00002: failures.append(name+": "+str([value,actual]))

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference")+1]))
	var output: String = args[args.find("--output")+1]
	assert(not FileAccess.file_exists(output) and reference.engine == "3.3.2")
	assert(PackedInt32Array([0x01020304]).to_byte_array()[0] == 4)
	var sampler = load("res://creator_particles.gd")
	var summaries: Array = []
	for test in reference.cases:
		var encoded := PackedInt32Array()
		encoded.resize(int(test.checks))
		var index := 0
		for seed in range(233280):
			var ratios: Dictionary = sampler.source_lifetime_ratios(seed)
			for key in keys(test.kind):
				encoded[index] = roundi(float(ratios[key])*233280)
				index += 1
		var hashing := HashingContext.new()
		assert(hashing.start(HashingContext.HASH_SHA256) == OK and hashing.update(encoded.to_byte_array()) == OK)
		var actual_hash := hashing.finish().hex_encode()
		checks += int(test.checks)
		if actual_hash != test.selector_uint32_le_sha256: failures.append(test.kind+": selector-domain hash mismatch")
		summaries.append({"kind":test.kind,"checks":test.checks,"native_hash":actual_hash,"source_hash":test.selector_uint32_le_sha256})
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	for emitter in game.find_children("Particles","Node3D",true,false): emitter.automatic=false;emitter.clear_particles()
	var flame: Node3D = game.get_node("plane01/tailFlame/flame01")
	flame.reparent(game)
	flame.transform=Transform3D.IDENTITY
	var emitter=flame.get_node("Particles")
	assert(emitter.source_birth_sampling)
	var settings: Dictionary=emitter.settings
	settings.simulationSpeed=1.0
	settings.startLifetime=constant(10)
	settings.startSizeX=constant(1)
	settings.startSizeY=constant(1)
	settings.startSize3D=false
	settings.startRotation3D=true
	settings.renderer._renderMode=0
	settings.gravityModifier=constant(0)
	for axis in ["startRotationX","startRotationY","startRotationZ"]: settings[axis]=constant(0)
	var bindings := 0
	for test in reference.cases:
		for module in ["_shapeModule","_colorOverLifetimeModule","_sizeOvertimeModule","_velocityOvertimeModule","_rotationOvertimeModule","_textureAnimationModule"]: settings[module]._enable=false
		settings.startSpeed=constant(1 if test.kind == "speed" else 0)
		if test.kind == "rotation": settings._rotationOvertimeModule._enable=true;settings._rotationOvertimeModule.z=ranged()
		if test.kind in ["velocity","speed"]:
			settings._velocityOvertimeModule._enable=true
			for axis in ["x","y","z"]: settings._velocityOvertimeModule[axis]=ranged() if test.kind == "velocity" else constant(0)
			settings._velocityOvertimeModule.speedModifier=ranged() if test.kind == "speed" else constant(1)
		if test.kind == "size": settings._sizeOvertimeModule._enable=true;settings._sizeOvertimeModule.size=ranged()
		if test.kind == "frame":
			settings._textureAnimationModule._enable=true
			settings._textureAnimationModule.startFrame=constant(0)
			settings._textureAnimationModule.frameOverTime=ranged()
			settings._textureAnimationModule.numTilesX=1
			settings._textureAnimationModule.numTilesY=1
			settings._textureAnimationModule.cycleCount=1
		for sample in test.samples:
			var stream:=SeedInput.new()
			stream.seed=int(sample.seed)
			stream.last_call=3 if test.kind == "frame" else 2
			emitter.random_provider=stream.next
			emitter.restart(false)
			emitter.emit_one(1.0/60)
			var state: Dictionary=emitter.particles[0]
			var particle: CPUParticles3D=state.node
			var actual: Array=[]
			match test.kind:
				"rotation": actual=[deg_to_rad(particle.angular_velocity_min)]
				"velocity": actual=[state.birth_velocity.x,state.birth_velocity.y,state.birth_velocity.z]
				"speed": actual=[particle.initial_velocity_min]
				"size": actual=[particle.scale_amount_curve.sample_baked(0)]
				"frame": actual=[particle.anim_offset_min]
			for axis in range(actual.size()):
				compare(sample.values[axis],actual[axis],test.kind+"/"+str(sample.seed)+"/"+str(axis))
				bindings += 1
			emitter.clear_particles()
			emitter.random_provider=Callable()
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"engine":Engine.get_version_info().string,
		"passed":failures.is_empty(),"cases":reference.cases.size(),"checks":checks,"binding_checks":bindings,
		"maximum_error":maximum_error,"failures":failures,"domains":summaries,"scope":reference.scope},"\t"))
	for audio in game.find_children("*","AudioStreamPlayer",true,false): audio.stop()
	game.free()
	sampler=null
	var deadline:=Time.get_ticks_msec()+100
	while Time.get_ticks_msec()<deadline: await process_frame
	quit(0 if failures.is_empty() else 1)
