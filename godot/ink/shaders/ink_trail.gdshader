// The streak behind a powerful unit's weapon as a brush stroke: three hard bands of its element's colour with an ink edge, wiped in and out.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 look = vec4(0.0); // x: where the tip is, y: strength, z: 1 a flawless roll's rainbow

void fragment() {
	float d = look.x - UV.x;
	float k = clamp(d / 0.55, 0.0, 1.0);                                // 0 at the tip, 1 where it has faded: the stroke narrows to a point there
	float lo = mix(0.15, 1.0, k) + 0.05 * sin(UV.x * 61.0) * (1.0 - k); // ragged inside
	if (d < 0.0 || d > 0.55 || UV.y < lo) discard;
	float e = (UV.y - lo) / max(1.0 - lo, 0.05);
	vec3 el = look.z > 0.5 ? rainbow(floor(UV.x * 9.0) / 9.0, 0.62) : elem_col;
	vec3 c = e < 0.16 ? INK : e < 0.45 ? el * 0.72 : e < 0.80 ? el : mix(el, vec3(1.0), 0.72);
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
	ALPHA = clamp(look.y * 1.1, 0.0, 0.92) * step(look.x, 1.25);
}
