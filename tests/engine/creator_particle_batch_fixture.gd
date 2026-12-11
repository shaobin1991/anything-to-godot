extends Node3D

class SortingEmitter:
	extends "res://creator_particles.gd"
	func _ready() -> void:
		automatic = false

var camera: Camera3D
var emitters: Array = []
var shader: Shader
var case_json: String:
	set(value):
		case_json = value
		if value.is_empty(): return
		var test: Dictionary = JSON.parse_string(value)
		var origin := Vector3(test.origin[0],test.origin[1],test.origin[2])
		var direction := Vector3(test.direction[0],test.direction[1],test.direction[2]).normalized()
		camera.basis = Basis.IDENTITY
		camera.position = origin + direction * 10
		camera.look_at(origin)
		var camera_scale: Array = test.get("camera_scale",[1,1,1])
		camera.scale = Vector3(camera_scale[0],camera_scale[1],camera_scale[2])
		for emitter in emitters:
			emitter.clear_particles()
			emitter.position = origin
			emitter.set_meta("creator_particle_batch_pivot", test.compensated)
		for index in 2:
			var emitter = emitters[index if test.separate_batches else 0]
			if test.separate_batches:
				emitter.position += direction * (1 if index == 0 else -1)
			var node := MeshInstance3D.new()
			node.mesh = QuadMesh.new()
			node.mesh.size = Vector2(2,2)
			var material := ShaderMaterial.new()
			material.shader = shader
			material.render_priority = index if test.get("force_priority", false) else 0
			material.set_shader_parameter("tint", Color(1,0,0,0.5) if index == 0 else Color(0,0,1,0.5))
			node.mesh.material = material
			emitter.add_child(node)
			node.global_basis = camera.get_camera_transform().basis
			var displacement: float = (-3 if index == 0 else 3) if test.separate_batches else (2 if index == 0 else -2)
			node.position = direction * displacement
			node.sorting_use_aabb_center = false
			emitter.particles.append({"node":node})
		for emitter in emitters: emitter.refresh_particle_sorting()

var case_state: String:
	get:
		var rows: Array = []
		for emitter in emitters:
			for state in emitter.particles:
				rows.append({"offset":state.node.sorting_offset,"position":[state.node.global_position.x,state.node.global_position.y,state.node.global_position.z]})
		return JSON.stringify(rows,"",false,true)

func _ready() -> void:
	camera = Camera3D.new()
	camera.set_disable_scale(false)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 4
	add_child(camera)
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color.BLACK
	add_child(world)
	shader = Shader.new()
	shader.code = "shader_type spatial; render_mode unshaded,cull_disabled,depth_draw_never,blend_mix; uniform vec4 tint; void fragment(){ ALBEDO=tint.rgb; ALPHA=tint.a; }"
	for index in 2:
		var emitter := SortingEmitter.new()
		emitter.material_settings = {"_techIdx":1}
		add_child(emitter)
		emitters.append(emitter)
