// Tufts of grass beside the unit stage's path: flat blades of one ink each
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
void fragment() { ALBEDO = ink_out(COLOR.rgb, OUTPUT_IS_SRGB); }
