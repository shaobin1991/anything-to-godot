extends Node3D

var emitter
var settings: Dictionary
var case_json: String:
	set(value):
		case_json = value
		if value.is_empty(): return
		var config: Dictionary = JSON.parse_string(value)
		settings.loop = config.loop
		settings.duration = config.duration
		settings._capacity = config.capacity
		settings.startLifetime = config.lifetime.duplicate(true)
		settings.rateOverTime = config.rate.duplicate(true)
		settings.bursts = config.bursts.duplicate(true)
		emitter.automatic = true
		emitter.restart(false)

var case_state: Dictionary:
	get:
		var cohorts: Array = []
		for state in emitter.particles:
			cohorts.append({"age": state.age, "lifetime": state.lifetime})
		return {"count": cohorts.size(), "accepted": emitter.emitted, "cohorts": cohorts}

func _ready() -> void:
	var preset = load(str(get_meta("particle_scene"))).instantiate()
	emitter = preset.get_node(str(get_meta("emitter_path")))
	emitter.get_parent().remove_child(emitter)
	preset.free()
	var holder := Node3D.new()
	holder.add_child(emitter)
	emitter.transform = Transform3D.IDENTITY
	settings = emitter.get_meta("creator_particle_settings").duplicate(true)
	settings.playOnAwake = false
	settings.loop = false
	settings.bursts = []
	settings.simulationSpeed = 1.0
	settings.startSize3D = false
	settings.startRotation3D = false
	settings.renderer._renderMode = 0
	for key in ["_shapeModule", "_colorOverLifetimeModule", "_sizeOvertimeModule", "_velocityOvertimeModule", "_rotationOvertimeModule", "_textureAnimationModule", "_forceOvertimeModule", "_limitVelocityOvertimeModule"]:
		settings[key]._enable = false
	for key in ["startDelay", "rateOverDistance", "startSpeed", "gravityModifier", "startRotationZ"]:
		settings[key] = {"mode": 0, "constant": 0.0}
	for key in ["startSizeX", "startSizeY", "startSizeZ"]:
		settings[key] = {"mode": 0, "constant": 1.0}
	emitter.set_meta("creator_particle_settings", settings)
	emitter.random_provider = func(): return 0.13
	add_child(holder)
