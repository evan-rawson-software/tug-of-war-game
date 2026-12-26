// Shared by the ink shaders: the mist in the gorge (by height, breathing slowly) and the paling of far things. All of it is measured
// in the battlefield's own frame (land.gd): here() takes a world position into it.
uniform sampler2D tex : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 mist_col = vec3(0.75, 0.74, 0.64);
uniform float mist_lift = 0.0;
uniform vec2 mist_y = vec2(-3.6, -13.5);
uniform vec4 place = vec4(0.0, 0.0, 0.0, 90.0);      // the lane's middle in the world; how much longer (each way) and wider it is than solo's; how far off outlines still swell
uniform vec4 drop = vec4(0.0);                       // two lanes: how far apart each has moved from the middle, half the lane's length, and between how many metres from a tower they part (battle_lane.gd Way)
uniform float still = 0.0;                           // 1: calm effects, nothing drifts
#define CLOCK (TIME * (1.0 - still))

uniform vec3 mist_deep = vec3(0.45, 0.50, 0.46);

vec3 here(vec3 world) { return world - vec3(place.x, 0.0, 0.0); }

// the mist's own colour: a few broad washes with crisp drying edges, drifting. The gorge's floor is nothing else
vec3 mist_hue(vec3 p, float t) {
	float n = textureLod(tex, p.xz * vec2(0.0065, 0.016) + vec2(t * 0.0016, 0.0), 0.0).b;
	float k = textureLod(tex, p.xz * vec2(0.010, 0.027) + vec2(-t * 0.0022, 0.3), 0.0).b;
	float w = smoothstep(0.35, 0.95, n) * 0.42 + smoothstep(0.58, 0.60, k) * 0.15 + smoothstep(0.74, 0.76, k) * 0.15;
	return mix(mist_col, mist_deep, w * smoothstep(90.0, 30.0, abs(p.z) - place.z) * smoothstep(-6.0, -12.0, p.y));
}

// between two lanes the mist stands higher, so the gap reads as open air and not as a step
float mist_up(vec3 p) {
	float a = drop.x * smoothstep(drop.z, drop.w, drop.y - abs(p.x));
	return mist_lift + 4.4 * smoothstep(1.5, 3.5, a) * step(abs(p.z), a + 0.6);
}

float mist_at(vec3 p, float t) {
	float n = textureLod(tex, p.xz * 0.011 + vec2(t * 0.0032, t * 0.0011), 1.0).b;
	float n2 = textureLod(tex, vec2(p.x + p.z * 0.6, p.y * 0.7 + p.z * 0.3) * 0.05 + 0.2, 1.0).b;
	float m = smoothstep(mist_y.x, mist_y.y, p.y - mist_up(p) + (n - 0.5) * 5.0 + (n2 - 0.5) * 1.6);
	// laid on in four washes, each with a crisp drying edge
	float q = m * 4.0;
	m = max(m, smoothstep(-11.0, -14.6, p.y));
	q = m * 4.0;
	m = mix(m, min(floor(q) + smoothstep(0.0, 0.10, fract(q)), 4.0) * 0.25, 0.8);
	float far = smoothstep(17.0, 78.0, -p.z - place.z) * 0.86 + smoothstep(46.0, 85.0, abs(p.x) - place.y) * 0.8;
	float low = smoothstep(4.0, -8.0, p.y) * smoothstep(14.0, 30.0, -p.z - place.z) * 0.5;
	return clamp(1.0 - (1.0 - m) * (1.0 - min(far, 0.9)) * (1.0 - low), 0.0, 1.0);
}

// the Compatibility renderer shows an unshaded colour as it is, Forward+ takes it as linear light
#define SHOWN(c) (OUTPUT_IS_SRGB ? pow(max(c, vec3(0.0)), vec3(1.0 / 2.2)) : (c))

// the minimap's photograph is taken by a camera with no perspective: there the mist is a flat, darker blue-green
#define ON_MAP step(0.5, PROJECTION_MATRIX[3][3])
vec3 map_mist(vec3 hue, float on_map) { return mix(hue, vec3(0.070, 0.128, 0.128), on_map); }

// what shows through mist goes cool and blue-green before it is gone
vec3 in_mist(vec3 c, float m, vec3 hue) {
	return mix(c, hue, m) * mix(vec3(1.0), vec3(0.76, 0.93, 0.98), 3.4 * m * (1.0 - m));
}
