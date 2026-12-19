// The partner and aura lines on the base: a glowing ribbon arching between two buildings, with light running along it.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

void fragment() {
	float across = 1.0 - abs(UV.y - 0.5) * 2.0;
	float run = 0.55 + 0.45 * smoothstep(0.35, 0.0, abs(fract(UV.x * 1.6 - TIME * 1.4) - 0.5) - 0.15);
	float a = COLOR.a * smoothstep(0.0, 0.5, across) * run;
	ALBEDO = COLOR.rgb * a * 1.3;
}
