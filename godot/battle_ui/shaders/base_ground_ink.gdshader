// The ground of the build area in Ink Legend (base_ground.gd): the floor of a stage, calmer and darker than what stands on it. Every open tile is one
// slate slab, a little crooked, black round it, light on the two edges that face the sun, with a broken joint or two; a tile that opens next round
// is the same slab, dull and hatched; one that is still closed is shattered black ground. Shadows fall on it as one flat tone.
// No textures: all of it is drawn from a tile's number, so it is sharp at any size. Its colours come out as picked on every battlefield (ink_out).
shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform sampler2D state : filter_nearest, repeat_disable;     // a pixel a tile and a rim of one: R 1 open, about half: opens next round, 0 closed
uniform vec2 tiles = vec2(8.0);
uniform vec3 slab = vec3(0.392, 0.384, 0.480);
uniform vec3 slab2 = vec3(0.350, 0.340, 0.436);       // some stones, a step darker
uniform vec3 edge_lit = vec3(0.520, 0.510, 0.610);
uniform vec3 edge_dark = vec3(0.225, 0.212, 0.318);
uniform vec3 shade = vec3(0.158, 0.140, 0.232);       // in shadow
uniform vec3 dull = vec3(0.262, 0.248, 0.350);        // opens next round
uniform vec3 wild = vec3(0.182, 0.164, 0.250);        // closed
uniform vec3 wild2 = vec3(0.146, 0.130, 0.206);
varying vec2 at;             // in tiles from the board's middle
varying vec3 sunny;          // what it is in the sun over what it is in shadow

float h21(vec2 p) { vec3 q = fract(p.xyx * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 h22(vec2 p) { return vec2(h21(p + 3.7), h21(p.yx + 41.3)); }
float soft(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1.0, 0.0)), f.x), mix(h21(i + vec2(0.0, 1.0)), h21(i + vec2(1.0, 1.0)), f.x), f.y); }
// 1 where x > e, smooth over a pixel w wide
float past(float e, float x, float w) { return smoothstep(e - w, e + w, x); }
// a pen stroke from a to b, half as wide as w in its middle and pointed at both ends: 1 on it
float pen(vec2 p, vec2 a, vec2 b, float w, float px) {
	vec2 d = b - a; float t = clamp(dot(p - a, d) / dot(d, d), 0.0, 1.0); float k = w * smoothstep(0.0, 0.18, t) * smoothstep(1.0, 0.55, t);
	return k > 0.0005 ? 1.0 - past(k, length(p - a - d * t), px) : 0.0;
}

void vertex() { at = VERTEX.xz; }

void fragment() {
	float px = clamp(max(fwidth(at.x), fwidth(at.y)) * 0.7, 0.0005, 0.03);
	vec2 p = at + tiles * 0.5 + (vec2(soft(at * 3.1 + 7.0), soft(at.yx * 3.1 + 19.0)) - 0.5) * 0.022;      // no line quite straight
	vec2 id = floor(p); vec2 q = p - id - 0.5;
	bool on = all(greaterThanEqual(id, vec2(0.0))) && all(lessThan(id, tiles));
	float st = on ? texelFetch(state, ivec2(id) + 1, 0).r : 0.0;
	vec4 r = vec4(h22(id * 1.7 + 0.5), h22(id * 2.3 + 11.5));
	// how far inside the slab, from each of its four sides (left, right, back, front), and its broken corners
	vec4 tilt = (vec4(h22(id + 23.0), h22(id + 57.0)) - 0.5) * 0.050;
	float g = 0.468;
	vec4 d = vec4(q.x + g + tilt.x * q.y, g - q.x + tilt.y * q.y, q.y + g + tilt.z * q.x, g - q.y + tilt.w * q.x);
	float in_ = min(min(d.x, d.y), min(d.z, d.w));
	vec2 co = r.z < 0.5 ? vec2(r.x < 0.5 ? -1.0 : 1.0, r.y < 0.5 ? -1.0 : 1.0) : vec2(0.0);
	if (co.x != 0.0) in_ = min(in_, (0.80 + 0.08 * r.w - dot(q, co)) * 0.72);
	vec3 c; vec3 dark = shade;
	if (st > 0.2) {
		bool open = st > 0.7;
		// one or two broken joints cut the slab into stones, some of them a step darker
		float cut = (r.x - 0.5) * 0.46; float way = r.w; vec2 u = way < 0.5 ? q : q.yx; float bend = (r.y - 0.5) * 0.12;
		float line = u.x - cut - bend * u.y; float other = u.y - (r.z - 0.5) * 0.4 + bend * u.x; bool two = r.y > 0.62; bool one = r.y > 0.24;
		float tone = one ? (line > 0.0 ? r.z : fract(r.z + 0.45)) : r.z; if (two && line > 0.0 && other > 0.0) tone = fract(tone + 0.5);
		c = tone > 0.52 ? slab : slab2;
		if (one) {
			float brk = fract(r.x * 7.3) - 0.5;      // the joint stops short somewhere
			float w = 0.0095 * (0.55 + 0.9 * soft(at * 5.0)) * past(0.05, abs(u.y - brk), 0.03);
			c = mix(c, INK, w > 0.001 ? 1.0 - past(w, abs(line), px) : 0.0);
			if (two && line > 0.0) c = mix(c, INK, 1.0 - past(0.0085, abs(other), px));
		}
		c = mix(c, edge_dark, pen(q, vec2(0.05, 0.10) + tilt.xy * 4.0, vec2(0.24, 0.17) + tilt.zw * 4.0, 0.010, px));
		c = mix(c, edge_dark, pen(q, vec2(-0.27, -0.17) + tilt.yz * 4.0, vec2(-0.10, -0.13) + tilt.xw * 4.0, 0.009, px));
		// the sun is at the left and in front: those edges are light, the far ones dark
		float near_ = min(d.x, d.w); float far_ = min(d.y, d.z);
		c = mix(c, near_ < far_ ? edge_lit : edge_dark, 1.0 - past(near_ < far_ ? 0.030 : 0.026, in_, px));
		if (!open) {
			c = mix(dull, c, 0.10);
			float hatch = abs(fract((q.x + q.y) * 6.5 + 0.12 * soft(at * 6.0)) - 0.5) * 2.0;       // still under dust: broad pen strokes across it
			c = mix(c, wild2, (1.0 - past(0.36 * smoothstep(0.52, 0.10, abs(q.x - q.y)), hatch, px * 13.0)) * step(0.06, in_));
			c = mix(c, edge_dark, 1.0 - past(0.022, in_, px));
		}
		c = mix(INK, c, past(0.0, in_, px));
	} else {
		// broken ground: shards between black cracks
		vec2 s = p * 2.6; vec2 i = floor(s); vec2 f = s - i; float a = 9.0; vec2 ca = vec2(0.0); vec2 va = vec2(0.0);
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 n = vec2(float(x), float(y)); vec2 v = n + 0.15 + 0.7 * h22(i + n) - f; float l = dot(v, v); if (l < a) { a = l; ca = i + n; va = v; } }
		float b = 9.0;
		for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec2 n = vec2(float(x), float(y)); vec2 v = n + 0.15 + 0.7 * h22(i + n) - f; if (dot(v - va, v - va) > 0.001) b = min(b, dot((v + va) * 0.5, normalize(v - va))); }
		float k = h21(ca + 5.0); b /= 2.6;
		c = k > 0.72 ? INK : (k > 0.36 ? wild : wild2);
		c = mix(INK, c, past(0.010 + 0.016 * h21(ca + 9.0), b, px));
		if (on) c = mix(INK, c, past(0.012, in_, px)); else c = INK;
		dark = INK;
	}
	float l = max(c.r, max(c.g, c.b));
	vec3 low = min(c, dark);
	if (st > 0.2) low = mix(INK, shade, smoothstep(0.12, 0.26, l));      // the drawing stays black in the shadow
	vec3 hi = ink_out(c, OUTPUT_IS_SRGB); vec3 lo = ink_out(low, OUTPUT_IS_SRGB);
	ALBEDO = vec3(1.0);
	bool flat_ = CAMERA_VISIBLE_LAYERS == INK_MAP;       // the minimap's photograph has no shadows
	EMISSION = flat_ ? hi : lo;
	sunny = flat_ ? vec3(0.0) : OUTPUT_IS_SRGB ? to_linear(hi - lo) : hi - lo;      // (the Compatibility renderer takes light as linear and adds it as sRGB)
}

void light() {
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += sunny * smoothstep(0.55, 0.68, ATTENUATION);
}
