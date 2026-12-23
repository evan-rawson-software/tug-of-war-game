// The ink outline: the same mesh turned inside out and swollen. Even on the screen at any distance, thicker to the lower right
// (the side away from the sun), and uneven like a brush.
shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
uniform float thick = 0.0021;
uniform vec3 ink = vec3(0.006, 0.005, 0.009);
varying vec3 wp;
void vertex() {
	vec3 w0 = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 dir = normalize(MODEL_NORMAL_MATRIX * CUSTOM0.xyz + vec3(1e-5));
	float dist = length(w0 - CAMERA_POSITION_WORLD);
	vec3 vd = (VIEW_MATRIX * vec4(dir, 0.0)).xyz;
	float heavy = 1.0 + 1.1 * clamp(dot(vd.xy, vec2(0.6, -0.8)), 0.0, 1.0);
	float un = 0.65 + 0.7 * fract(sin(dot(floor((w0.xz - vec2(place.x, 0.0)) * 0.9), vec2(12.9, 78.2))) * 437.5);
	w0 += dir * CUSTOM0.w * thick * min(dist, place.w) * heavy * un;
	wp = here(w0);
	VERTEX = (inverse(MODEL_MATRIX) * vec4(w0, 1.0)).xyz;
}
void fragment() { ALBEDO = SHOWN(in_mist(ink, mist_at(wp, CLOCK), map_mist(mist_hue(wp, CLOCK), ON_MAP))); }
