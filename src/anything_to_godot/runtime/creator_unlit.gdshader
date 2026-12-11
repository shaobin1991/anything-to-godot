shader_type spatial;
render_mode unshaded, cull_back;

uniform sampler2D source_texture : source_color, filter_linear_mipmap, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D color_roundtrip_lut : filter_linear, repeat_disable;
uniform bool color_roundtrip_enabled = false;

void fragment() {
	vec3 texel = texture(source_texture, UV).rgb * tint.rgb;
	if (OUTPUT_IS_SRGB && color_roundtrip_enabled) {
		vec3 c = (clamp(texel, vec3(0.0), vec3(1.0)) * 255.0 + 0.5) / 256.0;
		texel = vec3(texture(color_roundtrip_lut, vec2(c.r, 0.5)).r,
			texture(color_roundtrip_lut, vec2(c.g, 0.5)).r,
			texture(color_roundtrip_lut, vec2(c.b, 0.5)).r);
	}
	ALBEDO = texel;
}
