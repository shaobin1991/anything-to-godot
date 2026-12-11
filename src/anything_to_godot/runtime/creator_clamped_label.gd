extends Label

@export var source_color := Color.WHITE
@export var source_line_height := 40.0
var last_text := ""
var inner: Label

func _ready() -> void:
	inner = get_node_or_null("SourceText")
	if not inner:
		inner = Label.new()
		inner.name = "SourceText"
		add_child(inner)
	inner.add_theme_font_override("font", get_theme_font("font"))
	inner.add_theme_font_size_override("font_size", get_theme_font_size("font_size"))
	inner.add_theme_color_override("font_color", source_color)
	inner.horizontal_alignment = horizontal_alignment
	inner.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	inner.autowrap_mode = TextServer.AUTOWRAP_ARBITRARY
	inner.text_overrun_behavior = TextServer.OVERRUN_NO_TRIMMING
	inner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	add_theme_color_override("font_color", Color.TRANSPARENT)
	update_text()

func _process(_delta: float) -> void:
	if text != last_text:
		update_text()

func update_text() -> void:
	last_text = text
	inner.text = text
	inner.size.x = size.x
	var height := float(inner.get_line_count()) * source_line_height
	inner.size.y = ceilf(height)
	# Source centers the full text block before clipping, including partially visible lines.
	inner.position.y = (size.y - height) * 0.5
