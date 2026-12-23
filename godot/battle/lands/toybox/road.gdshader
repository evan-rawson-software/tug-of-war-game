// The lane: big lacquered jigsaw tiles, matt and calm, with soft bevels and thin gaps; a round dais of wedge tiles at each tower.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D detail : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 base : source_color = vec3(0.735, 0.672, 0.560);
uniform float tile = 4.1;
uniform float half_len = 26.75;
uniform vec4 court = vec4(0.0);   // the paving under the player's base: middle x, z, half sizes
varying vec2 at;     // in the battlefield's own frame: x 0 is the lane's middle, whatever its length

float h1(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
// distance and slope together (x: distance, yz: which way it grows)
vec3 sm(vec3 a, vec3 b, float k) {
	float h = clamp(0.5 + 0.5 * (b.x - a.x) / k, 0.0, 1.0);
	vec3 m = mix(b, a, h); m.x -= k * h * (1.0 - h); return m;
}
vec3 side(vec3 d, vec2 q, vec2 c, float rad, bool tab, float k) {
	vec2 v = q - c; float l = max(length(v), 1e-4); vec3 o = vec3(l - rad, v / l);
	return tab ? sm(d, o, k) : -sm(-d, o, k);
}
vec3 jig(vec2 p, float rad, out vec2 c) {
	c = floor(p); vec3 f;
	for (int it = 0; it < 2; it++) {
		vec2 q = p - c;
		bool r = h1(c) > 0.5; bool l = h1(c - vec2(1, 0)) <= 0.5; bool b = h1(c + 7.3) > 0.5; bool t = h1(c + 7.3 - vec2(0, 1)) <= 0.5;
		float o = rad * 0.62; float k = rad * 0.5;
		vec3 fr = side(vec3(q.x - 1.0, 1, 0), q, vec2(1.0 + (r ? o : -o), 0.5), rad, r, k);
		vec3 fl = side(vec3(-q.x, -1, 0), q, vec2(l ? -o : o, 0.5), rad, l, k);
		vec3 fb = side(vec3(q.y - 1.0, 0, 1), q, vec2(0.5, 1.0 + (b ? o : -o)), rad, b, k);
		vec3 ft = side(vec3(-q.y, 0, -1), q, vec2(0.5, t ? -o : o), rad, t, k);
		vec3 x = fr.x > fl.x ? fr : fl; vec3 y = fb.x > ft.x ? fb : ft;
		f = x.x > y.x ? x : y;
		if (f.x <= 0.0) { f = -sm(-x, -y, 0.05); break; }
		c += f == fr ? vec2(1, 0) : (f == fl ? vec2(-1, 0) : (f == fb ? vec2(0, 1) : vec2(0, -1)));
	}
	return f;
}

void vertex() { at = VERTEX.xz; }

void fragment() {
	vec2 p = at;
	vec2 cell; vec3 f = jig(p / tile + vec2(0.5, 0.5), 0.148, cell); f.x *= tile;
	float id = h1(cell * 1.7 + 3.1);
	vec3 tint = vec3(1.0) + (id - 0.5) * vec3(0.10, 0.10, 0.10);
	if (h1(cell + 11.0) > 0.84) tint *= vec3(0.955, 0.925, 0.875);
	if (court.z > 0.0) { vec2 q = (cell * tile - court.xy) / court.zw; if (max(abs(q.x), abs(q.y)) < 1.0 && p.x < -half_len) tint *= mod(cell.x + cell.y, 2.0) > 0.5 ? vec3(0.62, 0.60, 0.575) : vec3(0.76, 0.74, 0.715); }
	// the dais round each tower
	vec2 t = p - vec2(sign(p.x) * half_len, 0.0); float R = length(t);
	if (R < 5.5) {
		vec2 dir = t / max(R, 1e-3);
		float n = R > 4.1 ? 20.0 : 12.0; float a = atan(t.y, t.x) / TAU * n + (R > 4.1 ? 0.0 : 0.5);
		float w = (fract(a) - 0.5); float arc = TAU * R / n;
		vec2 tang = vec2(-dir.y, dir.x);
		vec3 s = vec3((abs(w) - 0.5) * arc, tang * sign(w));
		float r0 = R > 4.1 ? 4.1 : 0.0; float r1 = R > 4.1 ? 5.5 : 4.1;
		vec3 q = R - r0 < r1 - R ? vec3(r0 - R, -dir) : vec3(R - r1, dir);
		f = -sm(-s, -q, 0.18);
		id = h1(vec2(floor(a), r1));
		tint = (R > 4.1 ? vec3(0.90, 0.875, 0.84) : vec3(1.03, 1.02, 1.0)) * (1.0 + (id - 0.5) * 0.05);
	}
	float pix = (fwidth(p.x) + fwidth(p.y)) * 0.6;
	float d = -f.x;
	float gap = smoothstep(0.050 + pix, 0.022, d);
	float bev = smoothstep(0.20, 0.06, d) * (1.0 - gap);
	vec4 tx = texture(detail, p * vec2(0.055, 0.16) + id * 7.0);
	vec4 bl = texture(detail, p * 0.03);
	vec3 c = base * tint * (0.955 + 0.07 * tx.r) * (0.97 + 0.06 * bl.b);
	c *= 0.965 + 0.07 * texture(detail, p * vec2(0.17, 0.62) * 0.9 + id * 3.0).r * smoothstep(0.045, 0.012, pix) + 0.025 * smoothstep(0.012, 0.045, pix);   // fine grain, close up
	c *= mix(vec3(0.995, 1.0, 1.01), vec3(1.015, 1.0, 0.97), smoothstep(-half_len, half_len, p.x));
	c = mix(c, c * vec3(0.44, 0.37, 0.30), gap * 0.80);
	vec3 n = normalize(vec3(f.y * bev * 0.95, 1.0, f.z * bev * 0.95));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c;
	ROUGHNESS = 0.55 + 0.12 * bl.b; SPECULAR = 0.35;
}
