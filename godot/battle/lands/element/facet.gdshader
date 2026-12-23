// Faceted stone: flat planes of vertex colour with a chipped bright line on the edges that have one, light in the edges
// marked as seams, a warm glow from the abyss on everything that faces down, and haze with depth.
// UV, UV2.x: how far this point is from the triangle's three edges (99: no line there); UV2.y: which edges are seams (bits), and
// from 16 up how far up a chain it hangs. COLOR.a: 0 stands still, else when in its slow bob the piece is.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
#include "res://godot/battle/lands/element/living.gdshaderinc"

uniform sampler2D noise : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float deck = 0.0;                 // 1: the lane's paving, with light deep in some of its joints
uniform vec3 moon : source_color = vec3(0.70, 0.90, 0.85);
uniform vec3 rose : source_color = vec3(0.93, 0.66, 0.55);
uniform vec3 under : source_color = vec3(0.75, 0.50, 0.54);
uniform vec3 haze : source_color = vec3(0.20, 0.27, 0.33);
varying vec3 wp;
varying flat vec3 wn;
varying flat float ph;

void vertex() {
	ph = COLOR.a;
	wp = VERTEX;
	VERTEX.y += bob(ph, UV2.y, TIME);
	wn = NORMAL;
}

void fragment() {
	vec3 c = lin(COLOR.rgb);
	float ay = abs(wn.y);
	vec2 q = ay > 0.6 ? wp.xz : (abs(wn.x) > abs(wn.z) ? wp.zy : wp.xy);
	float g = texture(noise, q * 0.115).b;
	float g2 = texture(noise, q * 0.028 + 0.3).r;
	float g3 = texture(noise, q * 0.41 + 0.17).b;
	float up = clamp(wn.y, 0.0, 1.0);
	c *= mix(0.80, 1.20, g) * mix(0.86, 1.14, g2) * (0.82 + 0.18 * smoothstep(0.22, 0.36, g3));
	// how wide a pixel is here; a face seen on edge has no more of it than one seen well, or its seam would light all of it
	float px = clamp(length(fwidth(wp)) * 0.7, 0.001, 0.16);
	vec3 d = vec3(UV, UV2.x);
	int f = int(UV2.y + 0.5) & 15;
	float side = smoothstep(-14.0, 14.0, wp.x + (g2 - 0.5) * 8.0);
	vec3 glow = mix(moon, rose, side);
	float pulse = 0.78 + 0.22 * breath(TIME * 0.8 + wp.x * 0.25 + wp.z * 0.4 + ph * 30.0);
	vec3 seam = vec3(float(f & 1), float((f >> 1) & 1), float((f >> 2) & 1));
	vec3 de = d + seam * 99.0;
	float e = min(de.x, min(de.y, de.z)) + (g - 0.5) * 0.09 + 0.04 * (1.0 - smoothstep(0.35, 0.55, g2));
	float w = max(0.045, px * 0.8);
	float line = (1.0 - smoothstep(w * 0.3, w, e)) * min(1.0, 0.06 / px + 0.25);
	c = mix(c, c * 1.55 + 0.004, line * (0.35 + 0.65 * smoothstep(-0.25, 0.7, wn.y)) * (0.4 + 0.9 * g2) * mix(1.0, 0.45, deck));
	vec3 em = vec3(0.0);
	if (deck > 0.5) {
		// hairline cracks, here and there
		float hair = abs(texture(noise, q * 0.045 + 0.71).r - 0.5) + (g - 0.5) * 0.02;
		c *= 1.0 - 0.24 * (1.0 - smoothstep(0.002, 0.009, hair)) * smoothstep(0.57, 0.67, g2);
		// the moon lies on the middle of the lane, where the fight is
		c *= mix(1.0, mix(0.94, 1.08, 1.0 - smoothstep(half_wide * 0.55, half_wide + 3.5, abs(wp.z))), up);
		// the joints: only a few glow, off the middle of the lane, strongest at the bottom
		float where = texture(noise, wp.xz * 0.021 + vec2(0.13, 0.57)).r;
		float m = smoothstep(0.60, 0.70, where) * smoothstep(half_wide * 0.25, half_wide * 0.75, abs(wp.z) + max(0.0, abs(wp.x) - 18.0));
		em += glow * (f == 8 ? pulse * 0.62 : 0.0);
		float deep = 1.0 - smoothstep(-0.34, -0.06, wp.y);
		em += glow * m * pulse * deep * 0.95;
		c *= mix(1.0, 0.92, deep);
	} else {
		// lichen on what faces up, strata in what does not
		float moss = texture(noise, q * 0.09 + 0.45).r;
		c *= mix(1.0, mix(0.72, 1.30, smoothstep(0.40, 0.64, moss + (g3 - 0.5) * 0.12)), step(COLOR.r + 0.03, COLOR.g) * up);
		c *= mix(mix(0.80, 1.16, texture(noise, vec2((wp.x + wp.z) * 0.012, wp.y * 0.16 + g2 * 0.3)).r), 1.0, smoothstep(0.3, 0.8, ay));
		// light in the seams, softer where a pixel covers most of one
		vec3 ds = d + (1.0 - seam) * 99.0;
		float s = max(0.0, min(ds.x, min(ds.y, ds.z)));
		if (s < 50.0) em += glow * ((1.0 - smoothstep(0.0, max(0.10, px), s)) * 1.5 + 0.35 * exp(-s * 2.2)) * pulse * mix(1.0, 0.55, smoothstep(0.05, 0.11, px));
	}
	// the abyss lights what faces down and out
	float fill = (1.0 - smoothstep(-0.7, 0.75, wn.y)) * (1.0 - smoothstep(-3.5, 0.3, wp.y));
	float low = 1.0 - smoothstep(-9.0, -1.0, wp.y);
	em += c * mix(vec3(0.42, 0.62, 0.66), under, smoothstep(-16.0, 10.0, wp.x)) * fill * mix(1.2, 2.8, low);
	FOG = air(length(VERTEX), wp.z);
	// depth
	float hz = min((1.0 - smoothstep(-48.0, -6.0, wp.y)) * 0.9 + (1.0 - smoothstep(-75.0, -26.0, wp.z)) * 0.6, 0.92);
	ALBEDO = clamp(c * (OUTPUT_IS_SRGB ? 0.84 : 1.0) * (1.0 - hz), 0.0, 1.0);
	EMISSION = clamp(em * (1.0 - hz * 0.6) + haze * hz * 0.55, 0.0, 1.0);
}
