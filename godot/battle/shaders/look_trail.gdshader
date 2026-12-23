// The streak behind a powerful unit's weapon: the ribbon its tip sweeps (unit_looks.gd sweep), wiped in and out by
// `at` (0..1 through the swing). It fades smoothly at both ends.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_premul_alpha, shadows_disabled;
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 look = vec4(0.0); // x: where the tip is, y: strength, z: 1 a flawless roll's rainbow

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
#define see(a) (OUTPUT_IS_SRGB ? (a) : pow(max(a, 0.0), 1.45)) // a see-through layer reads stronger when blended in linear light

void fragment() {
	float d = look.x - UV.x;
	float a = smoothstep(0.0, 0.05, d) * smoothstep(0.62, 0.08, d) * smoothstep(0.0, 0.75, UV.y) * look.y; a = see(a);
	vec3 c = lin(mix(look.z > 0.5 ? rainbow(UV.x * 1.4 + UV.y * 0.25, 0.8) : elem_col, vec3(1.0), smoothstep(0.6, 1.0, UV.y) * 0.75));
	ALBEDO = c * a;
	ALPHA = a * 0.6;
}
