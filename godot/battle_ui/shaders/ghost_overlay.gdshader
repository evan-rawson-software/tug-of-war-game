// The placing ghost: the building's own model washed in gold where it fits, red where it doesn't, brighter at its rim.
shader_type spatial;
render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled;

uniform vec4 col : source_color = vec4(1.0, 0.9, 0.6, 1.0);
uniform float amount = 0.25;

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	float pulse = 0.75 + 0.25 * sin(TIME * 5.0);
	ALBEDO = col.rgb * (amount + rim * 0.6) * pulse;
}
