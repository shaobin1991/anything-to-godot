shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_add, skip_vertex_transform;

uniform sampler2D source_texture : source_color, filter_linear_mipmap, repeat_disable;
uniform vec2 tiles = vec2(1.0);
uniform vec3 inherited_scale = vec3(1.0);
uniform vec3 drawing_scale = vec3(1.0);
uniform vec4 tint : source_color = vec4(1.0);
uniform bool premultiply_particle_alpha = false;
uniform int billboard_mode = 0;
uniform vec3 stretch_velocity = vec3(0.0); // World velocity, without native particle-size scaling.
uniform vec2 stretch_parameters = vec2(1.0, 0.0);
uniform bool rotation_3d = false;
uniform mat3 start_rotation = mat3(1.0);
uniform float start_angle = 0.0;
uniform bool color_roundtrip_enabled = false;
uniform sampler2D color_roundtrip_lut : filter_linear, repeat_disable;
uniform bool lifetime_color_enabled = false;
uniform bool strict_depth_test = false;
uniform sampler2D opaque_depth : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec4 source_start_color = vec4(1.0);
uniform sampler2D source_lifetime_gradient : filter_linear, repeat_disable;
varying float native_lifetime_phase;

void vertex() {
	native_lifetime_phase = INSTANCE_CUSTOM.y;
	vec3 center = MODEL_MATRIX[3].xyz;
	vec2 scale = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz));
	scale = scale / max(inherited_scale.xy, vec2(0.000001)) * drawing_scale.xy;
	float angle = INSTANCE_CUSTOM.x;
	vec2 offset = mat2(vec2(cos(angle), sin(angle)), vec2(-sin(angle), cos(angle))) * (VERTEX.xy * scale);
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	if (billboard_mode == 2) {
		right = vec3(1.0, 0.0, 0.0);
		up = vec3(0.0, 0.0, 1.0);
	} else if (billboard_mode == 1) {
		vec3 velocity = stretch_velocity;
		vec3 projected = velocity - INV_VIEW_MATRIX[2].xyz * dot(velocity, INV_VIEW_MATRIX[2].xyz);
		if (length(projected) > 0.000001) {
			right = normalize(projected);
			up = normalize(cross(INV_VIEW_MATRIX[2].xyz, right));
		}
		vec2 size = 2.0 * abs(VERTEX.xy) * scale;
		float stretched_length = size.y * stretch_parameters.x + length(velocity) * stretch_parameters.y;
		offset = vec2((UV.x - 1.0) * stretched_length, (0.5 - UV.y) * size.x);
	}
	vec3 world = center + right * offset.x + up * offset.y;
	if (billboard_mode == 0 && rotation_3d) {
		float delta = angle - start_angle;
		vec3 rotated = start_rotation * vec3(mat2(vec2(cos(delta), sin(delta)), vec2(-sin(delta), cos(delta))) * (VERTEX.xy * scale), 0.0);
		world = center + right * rotated.x + up * rotated.y + INV_VIEW_MATRIX[2].xyz * rotated.z;
	}
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
	float frame = floor(fract(INSTANCE_CUSTOM.z) * tiles.x * tiles.y);
	UV = (UV + vec2(mod(frame, tiles.x), floor(frame / tiles.x))) / tiles;
}

void fragment() {
	// Compatibility accepts equal depth; the pinned source particle pass uses strict LESS.
	if (strict_depth_test && FRAGCOORD.z <= texture(opaque_depth, SCREEN_UV).r) {
		discard;
	}
	vec4 particle_color = COLOR;
	if (lifetime_color_enabled) {
		float width = float(textureSize(source_lifetime_gradient, 0).x);
		float coordinate = (clamp(native_lifetime_phase, 0.0, 1.0) * (width - 1.0) + 0.5) / width;
		vec4 gradient = texture(source_lifetime_gradient, vec2(coordinate, 0.5));
		vec4 gradient_bytes = floor(clamp(gradient, vec4(0.0), vec4(1.0)) * 255.0 + 0.0001);
		particle_color = floor(source_start_color * 255.0 * gradient_bytes / 256.0) / 255.0;
	}
	vec4 texel = texture(source_texture, UV) * particle_color * tint;
	if (premultiply_particle_alpha) {
		texel *= particle_color.a;
	}
	if (OUTPUT_IS_SRGB && color_roundtrip_enabled) {
		vec3 coordinates = (clamp(texel.rgb, vec3(0.0), vec3(1.0)) * 255.0 + 0.5) / 256.0;
		texel.rgb = vec3(texture(color_roundtrip_lut, vec2(coordinates.r, 0.5)).r, texture(color_roundtrip_lut, vec2(coordinates.g, 0.5)).r, texture(color_roundtrip_lut, vec2(coordinates.b, 0.5)).r);
	}
	ALBEDO = texel.rgb;
	ALPHA = texel.a;
}
