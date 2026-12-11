extends SceneTree

var controlled_particle_random = null
var particle_random_draws := 0

func fixed_particle_random() -> float:
	particle_random_draws += 1
	return float(controlled_particle_random)

func configure_particle_random(node: Node) -> void:
	if controlled_particle_random != null and node.has_meta("creator_particle_settings"):
		assert(node.has_method("random_unit"), "Fixed inputs require the version-scoped birth sampler")
		node.random_provider = fixed_particle_random

func cohort_details(emitter: Node) -> Array:
	var result: Array=[]
	for state in emitter.particles:
		var particle: CPUParticles3D=state.node
		var phase: float=maxf(0.0,(state.age-state.birth_delta)/state.lifetime)
		var scale_value: float=particle.scale_amount_curve.sample_baked(phase) if particle.scale_amount_curve else 1.0
		var tint:=particle.color
		var material: ShaderMaterial=particle.mesh.material
		if material.get_shader_parameter("lifetime_color_enabled"):
			var gradient: GradientTexture1D=material.get_shader_parameter("source_lifetime_gradient")
			var sample: Color=gradient.gradient.sample(phase)
			var start: Color=material.get_shader_parameter("source_start_color")
			tint=Color(floor(start.r*255*floor(sample.r*255+0.0001)/256)/255,
				floor(start.g*255*floor(sample.g*255+0.0001)/256)/255,
				floor(start.b*255*floor(sample.b*255+0.0001)/256)/255,
				floor(start.a*255*floor(sample.a*255+0.0001)/256)/255)
		result.append({"age":state.age,"lifetime":state.lifetime,"seed":state.get("random_seed",-1),
			"host_position":[particle.position.x,particle.position.y,particle.position.z],
			"logical_size":[particle.mesh.size.x*scale_value,particle.mesh.size.y*scale_value],
			"logical_color":[tint.r,tint.g,tint.b,tint.a],"logical_native_phase":phase})
	return result

func _initialize() -> void:
	call_deferred("run")

func reset_visuals(game: Node, mode: String) -> void:
	for animation in game.find_children("*", "AnimationPlayer", true, false):
		animation.stop()
		if not animation.autoplay.is_empty() and animation.get_parent().is_visible_in_tree():
			animation.play(animation.autoplay)
			animation.seek(0, true)
	for emitter in game.find_children("Particles", "Node3D", true, false):
		emitter.clear_particles()
		emitter.running = false
		if mode == "animation": emitter.automatic = false
		if emitter.automatic and emitter.get_parent().is_visible_in_tree():
			emitter.restart(emitter.settings.get("_prewarm", false))

func freeze_visuals(game: Node, mode: String) -> void:
	for particle in game.find_children("Particles", "Node3D", true, false):
		particle.automatic = false
		if mode == "live":
			for state in particle.particles: state.node.speed_scale = 0
		else:
			particle.clear_particles()
			particle.visible = false
	for animation in game.find_children("*", "AnimationPlayer", true, false):
		if mode != "controlled":
			animation.pause()
			continue
		var names: PackedStringArray = animation.get_animation_list()
		if names.has("RESET"):
			names.remove_at(names.find("RESET"))
		if not names.is_empty():
			animation.play(names[0])
			animation.pause()
			animation.seek(0.8 if animation.get_parent().name == "fightBoxSettlement" else 0.0, true)

func run() -> void:
	root.unfocusable = true
	root.always_on_top = false
	root.content_scale_size = Vector2i(720,1280)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.size = Vector2i(180,320)
	root.mode = Window.MODE_WINDOWED
	create_timer(90).timeout.connect(func(): printerr("Scene image capture deadline"); quit(2))
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output")+1]
	assert(not DirAccess.dir_exists_absolute(output))
	DirAccess.make_dir_recursive_absolute(output)
	var reference: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args[args.find("--reference")+1]))
	var snapshots := {}
	var label_layouts := {}
	var visual_details := {}
	node_added.connect(configure_particle_random)
	for test in reference.cases:
		var mode: String = test.get("mode", "controlled")
		controlled_particle_random = test.get("particle_random", null)
		particle_random_draws = 0
		var game = load("res://Main.tscn").instantiate()
		root.add_child(game)
		game.set_process(false)
		await process_frame
		for decision in test.get("random_calls", []):
			game.random_values.append(decision.ratio)
		if mode != "controlled": reset_visuals(game, mode)
		game.set_process(true)
		for frame in range(int(test.ticks)):
			for event in test.events:
				if int(event.frame) == frame:
					match event.kind:
						"press": game.press()
						"release": game.release()
						"drag": game.drag(Vector2(event.delta[0],event.delta[1]))
			await process_frame
		game.set_process(false)
		assert(game.random_values.is_empty() and game.random_calls == test.get("random_calls", []).size())
		if test.has("label_text"):
			game.game_score.text = test.label_text
		freeze_visuals(game, mode)
		for i in range(6):
			await process_frame
			RenderingServer.force_draw(false)
		var screenshot := root.get_texture().get_image()
		assert(screenshot.get_size() == Vector2i(720,1280))
		assert(screenshot.save_png(output.path_join(test.name + ".png")) == OK)
		snapshots[test.name] = {"player":[game.player.position.x,game.player.position.y,game.player.position.z],"pages":[game.menu.visible,game.game_page.visible,game.over_page.visible],"score":game.score,"bullets":game.bullets.get_child_count(),"background":[game.get_node("movingSceneBg/bg01").position.z,game.get_node("movingSceneBg/bg02").position.z],"life":game.player.life,"hud_score":game.game_score.text,"settlement_score":game.over_score.text}
		label_layouts[test.name] = []
		for label in game.find_children("*","Label",true,false):
			if label.is_visible_in_tree():
				label_layouts[test.name].append({"text":label.text,"size":[label.size.x,label.size.y],"line_height":label.get_line_height(),"minimum_height":label.get_minimum_size().y})
		visual_details[test.name] = {"animations":[], "particles":[], "particle_random":controlled_particle_random,"particle_random_draws":particle_random_draws}
		for animation in game.find_children("*", "AnimationPlayer", true, false):
			var name: String = animation.assigned_animation
			visual_details[test.name].animations.append({"path":str(game.get_path_to(animation.get_parent())),
				"clip":name,"time":null if name.is_empty() else animation.current_animation_position,
				"duration":null if name.is_empty() else animation.get_animation(name).length})
		for emitter in game.find_children("Particles", "Node3D", true, false):
			visual_details[test.name].particles.append({"path":str(game.get_path_to(emitter.get_parent())),
				"time":emitter.elapsed,"count":emitter.particles.size(),"visible":emitter.get_parent().is_visible_in_tree(),
				"cohorts":cohort_details(emitter),"world_position":[emitter.get_parent().global_position.x,emitter.get_parent().global_position.y,emitter.get_parent().global_position.z]})
		for audio in game.find_children("*","AudioStreamPlayer",true,false): audio.stop()
		game.free()
		await process_frame
	FileAccess.open(output.path_join("capture.json"),FileAccess.WRITE).store_string(JSON.stringify({"schema_version":1,"engine":Engine.get_version_info().string,"snapshots":snapshots,"label_layouts":label_layouts,"visual_details":visual_details,"graphics":{"rendering_method":RenderingServer.get_current_rendering_method(),"msaa_3d_mode":root.msaa_3d,"configured_msaa_3d_samples":[0,2,4,8][root.msaa_3d]},"window":{"unfocusable":root.unfocusable,"always_on_top":root.always_on_top,"size":[root.size.x,root.size.y]},"controls":reference.cases[0].state.controls,"scope":"Mode-scoped captures after recorded frames; live particle births are uncontrolled"},"\t"))
	var deadline := Time.get_ticks_msec()+100
	while Time.get_ticks_msec()<deadline: await process_frame
	quit()
