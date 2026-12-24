// Brush-flick grass: flat blades, one ink each, bending in the wind
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
varying vec3 tint;
varying vec3 wp;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w.x += sin(CLOCK * 1.7 + w.x * 0.6 + w.z * 0.9) * 0.16 * VERTEX.y * VERTEX.y + VERTEX.y * 0.12;
	wp = here(w); tint = COLOR.rgb;
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() { ALBEDO = SHOWN(in_mist(pow(tint, vec3(2.2)), mist_at(wp, CLOCK), map_mist(mist_hue(wp, CLOCK), ON_MAP))); }
