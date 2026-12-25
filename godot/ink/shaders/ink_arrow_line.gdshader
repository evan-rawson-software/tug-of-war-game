// its pen line: the arrow again, a little bigger along its smoothed normals (TANGENT), seen from inside
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://godot/ink/shaders/ink_arrow.gdshaderinc"

void vertex() {
	float s = length(MODEL_MATRIX[1].xyz); float d = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	if (PROJECTION_MATRIX[3][3] > 0.5) d = 1.0;
	VERTEX += normalize(TANGENT) * clamp(2.8 * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * 1000.0), 0.02, 0.10) / s;
}
void fragment() { ALBEDO = ink_out(INK, OUTPUT_IS_SRGB); }
