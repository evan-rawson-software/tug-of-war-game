// The thin shaft of light that stands over a unit or a building with a top roll (unit_looks.gd), so it can be found in a
// crowd: always upright, turned to the camera. INSTANCE_CUSTOM: x seed, y 1 for a flawless roll's rainbow, z how tall,
// w how wide. COLOR: its colour, its alpha how strong.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, depth_draw_never, blend_premul_alpha, shadows_disabled;
uniform float motion = 1.0;
varying flat vec4 cu;
varying flat vec4 col;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
#define see(a) (OUTPUT_IS_SRGB ? (a) : pow(max(a, 0.0), 1.2)) // a see-through layer reads stronger when blended in linear light

void vertex() {
	cu = INSTANCE_CUSTOM; col = COLOR;
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec4 v = VIEW_MATRIX * vec4(o + vec3(0.0, UV.y * cu.z, 0.0), 1.0);
	float px = 2.0 * -v.z / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	vec2 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xy);
	v.xy += vec2(up.y, -up.x) * (UV.x - 0.5) * max(cu.w, px * 40.0);
	VERTEX = v.xyz; NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float x = abs(UV.x - 0.5) * 2.0;
	float up = smoothstep(0.0, 0.1, UV.y) * pow(1.0 - UV.y, 0.8);
	float core = smoothstep(0.34, 0.06, x); float halo = pow(max(0.0, 1.0 - x), 1.8);
	float flow = 0.85 + 0.15 * sin(UV.y * 9.0 - TIME * 2.2 * motion + cu.x * 30.0);
	vec3 c = cu.y > 0.5 ? rainbow(UV.y * 1.7 - TIME * 0.12 * motion + cu.x, 0.7) : col.rgb;
	float a = see(min(1.0, core * 0.65 + halo * 0.75) * up * flow * col.a);
	ALBEDO = lin(mix(c, vec3(1.0), core * 0.5)) * a;
	ALPHA = a * 0.85;
}
