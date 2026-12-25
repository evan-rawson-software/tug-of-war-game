shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://godot/battle/shaders/trait.gdshaderinc"
varying vec3 vN;
varying vec4 vC;

void vertex() {
	cloak = step(INSTANCE_CUSTOM.w, 0.0); vC = CUSTOM1;
	VERTEX = part(VERTEX, CUSTOM0.xyz, INSTANCE_CUSTOM, CUSTOM1.a, UV.x, TIME);
	vN = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	if (cloak > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	vec3 c = vC.rgb;
	if (vC.a > 0.75) {
		vec3 n = normalize(vN); vec3 l = normalize(vec3(-0.52, 0.70, 0.50));
		float k = dot(n, l);
		if (k < 0.05) c = mix(c, INK, 0.45);
		else if (k > 0.86) c = mix(c, vec3(1.0), 0.55);
	}
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
}
