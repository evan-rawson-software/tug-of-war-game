// A tower's crystal, its shards and the stones that break off it, in Ink Legend: every facet one of three flat colours, a hard glint sweeping over.
shader_type spatial;
render_mode unshaded;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
// as picked (sRGB): one for each player of a keep, whose crystals carry their number (INSTANCE_CUSTOM.x)
uniform vec3 hi[4]; uniform vec3 md[4]; uniform vec3 lo[4];
uniform float own = 0.0;      // 1: a colour of its own for each (a stone): the MultiMesh's
uniform float dim = 0.0;      // 0 whole .. 1 nearly out
uniform float motion = 1.0;
varying vec3 vP; varying vec3 vN; varying vec3 col; varying flat int who;

void vertex() { vP = VERTEX; vN = normalize(MODEL_NORMAL_MATRIX * NORMAL); col = COLOR.rgb; who = clamp(int(INSTANCE_CUSTOM.x + 0.5), 0, 3); }
float stp(float e, float x) { float w = max(fwidth(x) * 0.7, 0.0005); return smoothstep(e - w, e + w, x); }
void fragment() {
	float k = dot(normalize(vN), normalize(vec3(-0.52, 0.70, 0.50)));
	vec3 a = own > 0.5 ? col : hi[who]; vec3 b = own > 0.5 ? mix(col * 0.72, vec3(0.36, 0.30, 0.46), 0.25) : md[who]; vec3 c = own > 0.5 ? mix(col * 0.34, INK, 0.4) : lo[who];
	vec3 o = mix(c, mix(b, a, stp(0.50, k)), stp(-0.12, k));
	if (own < 0.5) {
		float t = floor(TIME * motion * 8.0) / 8.0; float s = fract((vP.x * 0.9 + vP.y * 1.3) * 0.8 - t * 0.35);
		o = mix(o, mix(o, vec3(1.0), 0.8), stp(0.80, s) * (1.0 - stp(0.90, s)));
		o = mix(o, mix(lo[who], INK, 0.35), dim * 0.6);
	}
	ALBEDO = ink_out(o, OUTPUT_IS_SRGB);
}
