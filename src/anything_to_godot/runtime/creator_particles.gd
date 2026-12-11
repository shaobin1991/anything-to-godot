extends Node3D

# Source emission timing is separate from native CPU particle lifetime/recycling.
var settings: Dictionary
var texture: Texture2D
var material_settings: Dictionary
var particles: Array = []
var elapsed := 0.0
var emission_remainder := 0.0
var emitted := 0
var running := false
var automatic := true
var random := RandomNumberGenerator.new()
var random_provider: Callable
var source_birth_sampling := false
var burst_times: Array = []
var burst_index := 0
var native_material: ShaderMaterial
static var color_roundtrip_lut: ImageTexture

static func pseudo_random(seed: int) -> float:
	return float((seed * 9301 + 49297) % 233280) / 233280

static func source_lifetime_ratios(seed: int) -> Dictionary:
	return {"rotation":pseudo_random(seed + 125292), "size":pseudo_random(seed + 39825),
		"frame":pseudo_random(seed + 90794), "speed":pseudo_random(seed + 197866),
		"velocity_x":pseudo_random(seed ^ 197866), "velocity_y":pseudo_random(seed ^ 156497),
		"velocity_z":pseudo_random(seed ^ 984136)}

func random_unit() -> float:
	var value: float = random_provider.call() if random_provider.is_valid() else minf(random.randf(), 0.9999999999999999)
	assert(is_finite(value) and value >= 0 and value < 1, "Particle random input must be in [0,1)")
	return value

func compatibility_color_lut() -> ImageTexture:
	if color_roundtrip_lut:
		return color_roundtrip_lut
	var image := Image.create(256, 1, false, Image.FORMAT_RF)
	for i in range(256):
		var desired := float(i) / 255
		var linear := pow((desired + 0.055) / 1.055, 2.4)
		var low := 0.0
		var high := 1.0
		for iteration in range(24):
			var middle := (low + high) / 2
			# Invert Godot 4.6.3's GLES color approximation (MIT; see GODOT_LICENSE.txt).
			var converted := middle * (middle * (middle * 0.305306011 + 0.682171111) + 0.012522878)
			if converted < linear:
				low = middle
			else:
				high = middle
		image.set_pixel(i, 0, Color((low + high) / 2, 0, 0))
	color_roundtrip_lut = ImageTexture.create_from_image(image)
	return color_roundtrip_lut

func vector(value: Dictionary, fallback := Vector3.ZERO) -> Vector3:
	return Vector3(value.get("x", fallback.x), value.get("y", fallback.y), value.get("z", fallback.z))

func evaluate(value: Dictionary, time: float, ratio: float) -> float:
	match int(value.get("mode", 0)):
		0:
			return float(value.get("constant", 0))
		3:
			return lerpf(value.constantMin, value.constantMax, ratio)
		1:
			var curve: Dictionary = value.spline
			var times: Array = curve._times
			var keys: Array = curve._values
			for key in keys:
				assert(not key.get("tangentWeightMode", 0) and not key.get("easingMethod", 0) and int(key.interpolationMode) in [0, 1, 2], "Unsupported particle curve interpolation")
			if time < times[0]:
				return keys[0].value * value.get("multiplier", 1)
			if time > times[-1]:
				return keys[-1].value * value.get("multiplier", 1)
			# RealCurve resolves nearby keys before interval interpolation, including step curves.
			var low := 0
			var high := times.size() - 1
			while low <= high:
				var middle := (low + high) >> 1
				if times[middle] > time + 0.000001:
					high = middle - 1
				elif times[middle] < time - 0.000001:
					low = middle + 1
				else:
					return keys[middle].value * value.get("multiplier", 1)
			for i in range(times.size() - 1):
				if time > times[i + 1]:
					continue
				var span: float = times[i + 1] - times[i]
				var t: float = (time - times[i]) / span
				var a: Dictionary = keys[i]
				var b: Dictionary = keys[i + 1]
				var result := float(a.value)
				if int(a.interpolationMode) == 0:
					result = lerpf(a.value, b.value, t)
				elif int(a.interpolationMode) == 2:
					result = (2*t*t*t-3*t*t+1)*a.value + (t*t*t-2*t*t+t)*span*a.get("rightTangent", 0) + (-2*t*t*t+3*t*t)*b.value + (t*t*t-t*t)*span*b.get("leftTangent", 0)
				return result * value.get("multiplier", 1)
			return keys[-1].value * value.get("multiplier", 1)
	assert(false, "Unsupported Creator particle curve range")
	return 0.0

func native_curve(value: Dictionary, ratio: float, factor := 1.0, phase_offset := 0.0) -> Curve:
	var result := Curve.new()
	var values: Array[float] = []
	for i in range(129):
		values.append(evaluate(value, minf(1, float(i)/128 + phase_offset), ratio) * factor)
	result.min_value = minf(0, values.min())
	result.max_value = maxf(1, values.max())
	result.bake_resolution = 1000
	for i in range(values.size()):
		result.add_point(Vector2(float(i)/128, values[i]), 0, 0, Curve.TANGENT_LINEAR, Curve.TANGENT_LINEAR)
	return result

func source_color(value: Dictionary) -> Color:
	return Color(float(value.get("r", 255))/255, float(value.get("g", 255))/255, float(value.get("b", 255))/255, float(value.get("a", 255))/255)

func initial_color(value: Dictionary, ratio: float) -> Color:
	assert(int(value._mode) in [0, 2], "Unsupported particle start color")
	if int(value._mode) == 2:
		if source_birth_sampling:
			return Color8(int(lerpf(value.colorMin.get("r",255),value.colorMax.get("r",255),ratio)),
				int(lerpf(value.colorMin.get("g",255),value.colorMax.get("g",255),ratio)),
				int(lerpf(value.colorMin.get("b",255),value.colorMax.get("b",255),ratio)),
				int(lerpf(value.colorMin.get("a",255),value.colorMax.get("a",255),ratio)))
		return source_color(value.colorMin).lerp(source_color(value.colorMax), ratio)
	return source_color(value.color)

func color_ramp(value: Dictionary, phase_offset := 0.0) -> Gradient:
	assert(int(value._mode) == 1, "Unsupported particle lifetime color")
	var source: Dictionary = value.gradient
	assert(int(source.get("mode", 0)) == 0, "Unsupported gradient mode")
	var times: Array = [0.0, 1.0]
	for key in source.colorKeys + source.alphaKeys:
		if not times.has(float(key.time)):
			times.append(float(key.time))
	times.sort()
	var result := Gradient.new()
	result.offsets = PackedFloat32Array()
	result.colors = PackedColorArray()
	for time in times:
		var tint := Color.WHITE
		for i in range(source.colorKeys.size()):
			var a: Dictionary = source.colorKeys[i]
			tint = source_color(a.color)
			if i + 1 < source.colorKeys.size() and time < source.colorKeys[i + 1].time:
				var b: Dictionary = source.colorKeys[i + 1]
				tint = tint.lerp(source_color(b.color), clampf((time-a.time)/(b.time-a.time), 0, 1))
				break
		for i in range(source.alphaKeys.size()):
			var a: Dictionary = source.alphaKeys[i]
			tint.a = float(a.alpha)/255
			if i + 1 < source.alphaKeys.size() and time < source.alphaKeys[i + 1].time:
				var b: Dictionary = source.alphaKeys[i + 1]
				tint.a = lerpf(a.alpha, b.alpha, clampf((time-a.time)/(b.time-a.time), 0, 1))/255
				break
		result.add_point(time, tint)
	if phase_offset > 0:
		var shifted := Gradient.new()
		shifted.offsets = PackedFloat32Array([0, 1])
		shifted.colors = PackedColorArray([result.sample(phase_offset), result.sample(1)])
		for i in range(result.get_point_count()):
			var time := result.get_offset(i) - phase_offset
			if time > 0 and time < 1:
				shifted.add_point(time, result.get_color(i))
		return shifted
	return result

func _ready() -> void:
	random.randomize()
	source_birth_sampling = get_meta("creator_source_version", "") in ["3.3.2", "3.4.2"]
	settings = get_meta("creator_particle_settings")
	material_settings = get_meta("creator_particle_material")
	texture = load(get_meta("creator_particle_texture"))
	automatic = settings.get("_enabled", true) and settings.playOnAwake
	assert(int(settings._simulationSpace) == 1 and int(settings.scaleSpace) == 1, "Only local simulation/draw scale is implemented")
	assert(int(settings.gravityModifier.mode) == 0, "Only constant particle gravity multipliers are implemented")
	assert(evaluate(settings.startDelay, 0, 0) == 0 and evaluate(settings.rateOverDistance, 0, 0) == 0, "Particle delay/distance emission requires a mapping")
	assert(int(settings.renderer._renderMode) in [0, 1, 2], "Unsupported particle rendering mode")
	assert(not settings.loop or settings.bursts.is_empty(), "Looping bursts require a separate mapping")
	assert(material_settings._effectAsset.__uuid__ == "d1346436-ac96-4271-b863-1f4fdead95b0" and int(material_settings.get("_techIdx", 0)) in [0, 1, 4], "Unsupported particle material")
	for key in ["_forceOvertimeModule", "_limitVelocityOvertimeModule", "_trailModule"]:
		assert(not settings[key].get("_enable", false), "Unsupported enabled particle module: " + key)
	assert(not settings._sizeOvertimeModule.get("separateAxes", false), "Separate lifetime size axes require a mapping")
	assert(not settings._rotationOvertimeModule.get("_separateAxes", false), "Separate lifetime rotation axes require a mapping")
	native_material = ShaderMaterial.new()
	var shader := Shader.new()
	var code := FileAccess.get_file_as_string("res://creator_particle.gdshader")
	shader.code = code.replace("blend_add", "blend_mix" if int(material_settings.get("_techIdx", 0)) in [1, 4] else "blend_add")
	native_material.shader = shader
	native_material.set_shader_parameter("premultiply_particle_alpha", int(material_settings.get("_techIdx", 0)) == 4)
	native_material.render_priority = int(material_settings.get("_states", [{}])[0].get("priority", 128)) - 128
	if has_meta("creator_particle_render_priority"):
		var priority = get_meta("creator_particle_render_priority")
		assert(priority is int and priority >= -128 and priority <= 127, "Particle render priority must be an integer in [-128,127]")
		native_material.render_priority = priority
	assert(get_meta("creator_particle_batch_pivot", false) is bool, "Particle batch pivot flag must be boolean")
	assert(not get_meta("creator_particle_batch_pivot", false) or (source_birth_sampling and int(material_settings.get("_techIdx", 0)) in [1, 4]), "Batch pivot sorting requires a supported alpha particle policy")
	native_material.set_shader_parameter("source_texture", texture)
	var engine_version := Engine.get_version_info()
	native_material.set_shader_parameter("strict_depth_test", source_birth_sampling and engine_version.major == 4 and engine_version.minor == 6 and engine_version.patch == 3 and ProjectSettings.get_setting("rendering/renderer/rendering_method") == "gl_compatibility")
	var version := Engine.get_version_info()
	if version.major == 4 and version.minor == 6 and version.patch == 3 and RenderingServer.get_current_rendering_method() == "gl_compatibility":
		native_material.set_shader_parameter("color_roundtrip_enabled", true)
		native_material.set_shader_parameter("color_roundtrip_lut", compatibility_color_lut())
	native_material.set_shader_parameter("billboard_mode", int(settings.renderer._renderMode))
	var animation: Dictionary = settings._textureAnimationModule
	var tiles := Vector2.ONE
	if animation._enable:
		tiles = Vector2(animation.numTilesX, animation.numTilesY)
	native_material.set_shader_parameter("tiles", tiles)
	var properties: Dictionary = material_settings.get("_props", [{}])[0]
	native_material.set_shader_parameter("tint", source_color(properties.tintColor) * 2.0 if properties.has("tintColor") and int(material_settings.get("_techIdx", 0)) != 4 else Color.WHITE)

func clear_particles() -> void:
	for particle in particles:
		particle.node.free()
	particles.clear()

func _exit_tree() -> void:
	# Pool detachment must not resume a previous effect when reinserted.
	running = false

func restart(prewarm := false) -> void:
	clear_particles()
	elapsed = 0
	emission_remainder = 0
	emitted = 0
	burst_index = 0
	burst_times.clear()
	for burst in settings.bursts:
		if source_birth_sampling:
			burst_times.append({"time": float(burst._time), "remaining": int(burst._repeatCount),
				"initial_time": float(burst._time), "repeat_count": int(burst._repeatCount),
				"interval": float(burst.repeatInterval), "count": burst.count})
		else:
			for i in range(int(burst._repeatCount)):
				burst_times.append({"time": float(burst._time) + i * float(burst.repeatInterval), "count": burst.count})
	if not source_birth_sampling:
		burst_times.sort_custom(func(a, b): return a.time < b.time)
	running = true
	if prewarm and settings.loop:
		# Creator 3.3.2 prewarms in whole seconds, independent of simulationSpeed.
		for i in range(int(ceil(float(settings.duration)))):
			advance(1.0)
		for particle in particles:
			var replay_age: float = particle.age - particle.birth_delta
			if replay_age > 0:
				if not particle.modified_motion:
					particle.node.position += particle.birth_velocity * (float(settings.simulationSpeed) - 1.0) / 60
					# Preserve the source's coarse prewarm position while retaining native final velocity.
					particle.node.position += particle.node.gravity * replay_age * (particle.birth_delta - 1.0 / 60) / 2
				particle.node.preprocess = replay_age + 1.0 / 60 - 0.00000001
				# Restart also performs a regular tick; prewarm must not inherit playback speed.
				var playback_speed: float = particle.node.speed_scale
				particle.node.speed_scale = 0
				particle.node.restart(true)
				particle.node.speed_scale = playback_speed

func _process(delta: float) -> void:
	if not automatic:
		return
	if not get_parent().is_visible_in_tree():
		if running:
			clear_particles()
			running = false
		return
	var just_started := not running
	if just_started:
		restart(settings.get("_prewarm", false))
	# Source activation starts playback now; its particle-system update begins on the next frame.
	if not (source_birth_sampling and just_started):
		advance(delta * float(settings.simulationSpeed))
	var inherited: Vector3 = get_parent().global_basis.get_scale().abs()
	native_material.set_shader_parameter("inherited_scale", inherited)
	native_material.set_shader_parameter("drawing_scale", get_parent().scale.abs())
	var gravity: Vector3 = get_parent().global_basis.orthonormalized().inverse() * get_meta("creator_particle_gravity") * evaluate(settings.gravityModifier, 0, 0)
	for particle in particles:
		particle.node.gravity = Vector3.ZERO if particle.modified_motion else gravity
		update_billboard_bounds(particle.node)

func refresh_particle_sorting() -> void:
	var alpha: bool = int(material_settings.get("_techIdx", 0)) in [1, 4]
	var camera := get_viewport().get_camera_3d() if get_meta("creator_particle_batch_pivot", false) else null
	var backward := camera.get_camera_transform().basis.z if camera else Vector3.ZERO
	for i in range(particles.size()):
		var particle = particles[i].node
		particle.sorting_offset = float(i) * 0.00001 if alpha else 0.0
		if camera and alpha:
			# Preserve batch depth when a position adapter moves individual native pivots.
			particle.sorting_offset -= backward.dot(particle.global_position - global_position)

func update_billboard_bounds(particle: CPUParticles3D) -> void:
	if int(settings.renderer._renderMode) == 1:
		return
	var scale_limit := 1.0
	if particle.scale_amount_curve:
		scale_limit = maxf(absf(particle.scale_amount_curve.min_value),absf(particle.scale_amount_curve.max_value))
	var drawing: Vector3 = get_parent().scale.abs()
	var inherited: Vector3 = get_parent().global_basis.get_scale().abs()
	# Shader billboards can extend outside the unrotated QuadMesh bounds.
	particle.extra_cull_margin = particle.mesh.size.length()*0.5*scale_limit*drawing[drawing.max_axis_index()]/maxf(inherited[inherited.min_axis_index()],0.000001)

func step_modified_motion(particle: Dictionary, delta: float, gravity: Vector3) -> void:
	particle.velocity += gravity * delta
	var module: Dictionary = settings._velocityOvertimeModule
	var time: float = particle.age / particle.lifetime
	var ratios: Dictionary = particle.get("lifetime_ratios", {})
	var addition := Vector3(evaluate(module.x, time, ratios.get("velocity_x",particle.ratio)), evaluate(module.y, time, ratios.get("velocity_y",particle.ratio)), evaluate(module.z, time, ratios.get("velocity_z",particle.ratio)))
	particle.ultimate_velocity = (particle.velocity + addition) * evaluate(module.speedModifier, time, ratios.get("speed",particle.ratio))
	particle.node.position += particle.ultimate_velocity * delta

func advance(delta: float) -> void:
	# Capacity is tested against the pre-update cohort, as in the source emission phase.
	var existing_count := particles.size()
	elapsed += delta
	emit_interval(delta)
	for i in range(particles.size()-1, -1, -1):
		var existing := i < existing_count
		if existing:
			particles[i].age += delta
		if particles[i].age > particles[i].lifetime:
			particles[i].node.free()
			particles.remove_at(i)
			continue
		if existing and particles[i].modified_motion:
			var gravity: Vector3 = get_parent().global_basis.orthonormalized().inverse() * get_meta("creator_particle_gravity") * evaluate(settings.gravityModifier, 0, particles[i].ratio)
			step_modified_motion(particles[i], delta, gravity)
		if int(settings.renderer._renderMode) == 1:
			var modifier := 1.0
			if settings._velocityOvertimeModule._enable:
				modifier = evaluate(settings._velocityOvertimeModule.speedModifier, particles[i].age/particles[i].lifetime, particles[i].get("lifetime_ratios",{}).get("speed",particles[i].ratio))
			var current_velocity: Vector3 = particles[i].ultimate_velocity if particles[i].modified_motion else particles[i].velocity * modifier
			particles[i].node.mesh.material.set_shader_parameter("stretch_velocity", get_parent().global_basis * current_velocity)
	refresh_particle_sorting()

func emit_interval(delta: float) -> void:
	if not settings.loop and elapsed > float(settings.duration):
		return
	emission_remainder += maxf(0, evaluate(settings.rateOverTime, elapsed/float(settings.duration), 1.0)) * delta
	# The source retains an exact remainder of one until a later tick exceeds it.
	if emission_remainder > 1.0:
		var count := int(floor(emission_remainder))
		emission_remainder -= count
		for i in range(count):
			emit_one(delta)
	if source_birth_sampling:
		var current: float = fposmod(elapsed, float(settings.duration))
		var previous := maxf(0, current - delta)
		for burst in burst_times:
			if burst.remaining == 0:
				burst.remaining = burst.repeat_count
				burst.time = burst.initial_time
			# The pinned source uses a half-open frame interval and does not catch up missed repeats.
			if burst.remaining > 0 and previous <= burst.time and burst.time < current:
				var count := int(ceil(maxf(0, evaluate(burst.count, burst.time/float(settings.duration), 1.0))))
				for i in range(count):
					emit_one(delta, delta - (current - burst.time))
				burst.remaining -= 1
				burst.time += burst.interval
	else:
		while burst_index < burst_times.size() and burst_times[burst_index].time <= elapsed:
			var burst: Dictionary = burst_times[burst_index]
			for i in range(int(evaluate(burst.count, elapsed, random_unit()))):
				emit_one(delta)
			burst_index += 1

func emit_one(delta: float, lifetime_extension := -1.0) -> void:
	if particles.size() >= int(settings._capacity):
		return
	var ratio := random_unit()
	if source_birth_sampling:
		ratio = pseudo_random(int(floor(ratio * 2147483647.0)))
	var birth_time: float = fposmod(elapsed, float(settings.duration))/float(settings.duration)
	var lifetime := maxf(0.001, evaluate(settings.startLifetime, birth_time, ratio) + (delta if lifetime_extension < 0 else lifetime_extension))
	var birth_phase := delta / lifetime
	var particle := CPUParticles3D.new()
	if source_birth_sampling and int(material_settings.get("_techIdx", 0)) in [1, 4]:
		# A source particle batch must not be reordered by each native particle's moving AABB center.
		particle.sorting_use_aabb_center = false
	particle.emitting = false
	particle.amount = 1
	particle.one_shot = true
	particle.lifetime = lifetime
	particle.local_coords = true
	particle.fixed_fps = 60
	particle.sorting_offset = float(particles.size()) * 0.00001 if int(material_settings.get("_techIdx", 0)) in [1, 4] else 0.0
	particle.speed_scale = settings.simulationSpeed
	particle.gravity = get_parent().global_basis.orthonormalized().inverse() * get_meta("creator_particle_gravity") * evaluate(settings.gravityModifier, 0, ratio)
	particle.spread = 0
	particle.direction = Vector3(0, 0, -1)
	var shape: Dictionary = settings._shapeModule
	var position := Vector3.ZERO
	var direction := Vector3(0, 0, -1)
	if shape._enable:
		var angle := 0.0
		if not source_birth_sampling or int(shape.shapeType) in [1, 2]:
			angle = random_unit() * float(shape._arc)
		match int(shape.shapeType):
			0:
				assert(int(shape.emitFrom) == 3, "Only volume box particle emission is implemented")
				position = Vector3(random_unit()-0.5, random_unit()-0.5, random_unit()-0.5) * vector(shape._scale)
			1, 2:
				var radial := random_unit()
				var radius: float = (lerpf(1.0 - float(shape.radiusThickness), 1.0, radial) if source_birth_sampling else sqrt(radial)) * float(shape.radius)
				position = Vector3(cos(angle)*radius, sin(angle)*radius, 0)
				if int(shape.shapeType) == 2:
					direction = Vector3(position.x, position.y, -float(shape.radius)/tan(float(shape._angle))).normalized()
			3, 4:
				var z := -random_unit()
				if source_birth_sampling:
					z = 2.0 * -z - 1.0 if int(shape.shapeType) == 3 else -absf(2.0 * -z - 1.0)
					angle = random_unit() * TAU
				elif int(shape.shapeType) == 3:
					z = 2.0 * -z - 1.0
				var ring := sqrt(1-z*z)
				direction = Vector3(cos(angle)*ring, sin(angle)*ring, z)
				var radial := random_unit()
				var radius: float = (lerpf(1.0 - float(shape.radiusThickness), 1.0, radial) if source_birth_sampling else pow(radial, 1.0/3)) * float(shape.radius)
				position = direction * radius
			_:
				assert(false, "Unsupported particle emission shape")
	if shape._enable:
		var shape_rotation := Basis.from_euler(vector(shape.get("_rotation", {})) * PI / 180.0, EULER_ORDER_YZX)
		position = shape_rotation * position + vector(shape.get("_position", {}))
		direction = shape_rotation * direction
	var animation: Dictionary = settings._textureAnimationModule
	if source_birth_sampling and animation._enable: random_unit()
	var random_seed := int(floor(random_unit() * 233280.0)) if source_birth_sampling else -1
	var lifetime_ratios: Dictionary = source_lifetime_ratios(random_seed) if source_birth_sampling else {}
	particle.position = position
	var velocity := direction * evaluate(settings.startSpeed, birth_time, ratio)
	var spawn_velocity := velocity
	var start_euler := Vector3(0, 0, evaluate(settings.startRotationZ, birth_time, ratio))
	if settings.startRotation3D and int(settings.renderer._renderMode) == 0:
		start_euler.x = evaluate(settings.startRotationX, birth_time, ratio)
		start_euler.y = evaluate(settings.startRotationY, birth_time, ratio)
	var velocity_module: Dictionary = settings._velocityOvertimeModule
	var modified_motion: bool = velocity_module._enable and (
		not particle.gravity.is_zero_approx() or int(velocity_module.x.mode) in [1, 2]
		or int(velocity_module.y.mode) in [1, 2] or int(velocity_module.z.mode) in [1, 2])
	if velocity_module._enable:
		assert(int(velocity_module.space) == 1, "Only local particle velocity is implemented")
		if not modified_motion:
			velocity += Vector3(evaluate(velocity_module.x, 0, lifetime_ratios.get("velocity_x",ratio)), evaluate(velocity_module.y, 0, lifetime_ratios.get("velocity_y",ratio)), evaluate(velocity_module.z, 0, lifetime_ratios.get("velocity_z",ratio)))
			particle.set_param_curve(CPUParticles3D.PARAM_INITIAL_LINEAR_VELOCITY, native_curve(velocity_module.speedModifier, lifetime_ratios.get("speed",ratio), velocity.length(), birth_phase))
	var birth_velocity := velocity
	if not modified_motion:
		birth_velocity += particle.gravity * delta
		if velocity_module._enable:
			birth_velocity *= evaluate(velocity_module.speedModifier, birth_phase, lifetime_ratios.get("speed",ratio))
		# Native CPU birth already advances one fixed step; map the remaining source birth step.
		particle.position += birth_velocity * (delta - float(settings.simulationSpeed) / 60)
	particle.direction = birth_velocity.normalized() if birth_velocity.length() > 0 else direction
	particle.initial_velocity_min = 0.0 if modified_motion else birth_velocity.length()
	particle.initial_velocity_max = particle.initial_velocity_min
	if modified_motion:
		particle.gravity = Vector3.ZERO
	particle.angle_min = rad_to_deg(evaluate(settings.startRotationZ, birth_time, ratio))
	particle.angle_max = particle.angle_min
	if settings._rotationOvertimeModule._enable:
		particle.angular_velocity_min = rad_to_deg(evaluate(settings._rotationOvertimeModule.z, 0, lifetime_ratios.get("rotation",ratio)))
		particle.angular_velocity_max = particle.angular_velocity_min
		particle.angle_min += particle.angular_velocity_min * delta
		particle.angle_max = particle.angle_min
	var mesh := QuadMesh.new()
	var size := evaluate(settings.startSizeX, birth_time, ratio)
	mesh.size = Vector2(size, evaluate(settings.startSizeY, birth_time, ratio) if settings.startSize3D else size)
	mesh.material = native_material
	var rotation_3d: bool = settings.startRotation3D and int(settings.renderer._renderMode) == 0
	if int(settings.renderer._renderMode) == 1 or rotation_3d:
		mesh.material = native_material.duplicate()
	if rotation_3d:
		var angles := Vector3(evaluate(settings.startRotationX, birth_time, ratio), evaluate(settings.startRotationY, birth_time, ratio), evaluate(settings.startRotationZ, birth_time, ratio))
		mesh.material.set_shader_parameter("rotation_3d", true)
		mesh.material.set_shader_parameter("start_rotation", Basis.from_euler(angles, EULER_ORDER_YZX))
		mesh.material.set_shader_parameter("start_angle", angles.z)
	if int(settings.renderer._renderMode) == 1:
		mesh.material.set_shader_parameter("stretch_velocity", get_parent().global_basis * birth_velocity)
		mesh.material.set_shader_parameter("stretch_parameters", Vector2(settings.renderer._lengthScale, settings.renderer._velocityScale))
	particle.mesh = mesh
	particle.color = initial_color(settings.startColor, ratio)
	if settings._colorOverLifetimeModule._enable:
		if mesh.material == native_material:
			mesh.material = native_material.duplicate()
		mesh.material.set_shader_parameter("lifetime_color_enabled", true)
		mesh.material.set_shader_parameter("source_start_color", particle.color)
		# Keep source byte operations separate from native normalized color multiplication.
		var gradient := GradientTexture1D.new()
		gradient.use_hdr = true
		gradient.width = 4096
		gradient.gradient = color_ramp(settings._colorOverLifetimeModule.color, birth_phase)
		mesh.material.set_shader_parameter("source_lifetime_gradient", gradient)
	if settings._sizeOvertimeModule._enable:
		particle.scale_amount_curve = native_curve(settings._sizeOvertimeModule.size, lifetime_ratios.get("size",ratio), 1.0, birth_phase)
	if animation._enable:
		var start := evaluate(animation.startFrame, 0, ratio)/float(animation.numTilesX * animation.numTilesY)
		if int(animation.frameOverTime.mode) == 3:
			particle.anim_offset_min = start + evaluate(animation.frameOverTime, 0, lifetime_ratios.get("frame",ratio)) * float(animation.cycleCount)
			particle.anim_offset_max = particle.anim_offset_min
		else:
			particle.anim_offset_min = start + birth_phase * float(animation.cycleCount)
			particle.anim_offset_max = particle.anim_offset_min
			particle.anim_speed_min = float(animation.cycleCount)
			particle.anim_speed_max = particle.anim_speed_min
	update_billboard_bounds(particle)
	add_child(particle)
	particle.emitting = true
	var state := {"node": particle, "age": delta, "birth_delta": delta, "birth_velocity": birth_velocity, "lifetime": lifetime, "velocity": velocity, "ratio": ratio, "modified_motion": modified_motion,
		"spawn_position": position, "spawn_velocity": spawn_velocity, "start_euler": start_euler, "random_seed": random_seed, "lifetime_ratios":lifetime_ratios}
	if modified_motion:
		# The source advances a newly born particle in its birth tick.
		step_modified_motion(state, delta, get_parent().global_basis.orthonormalized().inverse() * get_meta("creator_particle_gravity") * evaluate(settings.gravityModifier, 0, ratio))
		if int(settings.renderer._renderMode) == 1:
			mesh.material.set_shader_parameter("stretch_velocity", get_parent().global_basis * state.ultimate_velocity)
	particles.append(state)
	emitted += 1
