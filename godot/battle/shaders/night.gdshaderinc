// Aether (docs/unit-looks.md): the paint of an Aether unit or building turned to living night sky. Its light and shade stay, as
// steps from inky violet to deep sea green, with a few soft stars that hold still in the view, and a pale sea-green rim.
// Include colour.gdshaderinc first and define lin().

// light laid over the paint: in linear light the same amount spreads much wider
#define NIGHT_ADD(a) (OUTPUT_IS_SRGB ? (a) : pow(a, 1.9))

// base: the paint, in the renderer's own light. at: metres across the view from the model's middle
vec3 night(vec3 base, vec2 at) {
	vec3 p = OUTPUT_IS_SRGB ? base : to_srgb(base);
	float v = dot(p, vec3(0.3, 0.55, 0.15));
	v = smoothstep(0.0, 1.3, v);
	// no plain blue anywhere: that is a team's colour, and red against it
	vec3 c = mix(vec3(0.1, 0.07, 0.17), vec3(0.09, 0.19, 0.25), smoothstep(0.0, 0.25, v));
	c = mix(c, vec3(0.07, 0.36, 0.35), smoothstep(0.2, 0.6, v));
	c = mix(c, vec3(0.17, 0.55, 0.48), smoothstep(0.55, 1.0, v));
	// a violet cloud here and there
	float cloud = 0.5 + 0.5 * sin(at.x * 2.3 + 1.7 * sin(at.y * 1.9 + 0.6));
	c = mix(c, vec3(c.g * 0.72 + 0.05, c.g * 0.3, c.b * 0.8 + 0.03), cloud * cloud * 0.55);
	return lin(c);
}

// away: metres from the camera. The rim is broader far off, so it still shows on a unit in the battle's own view
vec3 night_rim(float fr, float away) {
	return lin(vec3(0.553, 0.96, 0.816)) * NIGHT_ADD(smoothstep(mix(0.5, 0.36, smoothstep(12.0, 34.0, away)), 0.92, fr) * 0.9);
}

float star_h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

// at: metres across the view from the model's middle; t: seconds (0 or held: they don't twinkle)
vec3 stars(vec2 at, float t) {
	float a = 0.0;
	for (int i = 0; i < 2; i++) {
		vec2 q = at * (i == 0 ? 2.2 : 4.2) + float(i) * 7.3;
		vec2 c = floor(q);
		float h = star_h(c);
		vec2 d = q - c - 0.5 - (vec2(star_h(c + 3.1), star_h(c + 5.7)) - 0.5) * 0.5;
		float s = (i == 0 ? 0.27 : 0.19) * (0.6 + 0.4 * star_h(c + 9.2));
		vec2 e = abs(d) / s;
		float four = max(0.0, 1.0 - (e.x + e.y + 3.0 * e.x * e.y)); // a four-point star
		four += exp(-dot(e, e) * 12.0);
		a += four * step(h, i == 0 ? 0.6 : 0.4) * (0.8 + 0.2 * sin(t * (0.5 + h) + h * 40.0));
	}
	return lin(vec3(0.86, 1.0, 0.95)) * NIGHT_ADD(min(a, 1.0));
}
