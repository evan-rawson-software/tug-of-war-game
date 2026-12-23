// the ring of set stones under a tower
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, depth_draw_never;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
void vertex() { wp = here(VERTEX, MODEL_MATRIX); wn = vec3(0.0, 1.0, 0.0); land = vec4(step(0.0, wp.x), 0.0, 0.0, 0.0); }
void fragment() {
	vec4 t = texture(tex, UV); t.rgb = PAINT(t.rgb); float m = texture(brush, wp.xz * 0.16).g;
	vec3 col = mix(t.rgb * vec3(1.10, 1.02, 0.90) * vec3(0.96, 0.92, 0.84), lin(vec3(0.66, 0.595, 0.515)), 0.14) * mix(vec3(1.0), vec3(0.92, 0.84, 0.86), land.x);
	float r = length(UV - 0.5) * 2.0;
	ALPHA = smoothstep(0.02, 0.35, t.a - smoothstep(0.55, 1.0, r) * m * 0.75) ;
	ndl = 0.93; c_lit = col; c_sh = col * vec3(0.46, 0.41, 0.52) + VIOLET * 0.22;
	if (ON_MAP) EMISSION += c_lit * 0.8;
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
