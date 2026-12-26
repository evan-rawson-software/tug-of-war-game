// The mountain path: warm paper with a few soft washes, and a darker, cooler verge beyond its torn edge. Shadows fall on it as
// one flat tone. Its ink (slabs, cracks, the edge line) is drawn as strokes by field.gd, over it.
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
uniform vec3 paper; uniform vec3 paper2; uniform vec3 verge; uniform vec3 verge2; uniform vec3 shade = vec3(0.40, 0.42, 0.47);
varying vec3 wp;
varying vec3 col;
varying float mist;
varying float plain;
void vertex() { wp = here((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz); }
void fragment() {
	vec4 a = texture(tex, wp.xz * 0.021);
	vec4 b = texture(tex, wp.zx * vec2(0.09, 0.012) + 0.4);     // streaks along the lane
	float in_path = UV.y + (texture(tex, wp.xz * 0.06).b - 0.5) * 1.1;
	float e = fwidth(in_path) + 0.01;
	// two washes with crisp drying edges, stronger toward the sides
	float side = smoothstep(5.5, 0.0, UV.y);
	float w1 = smoothstep(0.0, 0.035, a.b - 0.62 + 0.14 * side);
	float w2 = smoothstep(0.0, 0.03, b.g - 0.90 + 0.22 * side) * smoothstep(0.2, 0.7, a.a * 0.4 + 0.5);
	vec3 c = mix(paper, paper2, w1 * (0.35 + 0.35 * side));
	c = mix(c, paper2, w2 * (0.25 + 0.45 * side));
	c *= 0.985 + 0.03 * b.a;
	float vw = smoothstep(0.0, 0.03, texture(tex, wp.xz * 0.045 + 0.7).b - 0.55);
	vec3 v = mix(verge, verge2, vw);
	c = mix(v, c, smoothstep(-e, e, in_path));
	col = c;
	mist = smoothstep(46.0, 85.0, abs(wp.x) - place.y) * 0.9;
	if (mist_lift > 0.1) {      // Thick Fog: tongues of it lap over the path's edge, more on the far half
		float n = texture(tex, wp.xz * vec2(0.022, 0.045) + vec2(CLOCK * 0.006, 0.0)).b * 5.0 + texture(tex, wp.xz * 0.09).b;
		float q = clamp((n - UV.y - 1.2 - 0.10 * wp.z + 0.035 * wp.x * 26.75 / (26.75 + place.y)) * 0.55, 0.0, 1.0) * 3.0;
		mist = max(mist, (floor(q) + smoothstep(0.0, 0.12, fract(q))) / 3.0 * 0.72);
	}
	plain = ON_MAP;
	ALBEDO = vec3(1.0);
	if (plain > 0.5) EMISSION = SHOWN(col);
}
void light() {
	if (LIGHT_IS_DIRECTIONAL && plain < 0.5) {
		float sh = smoothstep(0.55, 0.68, ATTENUATION);
		DIFFUSE_LIGHT += mix(mix(col * shade, col, sh), mist_col, mist);
	}
#ifdef LAMPS
	if (!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += col * (1.0 - mist) * lamp(ATTENUATION, 0.75, texture(tex, wp.xz * 0.11).g) * LIGHT_COLOR;
#endif
}
