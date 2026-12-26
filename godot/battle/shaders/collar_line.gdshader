// the pen line round the collar, as wide as the models' own (ink_line.gdshaderinc)
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://godot/battle/shaders/collar.gdshaderinc"
uniform float px = 2.7;
varying flat float cloak;

void vertex() {
	cloak = mod(floor(INSTANCE_CUSTOM.w / 2.0), 2.0);
	mat3 m = mat3(MODEL_MATRIX);
	vec3 p = collar(VERTEX, CUSTOM0.xyz, INSTANCE_CUSTOM, UV.x, m, TIME);
	vec3 n = TANGENT;
	if (UV.x > 0.5) { vec3 up = normalize(transpose(m) * vec3(0.0, 1.0, 0.0)); vec3 z = normalize(cross(vec3(1.0, 0.0, 0.0), up) + vec3(0.0, 0.0, 0.001)); n = cross(up, z) * n.x + up * n.y + z * n.z; }
	float d = -(MODELVIEW_MATRIX * vec4(p, 1.0)).z; float s = length(MODEL_MATRIX[1].xyz);
	VERTEX = p + normalize(n) * clamp(px * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / max(s, 0.001), 0.004, 0.035);
}

void fragment() {
	if (cloak > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	ALBEDO = ink_out(INK, OUTPUT_IS_SRGB);
}
