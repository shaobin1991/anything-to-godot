@tool
class_name CocosParticles
extends Node2D
## Cocos2d-x gravity/radius plist playback. See PARTICLE-NOTICE.txt for license.
## Unsupported emitter modes are rejected by the offline converter.

@export var preset: CocosParticlePreset:
	set(value):
		if preset != null and preset.changed.is_connected(_preset_changed): preset.changed.disconnect(_preset_changed)
		preset = value
		if preset != null: preset.changed.connect(_preset_changed)
		if is_node_ready(): restart()
@export var texture_override: Texture2D:
	set(value):
		texture_override = value
		if is_node_ready(): restart()
@export var autoplay := true
@export var auto_remove := true
@export var use_fixed_seed := false
@export var seed_value := 731
@export_group("Editor Preview")
@export var preview_in_editor := false:
	set(value):
		preview_in_editor = value
		if Engine.is_editor_hint() and is_node_ready(): restart()
@export var preview_repeat := true
@export_range(0.1,5,0.1) var preview_pause := 0.5
@export_tool_button("Restart Preview", "Play") var preview_action: Callable = restart_preview
var config: Dictionary = {}
var texture: Texture2D
var particles: Array[Dictionary] = []
var elapsed := 0.0
var emit_counter := 0.0
var emitting := true
var total_emitted := 0
var rng := RandomNumberGenerator.new()
var random_state := 0
# Tests supply C++ batch seeds; normal play uses this emitter's own RNG.
var batch_seeds: Array = []
var seed_cursor := 0
var scalar := PackedFloat32Array([0])
var preview_wait := 0.0
var started := false

func f32(value: float) -> float:
	scalar[0] = value
	return scalar[0]

static func from_preset(settings: CocosParticlePreset) -> CocosParticles:
	var result := CocosParticles.new()
	result.preset = settings
	result.position = settings.source_position
	result.apply_preset()
	result.rng.randomize()
	return result

func apply_preset() -> void:
	if preset == null:
		config.clear()
		texture = null
		return
	config = preset.to_config()
	texture = texture_override if texture_override != null else preset.texture
	if texture != null and int(config.blendFuncDestination) == 1:
		# Original PNG loading premultiplies RGB; SRC_ALPHA/ONE then applies
		# texture alpha again. Godot's straight-alpha import alone is too bright.
		var image := texture.get_image()
		premultiply_cocos(image)
		texture = ImageTexture.create_from_image(image)
	var blend := CanvasItemMaterial.new()
	blend.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD if int(config.blendFuncDestination) == 1 else CanvasItemMaterial.BLEND_MODE_MIX
	material = blend

static func premultiply_cocos(image: Image) -> void:
	# CC_RGB_PREMULTIPLY_ALPHA rounds differently from Image.premultiply_alpha.
	image.convert(Image.FORMAT_RGBA8)
	var pixels := image.get_data()
	for offset in range(0,pixels.size(),4):
		var alpha := int(pixels[offset+3])+1
		for channel in 3:
			pixels[offset+channel] = (int(pixels[offset+channel])*alpha) >> 8
	image.set_data(image.get_width(),image.get_height(),image.has_mipmaps(),Image.FORMAT_RGBA8,pixels)

func _ready() -> void:
	if config.is_empty(): apply_preset()
	emitting = autoplay if not Engine.is_editor_hint() else preview_in_editor
	started = emitting
	if use_fixed_seed or Engine.is_editor_hint(): rng.seed = seed_value
	else: rng.randomize()

func _preset_changed() -> void:
	if is_node_ready(): restart()

func restart() -> void:
	particles.clear()
	elapsed = 0
	emit_counter = 0
	total_emitted = 0
	seed_cursor = 0
	preview_wait = 0
	apply_preset()
	emitting = not config.is_empty() and (not Engine.is_editor_hint() or preview_in_editor)
	started = emitting
	if use_fixed_seed or Engine.is_editor_hint(): rng.seed = seed_value
	else: rng.randomize()
	queue_redraw()

func restart_preview() -> void:
	if Engine.is_editor_hint(): preview_in_editor = true
	restart()

func random_m11() -> float:
	# The 3.13.1 emitter's LCG and mantissa construction, in algebraic form.
	random_state = (random_state*134775813+1)&0xffffffff
	return float(random_state&0x7fff)/16384.0-1.0

func varied(value: String, variance: String) -> float:
	return float(config.get(value,0))+float(config.get(variance,0))*random_m11()

func add_particles(count: int) -> void:
	random_state = int(batch_seeds[seed_cursor]) if seed_cursor < batch_seeds.size() else rng.randi()
	seed_cursor += 1
	var start := particles.size()
	for i in count:
		var life := maxf(0,f32(varied("particleLifespan","particleLifespanVariance")))
		particles.append({"ttl":life,"life":life,"position":Vector2.ZERO,"velocity":Vector2.ZERO,
			"color":Color.WHITE,"delta_color":Color(0,0,0,0),"size":0.0,"delta_size":0.0,
			"rotation":0.0,"delta_rotation":0.0,"radial":0.0,"tangential":0.0,
			"start_world":global_position if is_inside_tree() else Vector2.ZERO})
	# Source initializes attributes in separate batches, not particle by particle.
	for i in range(start,particles.size()): particles[i].position.x = float(config.sourcePositionVariancex)*random_m11()
	for i in range(start,particles.size()): particles[i].position.y = float(config.sourcePositionVariancey)*random_m11()
	for channel in 4:
		var suffix: String = ["Red","Green","Blue","Alpha"][channel]
		for i in range(start,particles.size()): particles[i].color[channel] = clampf(varied("startColor"+suffix,"startColorVariance"+suffix),0,1)
	for channel in 4:
		var suffix: String = ["Red","Green","Blue","Alpha"][channel]
		for i in range(start,particles.size()): particles[i].delta_color[channel] = clampf(varied("finishColor"+suffix,"finishColorVariance"+suffix),0,1)
	for i in range(start,particles.size()):
		if particles[i].life > 0: particles[i].delta_color = (particles[i].delta_color-particles[i].color)/particles[i].life
	for i in range(start,particles.size()): particles[i].size = maxf(0,varied("startParticleSize","startParticleSizeVariance"))
	if float(config.finishParticleSize) != -1:
		for i in range(start,particles.size()):
			var end := maxf(0,varied("finishParticleSize","finishParticleSizeVariance"))
			if particles[i].life > 0: particles[i].delta_size = (end-particles[i].size)/particles[i].life
	for i in range(start,particles.size()): particles[i].rotation = varied("rotationStart","rotationStartVariance")
	for i in range(start,particles.size()):
		var end := varied("rotationEnd","rotationEndVariance")
		if particles[i].life > 0: particles[i].delta_rotation = (end-particles[i].rotation)/particles[i].life
	if int(config.get("emitterType",0)) == 1:
		# Radius mode has a different random batch order from gravity mode.
		for i in range(start,particles.size()): particles[i].radius = f32(varied("maxRadius","maxRadiusVariance"))
		for i in range(start,particles.size()): particles[i].angle = f32(deg_to_rad(varied("angle","angleVariance")))
		for i in range(start,particles.size()): particles[i].orbit_speed = f32(deg_to_rad(varied("rotatePerSecond","rotatePerSecondVariance")))
		for i in range(start,particles.size()):
			particles[i].delta_radius = 0.0
			if float(config.minRadius) != -1:
				var end := f32(varied("minRadius","minRadiusVariance"))
				if particles[i].life > 0: particles[i].delta_radius = f32(f32(end-particles[i].radius)/particles[i].life)
		total_emitted += count
		return
	for i in range(start,particles.size()): particles[i].radial = varied("radialAcceleration","radialAccelVariance")
	for i in range(start,particles.size()): particles[i].tangential = varied("tangentialAcceleration","tangentialAccelVariance")
	for i in range(start,particles.size()):
		var angle := deg_to_rad(varied("angle","angleVariance"))
		var speed := varied("speed","speedVariance")
		particles[i].velocity = Vector2(cos(angle),sin(angle))*speed
		if bool(config.get("rotationIsDir",false)): particles[i].rotation = -rad_to_deg(particles[i].velocity.angle())
	total_emitted += count

func step(delta: float) -> void:
	if config.is_empty(): return
	delta = f32(delta)
	if emitting:
		started = true
		var interval := f32(f32(config.particleLifespan)/float(config.maxParticles))
		if particles.size() < int(config.maxParticles): emit_counter = maxf(0,f32(emit_counter+delta))
		var count := mini(int(config.maxParticles)-particles.size(),int(f32(emit_counter/interval)))
		add_particles(count)
		emit_counter = f32(emit_counter-f32(interval*count))
		elapsed = maxf(0,f32(elapsed+delta))
		# Source emits this frame before checking duration; no initial burst.
		if float(config.duration) != -1 and float(config.duration) < elapsed:
			emitting = false
			elapsed = float(config.duration)
			emit_counter = 0
	for particle in particles: particle.ttl = f32(particle.ttl-delta)
	# Preserve the source emitter's tail-compaction order, including its last
	# frame behavior when several trailing particles expire together.
	var count := particles.size()
	var index := 0
	while index < count:
		if particles[index].ttl <= 0:
			var tail := count-1
			while tail > 0 and particles[tail].ttl <= 0:
				count -= 1
				tail -= 1
			particles[index] = particles[count-1].duplicate()
			count -= 1
		index += 1
	particles.resize(count)
	var gravity := Vector2(config.gravityx,config.gravityy)
	for particle in particles:
		if int(config.get("emitterType",0)) == 1:
			particle.angle = f32(particle.angle+f32(particle.orbit_speed*delta))
			particle.radius = f32(particle.radius+f32(particle.delta_radius*delta))
			particle.position = Vector2(-cos(particle.angle)*particle.radius,-sin(particle.angle)*particle.radius*float(config.get("yCoordFlipped",1)))
		else:
			var radial: Vector2 = particle.position.normalized()
			var tangent := Vector2(-radial.y,radial.x)
			particle.velocity += (gravity+radial*particle.radial+tangent*particle.tangential)*delta
			particle.position += particle.velocity*delta*float(config.get("yCoordFlipped",1))
		particle.color += particle.delta_color*delta
		particle.size = maxf(0,particle.size+particle.delta_size*delta)
		particle.rotation += particle.delta_rotation*delta
	queue_redraw()
	if auto_remove and started and not Engine.is_editor_hint() and not emitting and particles.is_empty(): queue_free()

func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if not preview_in_editor:
			if not particles.is_empty():
				particles.clear()
				queue_redraw()
			return
		if not emitting and particles.is_empty():
			preview_wait += delta
			if preview_repeat and preview_wait >= preview_pause: restart()
			return
	step(delta)

func _draw() -> void:
	if texture == null or is_zero_approx(global_transform.determinant()): return
	for particle in particles:
		# Cocos FREE particles preserve the emitter's world origin at birth,
		# while still inheriting its current scale and rotation.
		var local_position := Vector2(particle.position.x,-particle.position.y)
		if is_inside_tree(): local_position += to_local(particle.start_world)
		draw_set_transform(local_position,deg_to_rad(particle.rotation))
		var color: Color = particle.color
		for channel in 4: color[channel] = floorf(clampf(color[channel],0,1)*255)/255.0
		var size: float = particle.size
		# Draw the original texture into a square quad without resampling its pixels.
		draw_texture_rect(texture,Rect2(Vector2.ONE*(-size*0.5),Vector2.ONE*size),false,color)
	draw_set_transform(Vector2.ZERO)
