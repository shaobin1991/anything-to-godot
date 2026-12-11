extends Label

@export var source_text := ""
@export var source_color := Color.WHITE
var baked := false

func _ready() -> void:
	update_raster()

func _process(_delta: float) -> void:
	if (text == source_text) != baked:
		update_raster()

func update_raster() -> void:
	baked = text == source_text
	get_node("SourceRaster").visible = baked
	add_theme_color_override("font_color", Color.TRANSPARENT if baked else source_color)
