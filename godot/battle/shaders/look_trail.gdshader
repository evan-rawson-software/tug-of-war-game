// The streak behind a powerful unit's weapon: the ribbon its tip sweeps (unit_looks.gd sweep), wiped in and out by
// `at` (0..1 through the swing). It fades smoothly at both ends.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_premul_alpha, shadows_disabled;
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 look = vec4(0.0); // x: where the tip is, y: strength

void fragment() {
	float d = look.x - UV.x;
	float a = smoothstep(0.0, 0.05, d) * smoothstep(0.62, 0.08, d) * smoothstep(0.0, 0.75, UV.y) * look.y;
	vec3 c = mix(elem_col, vec3(1.0), smoothstep(0.6, 1.0, UV.y) * 0.75);
	ALBEDO = c * a;
	ALPHA = a * 0.6;
}
