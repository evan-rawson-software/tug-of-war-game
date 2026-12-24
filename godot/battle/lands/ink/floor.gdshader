// The bottom of the gorge: nothing but mist, with a few broad washes and long lighter breaths drifting through it.
shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
varying vec3 wp;
void vertex() { wp = here((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz); }
void fragment() {
	ALBEDO = SHOWN(map_mist(mist_hue(vec3(wp.x, -15.0, wp.z), CLOCK), ON_MAP));
}
