// The pieces' skin: one packed layer a material (paint.py), a tint in COLOR.rgb, COLOR.a = height over its foot, UV2.x = material (8, 9, 10: cloth,
// hide and wood in a side's colour), UV2.y = how burnt. INSTANCE_CUSTOM.x: whose it is. 4 texture reads, 3 when nothing burnt it.
uniform sampler2DArray layers : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 dye0 = vec3(0.05, 0.15, 0.65);
uniform vec3 dye1 = vec3(0.60, 0.06, 0.04);
uniform float still = 0.0;         // 1: calm effects, nothing drifts or sways
#include "res://godot/battle/lands/steel/clouds.gdshaderinc"
varying vec3 wp;
varying vec3 wn;
varying vec3 light;
varying flat float lay;
// the layer a code stands for, and the colour of the side it belongs to
float layer_of(float code) { return code < 7.5 ? floor(code + 0.5) : (code < 8.5 ? 3.0 : (code < 9.5 ? 7.0 : 0.0)); }
vec3 dye_of(float code, float side) { return code < 7.5 ? vec3(1.0) : mix(dye0, dye1, side); }
vec3 light_at(vec2 p, float t) { return mix(vec3(1.0), cloud_light(noise, p, t * (1.0 - still)), 0.7); }
void surface(vec2 uv, vec4 tint, float burnt, out vec3 col, out float ro, out float me, out vec2 g, out float ao) {
	vec4 s = texture(layers, vec3(uv, lay));
	vec4 n = texture(noise, wp.xz / 5.3 + wp.y * 0.13), m = texture(noise, wp.xz / 1.7 + wp.y * 0.41);
	g = s.rg * 2.0 - 1.0;
	bool metal = lay > 3.5 && lay < 4.5;
	col = tint.rgb * (0.38 + 1.0 * s.b);
	ro = 0.78; me = 0.0;
	if (metal) { col = mix(tint.rgb * (0.7 + 0.5 * s.b), vec3(0.13, 0.055, 0.025) * (0.5 + s.b), s.a * 0.85); ro = mix(0.34, 0.85, s.a); me = mix(0.75, 0.1, s.a); }
	else if (lay > 1.5 && lay < 2.5) { col = mix(col, col * vec3(0.72, 0.80, 0.58), s.a * 0.5 * smoothstep(0.2, 0.9, wn.y)); ro = 0.60; }
	// soot
	if (burnt > 0.0) {
		vec4 c = texture(layers, vec3(uv * 1.3, 6.0)); float k = smoothstep(0.75, 0.25, 1.0 - burnt + (n.g - 0.5) * 0.9 + (m.b - 0.5) * 0.3);
		col = mix(col, vec3(0.022, 0.020, 0.020) * (0.35 + 1.5 * c.b) + vec3(0.05) * c.a, k); g = mix(g, c.rg * 2.0 - 1.0, k); ro = mix(ro, 0.62, k); me *= 1.0 - k;
	}
	// rain has darkened it, and run off its top
	col *= 0.80 + 0.28 * n.r;
	ro = mix(ro, ro * 0.62, smoothstep(0.35, 0.95, wn.y) * (0.5 + 0.5 * n.b));
	// mud climbs from the foot
	float climb = smoothstep(0.42, 0.0, tint.a + (m.g - 0.5) * 0.5);
	col = mix(col, vec3(0.085, 0.067, 0.050) * (0.6 + 0.7 * m.r), climb * 0.8); ro = mix(ro, 0.62, climb); me *= 1.0 - climb;
	col *= light;
	ao = 0.45 + 0.55 * smoothstep(0.0, 0.55, tint.a);
}
