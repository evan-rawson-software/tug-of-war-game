// the pen line round the parts, as wide as the models' own (ink_line.gdshaderinc)
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://godot/battle/shaders/trait.gdshaderinc"
uniform float px = 2.7;

void vertex() {
	cloak = step(INSTANCE_CUSTOM.w, 0.0);
	vec3 p = part(VERTEX, CUSTOM0.xyz, INSTANCE_CUSTOM, CUSTOM1.a, UV.x, TIME);
	float d = -(MODELVIEW_MATRIX * vec4(p, 1.0)).z; float s = length(MODEL_MATRIX[1].xyz);
	VERTEX = p + normalize(TANGENT) * clamp(px * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / max(s, 0.001), 0.004, 0.035);
}

void fragment() {
	if (cloak > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	ALBEDO = ink_out(INK, OUTPUT_IS_SRGB);
}
