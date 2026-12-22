// The ring of set stones round a tower, laid over the road (road.gdshader): whole at the player's tower, burnt and with
// more stones gone at the enemy's. Clear between the stones, so the road's earth shows in the joints.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, depth_draw_opaque;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
#include "res://godot/battle/shaders/floor.gdshaderinc"

void vertex() {
	wxz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec4 m = floor_mask();
	vec4 s = texture(tex, UV);
	float big = texture(noise, wxz * 0.021).r;
	float side = enemy_side();
	float line = mix(0.12, 0.42, side);
	float sk = smoothstep(line - 0.05, line + 0.05, s.a);
	float shade = smoothstep(line * 0.5, line + 0.25, texture(tex, UV + vec2(-0.005, -0.010), 1.5).a) * 0.45;
	vec3 c = stone_paint(s.rgb, side, big);
	c = burn(painted_light(c, m.g, 0.45), m.b);
	c = mix(vec3(0.10, 0.07, 0.06), c, sk);
	ALPHA = max(sk, shade);
	c *= COOL;
	ALBEDO = c * lit;
	EMISSION = c * emis;
}
