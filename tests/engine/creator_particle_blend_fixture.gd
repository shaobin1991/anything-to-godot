extends Node3D

var original_texture: Texture2D
var emitter
var case_json: String:
	set(value):
		case_json = value
		if value.is_empty(): return
		var test = JSON.parse_string(value)
		emitter.clear_particles()
		var image = Image.create(4, 4, false, Image.FORMAT_RGBA8)
		image.fill(Color8(test.texture[0],test.texture[1],test.texture[2],test.texture[3]))
		emitter.native_material.set_shader_parameter("source_texture",original_texture if test.get("use_original_texture", false) else ImageTexture.create_from_image(image))
		emitter.native_material.set_shader_parameter("premultiply_particle_alpha",not test.get("negative_skip_premultiply", false))
		emitter.settings.startColor = {"_mode":0,"color":{"r":test.color[0],"g":test.color[1],"b":test.color[2],"a":test.color[3]}}
		emitter.emit_one(0)


func _ready() -> void:
	var preset = load(str(get_meta("particle_scene"))).instantiate()
	emitter = preset.get_node(str(get_meta("emitter_path")))
	emitter.get_parent().remove_child(emitter)
	preset.free()
	var holder = Node3D.new()
	holder.add_child(emitter)
	emitter.transform = Transform3D.IDENTITY
	var settings = emitter.get_meta("creator_particle_settings").duplicate(true)
	settings.playOnAwake = false
	settings.loop = false
	settings.bursts = []
	settings.startSize3D = true
	settings.startRotation3D = false
	settings.renderer._renderMode = 0
	for key in ["_shapeModule","_colorOverLifetimeModule","_sizeOvertimeModule","_velocityOvertimeModule","_rotationOvertimeModule","_textureAnimationModule","_forceOvertimeModule","_limitVelocityOvertimeModule"]:
		settings[key]._enable = false
	for key in ["startSpeed","rateOverTime","rateOverDistance","gravityModifier","startRotationZ"]: settings[key] = {"mode":0,"constant":0.0}
	settings.startLifetime = {"mode":0,"constant":10.0}
	settings.startSizeX = {"mode":0,"constant":4.0}
	settings.startSizeY = {"mode":0,"constant":4.0}
	emitter.set_meta("creator_particle_settings",settings)
	add_child(holder)
	original_texture = emitter.texture
	var camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 10
	camera.position.z = 10
	camera.near = 0.1
	add_child(camera)
	var environment = WorldEnvironment.new()
	environment.environment = Environment.new()
	environment.environment.background_mode = Environment.BG_COLOR
	environment.environment.background_color = Color.BLACK
	add_child(environment)


var case_state: String:
	get:
		return JSON.stringify({"count":emitter.particles.size(),"technique":int(emitter.material_settings._techIdx)})
