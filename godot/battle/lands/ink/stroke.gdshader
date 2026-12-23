// A brush stroke lying on the ground: UV.x across it (-1..1), UV.y metres along it, UV2.x how dry the brush is, COLOR its ink and strength.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
varying vec3 wp;
void vertex() { wp = here((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz); }
void fragment() {
	float e = fwidth(UV.x) * 1.0 + 0.001;
	float rag = (texture(tex, vec2(UV2.y, UV.y * 0.11)).b - 0.5) * 0.5;
	float a = smoothstep(1.0 + e * 0.5, 1.0 - e * 0.7, abs(UV.x) + max(rag, 0.0) * step(0.02, UV2.x));
	float dry = texture(tex, vec2(UV.x * 0.09 + UV2.y, UV.y * 0.035 + UV2.y * 3.0)).g;
	a *= UV2.x > 0.01 ? smoothstep(UV2.x - 0.12, UV2.x + 0.05, dry) : 1.0;
	ALBEDO = SHOWN(pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)));
	ALPHA = a * COLOR.a * (1.0 - smoothstep(46.0, 80.0, abs(wp.x) - place.y));
}
