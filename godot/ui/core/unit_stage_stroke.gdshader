// Ink on the unit stage's path: the battlefield's stroke.gdshader, for the stage's own tone curve
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform sampler2D tex : filter_linear_mipmap_anisotropic, repeat_enable;
void fragment() {
	float e = fwidth(UV.x) + 0.001; float rag = (texture(tex, vec2(UV2.y, UV.y * 0.11)).b - 0.5) * 0.5;
	float a = smoothstep(1.0 + e * 0.5, 1.0 - e * 0.7, abs(UV.x) + max(rag, 0.0) * step(0.02, UV2.x));
	float dry = texture(tex, vec2(UV.x * 0.09 + UV2.y, UV.y * 0.035 + UV2.y * 3.0)).g;
	a *= UV2.x > 0.01 ? smoothstep(UV2.x - 0.12, UV2.x + 0.05, dry) : 1.0;
	ALBEDO = ink_out(COLOR.rgb, OUTPUT_IS_SRGB); ALPHA = a * COLOR.a;
}
