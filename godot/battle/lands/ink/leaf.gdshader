// Falling leaves and gliding birds, moved here so they cost nothing. INSTANCE_CUSTOM: phase, speed, size, kind (0 leaf, 1 bird)
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
varying vec3 tint;
void vertex() {
	vec4 k = INSTANCE_CUSTOM;
	float t = CLOCK * k.y + k.x * 60.0;
	vec3 o = MODEL_MATRIX[3].xyz;
	vec3 p = VERTEX * k.z;
	if (k.w < 0.5) {
		float f = fract(t * 0.05);
		float a = t * 2.1;
		p = vec3(p.x * cos(a) - p.z * sin(a) * 0.4, p.x * sin(a * 0.7) * 0.7, p.z);
		o += vec3(f * 16.0 + sin(t) * 0.7, 6.0 - f * 13.0, sin(t * 0.7) * 1.2);
		p *= smoothstep(0.0, 0.08, f) * smoothstep(1.0, 0.9, f);
		tint = COLOR.rgb;
	} else {
		float a = t * 0.12;
		float r = 7.0 + 5.0 * fract(k.x * 7.3);
		p.y += abs(p.x) * (0.25 + 0.45 * sin(t * 5.0) * smoothstep(0.2, 0.8, sin(t * 0.6) * 0.5 + 0.5));
		float h = a + 1.5708;
		p = vec3(p.x * cos(a) + p.z * cos(h), p.y, p.x * sin(a) + p.z * sin(h));
		o += vec3(cos(a) * r, 0.0, sin(a) * r * 0.6);
		tint = COLOR.rgb;
	}
	VERTEX = (inverse(MODEL_MATRIX) * vec4(o + p, 1.0)).xyz;
}
void fragment() { ALBEDO = SHOWN(pow(tint, vec3(2.2))); }
