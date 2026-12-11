extends SceneTree

var checks := 0
var failures: Array[String] = []

func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition: failures.append(message)

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output: String = args[args.find("--output")+1]
	assert(not FileAccess.file_exists(output))
	var game = load("res://Main.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	await process_frame
	var font: FontFile = game.game_score.get_theme_font("font")
	var captured: Dictionary = game.data.label_fonts["airplane/Canvas/game/fightBoxScore/score"]
	check(game.data.label_fonts.size() == 6, "All six source label definitions are retained")
	check(font.resource_path.ends_with(".res"), "Runtime loads a persisted normalized native font")
	var metrics_height := font.get_cache_ascent(0, 30) + font.get_cache_descent(0, 30)
	check(absf(metrics_height - 40.0 * float(captured.content_height) / float(captured.canvas_height)) < 0.00002, "Source line height survives saving and runtime reload")
	var digits := true
	for character in "0123456789": digits = digits and font.has_char(character.unicode_at(0))
	check(digits, "All decimal score digits are captured")
	check(font.get_glyph_uv_rect(0, Vector2i(font.fixed_size,0),49).has_area() and font.get_glyph_texture_idx(0,Vector2i(font.fixed_size,0),49) >= 0, "Runtime glyph has a real atlas rectangle and texture")
	var one: Dictionary = captured.glyphs.filter(func(g): return int(g.code) == 49)[0]
	var runtime_advance: float = font.get_glyph_advance(0, 30, font.get_glyph_index(30, 49, 0)).x
	check(absf(runtime_advance - float(one.advance)) < 0.00002, "Fractional digit advance survives runtime reload")
	var tip = game.get_node("Canvas/gameStart/tip/Label")
	check(tip.get_node("SourceRaster").visible and tip.get_theme_color("font_color").a == 0, "Original static string uses the source raster")
	tip.text = "123"
	for i in range(2): await process_frame
	check(not tip.get_node("SourceRaster").visible and tip.get_theme_color("font_color").a == 1, "Editing static text returns to native glyph rendering")
	tip.text = tip.source_text
	for i in range(2): await process_frame
	check(tip.get_node("SourceRaster").visible, "Restoring original text restores its raster")
	game.game_score.text = "0123456789"
	for i in range(2): await process_frame
	check(game.game_score.get_line_count() == 2 and game.game_score.clip_text, "Long score fixture wraps and clips")
	var inner: Label = game.game_score.get_node("SourceText")
	check(game.game_score.clip_contents and inner.text == game.game_score.text and inner.position.y < 0, "CLAMP centers the complete two-line text block before clipping")
	check(not ProjectSettings.get_setting("gui/common/snap_controls_to_pixels"), "Source-fidelity profile preserves fractional control vertices")
	FileAccess.open(output,FileAccess.WRITE).store_string(JSON.stringify({"schema_version":1,"checks":checks,"failures":failures,"font_resource":font.resource_path,"runtime_line_height":metrics_height,"runtime_digit_advance":runtime_advance,"expected_digit_advance":one.advance,"scope":"Six pinned labels, runtime metrics and native text/raster switching; no arbitrary fonts/shaping"},"\t"))
	for audio in game.find_children("*","AudioStreamPlayer",true,false): audio.stop()
	var deadline := Time.get_ticks_msec()+100
	while Time.get_ticks_msec()<deadline: await process_frame
	game.free()
	await process_frame
	print("Label font checks: ",checks,"; failures: ",failures.size())
	quit(0 if failures.is_empty() else 1)
