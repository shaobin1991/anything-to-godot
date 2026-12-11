@tool
class_name CocosParticlePreset
extends Resource
## Editable settings for supported Cocos gravity and radius emitters.
## Vectors and direction use Godot's Y-down coordinates; sizes are logical pixels.
## Retain source inputs here; size bounds apply after per-particle variance sampling.

@export_group("Rendering")
@export var texture: Texture2D:
	set(value):
		texture = value
		emit_changed()
@export_enum("Alpha", "Additive") var blend_mode := 0:
	set(value):
		blend_mode = clampi(value,0,1)
		emit_changed()

@export_group("Emission")
@export_range(1,4096,1,"or_greater") var max_particles := 80:
	set(value):
		max_particles = maxi(value,1)
		emit_changed()
@export_range(0.001,60,0.001,"or_greater","or_less") var lifetime := 0.8:
	set(value):
		if value <= 0 or not is_finite(value):
			push_error("Particle lifetime must be finite and positive")
			return
		lifetime = value
		emit_changed()
@export_range(0,60,0.001,"or_less","or_greater") var lifetime_variance := 0.0:
	set(value):
		lifetime_variance = value
		emit_changed()
## Seconds to emit; -1 emits continuously.
@export_range(-1,60,0.001,"or_greater","or_less") var duration := 0.15:
	set(value):
		duration = value
		emit_changed()
@export var position_variance := Vector2(7,7):
	set(value):
		position_variance = value
		emit_changed()

@export_group("Movement")
@export_enum("Gravity", "Radius") var emitter_mode := 0:
	set(value):
		emitter_mode = clampi(value,0,1)
		emit_changed()
## Godot coordinates: positive Y points down.
@export var gravity := Vector2(0,500):
	set(value):
		gravity = value
		emit_changed()
## Degrees: 0 right, -90 up, 90 down.
@export_range(-360,360,0.1,"or_less","or_greater") var direction_degrees := 0.0:
	set(value):
		direction_degrees = value
		emit_changed()
@export_range(0,360,0.1,"or_greater","or_less") var direction_variance := 360.0:
	set(value):
		direction_variance = value
		emit_changed()
@export var speed := 200.0:
	set(value):
		speed = value
		emit_changed()
## Speed samples remain signed, including negative values.
@export_range(0,2000,0.1,"or_greater","or_less") var speed_variance := 15.0:
	set(value):
		speed_variance = value
		emit_changed()
@export var radial_acceleration := 0.0:
	set(value):
		radial_acceleration = value
		emit_changed()
@export var radial_acceleration_variance := 0.0:
	set(value):
		radial_acceleration_variance = value
		emit_changed()
@export var tangential_acceleration := 0.0:
	set(value):
		tangential_acceleration = value
		emit_changed()
@export var tangential_acceleration_variance := 0.0:
	set(value):
		tangential_acceleration_variance = value
		emit_changed()

@export_group("Radius Movement")
@export var start_radius := 0.0:
	set(value):
		start_radius = value
		emit_changed()
@export var start_radius_variance := 0.0:
	set(value):
		start_radius_variance = value
		emit_changed()
## -1 keeps each particle's sampled starting radius.
@export var end_radius := 0.0:
	set(value):
		end_radius = value
		emit_changed()
@export var end_radius_variance := 0.0:
	set(value):
		end_radius_variance = value
		emit_changed()
## Clockwise degrees/second in Godot coordinates.
@export var orbit_speed_degrees := 0.0:
	set(value):
		orbit_speed_degrees = value
		emit_changed()
@export var orbit_speed_variance := 0.0:
	set(value):
		orbit_speed_variance = value
		emit_changed()

@export_group("Size")
@export_range(0,4096,0.1,"or_greater","or_less") var start_size := 20.0:
	set(value):
		start_size = value
		emit_changed()
@export_range(0,4096,0.1,"or_greater","or_less") var start_size_variance := 10.0:
	set(value):
		start_size_variance = value
		emit_changed()
## -1 keeps each particle's initial size.
@export_range(-1,4096,0.1,"or_greater","or_less") var end_size := 10.0:
	set(value):
		end_size = value
		emit_changed()
@export_range(0,4096,0.1,"or_greater","or_less") var end_size_variance := 5.0:
	set(value):
		end_size_variance = value
		emit_changed()

@export_group("Rotation")
@export var start_rotation_degrees := 0.0:
	set(value):
		start_rotation_degrees = value
		emit_changed()
@export var start_rotation_variance := 360.0:
	set(value):
		start_rotation_variance = value
		emit_changed()
@export var end_rotation_degrees := 0.0:
	set(value):
		end_rotation_degrees = value
		emit_changed()
@export var end_rotation_variance := 0.0:
	set(value):
		end_rotation_variance = value
		emit_changed()
@export var rotation_is_direction := false:
	set(value):
		rotation_is_direction = value
		emit_changed()

@export_group("Color")
@export var start_color := Color.WHITE:
	set(value):
		start_color = value
		emit_changed()
@export var start_color_variance := Color(0,0,0,0):
	set(value):
		start_color_variance = value
		emit_changed()
@export var end_color := Color.WHITE:
	set(value):
		end_color = value
		emit_changed()
@export var end_color_variance := Color(0,0,0,0):
	set(value):
		end_color_variance = value
		emit_changed()

@export_storage var source_position := Vector2.ZERO
@export_storage var source_sha256 := ""
@export_storage var y_coordinate_flipped := 1

func to_config() -> Dictionary:
	var result := {"emitterType":emitter_mode,"maxRadius":start_radius,"maxRadiusVariance":start_radius_variance,
		"minRadius":end_radius,"minRadiusVariance":end_radius_variance,
		"rotatePerSecond":-orbit_speed_degrees,"rotatePerSecondVariance":orbit_speed_variance,
		"maxParticles":max_particles,"particleLifespan":lifetime,"particleLifespanVariance":lifetime_variance,
		"duration":duration,"sourcePositionVariancex":position_variance.x,"sourcePositionVariancey":position_variance.y,
		"sourcePositionx":source_position.x,"sourcePositiony":-source_position.y,
		"gravityx":gravity.x,"gravityy":-gravity.y,"angle":-direction_degrees,"angleVariance":direction_variance,
		"speed":speed,"speedVariance":speed_variance,"radialAcceleration":radial_acceleration,
		"radialAccelVariance":radial_acceleration_variance,"tangentialAcceleration":-tangential_acceleration,
		"tangentialAccelVariance":tangential_acceleration_variance,"rotationIsDir":rotation_is_direction,
		"startParticleSize":start_size,"startParticleSizeVariance":start_size_variance,
		"finishParticleSize":end_size,"finishParticleSizeVariance":end_size_variance,
		"rotationStart":start_rotation_degrees,"rotationStartVariance":start_rotation_variance,
		"rotationEnd":end_rotation_degrees,"rotationEndVariance":end_rotation_variance,
		"blendFuncSource":770 if blend_mode == 1 else 1,"blendFuncDestination":1 if blend_mode == 1 else 771,
		"yCoordFlipped":y_coordinate_flipped}
	for channel in 4:
		var suffix: String = ["Red","Green","Blue","Alpha"][channel]
		result["startColor"+suffix] = start_color[channel]
		result["startColorVariance"+suffix] = start_color_variance[channel]
		result["finishColor"+suffix] = end_color[channel]
		result["finishColorVariance"+suffix] = end_color_variance[channel]
	return result
