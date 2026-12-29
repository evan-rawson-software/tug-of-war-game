// The elemental attack effects (element_fx.gd has the design): a blow that lands and a shot in flight, each one instance of a mesh of loose quads that are
// moved and drawn entirely here, so a crowd of them is one draw call and next to no script time. Flat colour in hard steps with a pen line, like the rest of Ink Legend.
// The instance's basis is no turn and size but three rows of numbers: [0] the way the blow or the shot goes, [1] its radius, how many pieces, its strength step (0 to 4),
// [2] what it is (0 a hit, 1 a shot's tail, 2 a shot that is the element itself, with its tail), how far down the ground is (a hit) or how fast it flies, 1 for Calm effects.
// INSTANCE_CUSTOM: x seed, y element (0 to 6), z how far along a hit is (0 to 1) or how long a shot has flown, w how far it has come. UV2.x: the quad's number.
// elements.png (tools/paint_elements.py) holds each piece as distances: r from its rim, g from the rim of its light part, b from that of its hot heart.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform sampler2D pieces : filter_linear_mipmap, repeat_disable;
uniform vec3 base[7];
uniform vec3 light[7];
uniform vec3 hot[7];
varying flat vec3 c0;
varying flat vec3 c1;
varying flat vec3 c2;
varying flat vec3 pen;      // the colour of its line
varying flat vec2 gone;     // how far it has burnt away from its rim, how thick its line is

const float NEAR = 1.3;     // drawn this far on the camera's side of the bodies, or whoever is struck hides it

float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }


void vertex() {
	float i = UV2.x; float n = MODEL_MATRIX[1].y; float stage = MODEL_MATRIX[1].z; float R = MODEL_MATRIX[1].x;
	vec3 dir = MODEL_MATRIX[0].xyz; float what = MODEL_MATRIX[2].x; bool calm = MODEL_MATRIX[2].z > 0.5;
	int e = int(INSTANCE_CUSTOM.y + 0.5); float sd = INSTANCE_CUSTOM.x * 91.0 + i * 3.7;
	float h1 = h(sd + 1.0); float h2 = h(sd + 2.0); float h3 = h(sd + 3.0); float h4 = h(sd + 4.0);
	vec3 at = MODEL_MATRIX[3].xyz; vec3 o = vec3(0.0); vec2 flat_ = vec2(0.0);      // flat_: moved across the picture, in radii
	vec2 sz = vec2(0.0); float turn = 0.0; float cell = 0.0; float burn = 0.0; float line = 0.10;
	c0 = base[e]; c1 = light[e]; c2 = hot[e]; pen = INK;
	vec3 right = vec3(VIEW_MATRIX[0].x, VIEW_MATRIX[1].x, VIEW_MATRIX[2].x);
	if (what < 0.5) {
		float k = INSTANCE_CUSTOM.z; float q = 1.0 - pow(1.0 - k, 3.0); float low = MODEL_MATRIX[2].y / R;
		float an = (i + h1 * 0.8) * 2.399; vec3 out_ = vec3(cos(an), 0.0, sin(an));
		float pop = min(1.0, k * 9.0) ; float die = smoothstep(1.0, 0.55, k);
		if (e == 0) {               // fire: a splash, tongues that lick up, embers
			if (i < 0.5) { cell = 3.0; sz = vec2(0.78 * (0.55 + 0.45 * pop)); turn = h1 * 6.28; burn = smoothstep(0.12, 0.42, k) * 1.1; o.y = 0.05; }
			else if (mod(i, 2.0) > 0.5) {
				float g = min(1.0, k * 4.5 + 0.25); cell = h3 > 0.5 ? 0.0 : 1.0; sz = vec2(0.40, 0.50 + 0.26 * h2) * g * (0.75 + 0.5 * h4);
				o = out_ * (0.35 + 0.50 * h3) * (0.5 + 0.6 * q) + vec3(0.0, 0.05 + 0.85 * q * (0.6 + 0.6 * h2), 0.0); turn = (h1 - 0.5) * 0.7; burn = smoothstep(0.25, 0.95, k) * 1.1; }
			else { cell = 2.0; line = 0.07; vec3 v = out_ * (0.7 + 0.8 * h2) + vec3(0.0, 1.3 + 0.9 * h3, 0.0); o = v * q * 0.95 - vec3(0.0, 0.35 * k * k, 0.0); vec2 s = (VIEW_MATRIX * vec4(v, 0.0)).xy; turn = atan(s.x, s.y); sz = vec2(0.17, 0.24) * die * (0.8 + 0.5 * h4); }
		} else if (e == 1) {        // frost: cold mist along the ground, a frost flower, splinters thrown out
			if (i < 1.5) { cell = 6.0; float sg = i < 0.5 ? -1.0 : 1.0; o = right * sg * (0.25 + 0.55 * q) + vec3(0.0, -min(low, 0.75) + 0.10 * k, 0.0); sz = vec2(0.52, 0.40) * (0.6 + 0.55 * q); burn = smoothstep(0.30, 0.95, k) * 1.05; line = 0.05; }
			else if (i < 2.5) { cell = 7.0; sz = vec2(0.70 * (0.5 + 0.5 * pop)); turn = h1 * 1.0 + k * 0.5; burn = smoothstep(0.25, 0.75, k) * 0.9; line = 0.05; }
			else { bool big = mod(i, 3.0) < 1.5; cell = big ? 4.0 : 5.0; vec3 v = normalize(out_ + dir * 0.45 + vec3(0.0, 0.35 + 0.9 * h2, 0.0)) * (0.9 + 0.45 * h3); o = v * (0.45 + 0.95 * q) - vec3(0.0, 0.7 * k * k, 0.0);
				vec2 s = (VIEW_MATRIX * vec4(v, 0.0)).xy; turn = big ? atan(s.x, s.y) : h4 * 6.28 + k * 5.0; sz = (big ? vec2(0.42) : vec2(0.18)) * die * (0.8 + 0.4 * h4); }
		} else if (e == 2) {        // storm: a spark, and forks that jump to another place a few times
			float st = calm ? 0.0 : floor(k * 7.0); float j = h(sd + st * 7.3); float j2 = h(sd + st * 3.1 + 5.0);
			pen = vec3(0.20, 0.10, 0.62);      // a violet line: from far off that is what tells it from Light
			if (i < 0.5) { cell = 10.0; sz = vec2(0.80 * (0.6 + 0.4 * pop) * (0.8 + 0.4 * j)); turn = j * 1.5; burn = smoothstep(0.20, 0.65, k) * 0.9; line = 0.05; }
			else if (i > 5.5) { cell = 11.0; vec2 v = vec2(cos(h1 * 6.283), sin(h1 * 6.283)); flat_ = v * (0.5 + (0.6 + 0.5 * h2) * q) - vec2(0.0, 0.3 * k * k); turn = atan(v.x, v.y) + (j - 0.5); sz = vec2(0.24) * die * (0.8 + 0.5 * h3); line = 0.05; }
			else { cell = j2 < 0.4 ? 8.0 : (j2 < 0.8 ? 9.0 : 11.0); float a = (i + 0.55 * j) * 1.2566; turn = a; float L = (0.48 + 0.22 * h2) * (0.75 + 0.5 * j) * (1.35 - 0.09 * stage); sz = vec2(L * (j > 0.5 ? 0.8 : -0.8), L) ;
				flat_ = vec2(sin(a), cos(a)) * (L * 0.86 + 0.10 + 0.25 * q); burn = smoothstep(0.45, 0.9, k + 0.2 * h3) * 0.8; if (!calm && j2 > 0.80) sz = vec2(0.0); line = 0.045; }
		} else if (e == 3) {        // earth: dust, then rocks that fly up and fall back, and with strength slabs that break out of the ground
			if (i < 1.5) { cell = 14.0; float sg = i < 0.5 ? -1.0 : 1.0; o = right * sg * (0.20 + 0.60 * q) + vec3(0.0, -min(low, 0.75) + 0.18 * q, 0.0); sz = vec2(0.52, 0.42) * (0.55 + 0.55 * q); burn = smoothstep(0.28, 0.95, k) * 1.05; line = 0.07; c0 = vec3(0.72, 0.58, 0.40); c1 = vec3(0.93, 0.84, 0.66); }
			else if (stage > 2.5 && i > 6.5 && i < 9.5) { cell = 15.0; float g = min(1.0, k * 7.0) * smoothstep(1.0, 0.7, k); float s = i - 8.0; float H = 0.50 - 0.12 * abs(s); o = right * s * 0.36 + vec3(0.0, -min(low, 0.75) + (g - 0.45) * H, 0.0); turn = s * 0.45; sz = vec2(0.32, H) * g; }
			else { cell = mod(i, 2.0) < 0.5 ? 12.0 : 13.0; float up = 1.1 + 1.2 * h2; o = out_ * (0.55 + 0.95 * h3) * (0.35 + 1.0 * k) + dir * 0.35 * k + vec3(0.0, up * 2.6 * k * (0.92 - k), 0.0); turn = h4 * 6.28 + k * (h1 - 0.5) * 14.0; sz = vec2(0.17 + 0.15 * h4) * (1.4 - 0.10 * stage) * smoothstep(1.0, 0.8, k) * (0.6 + 0.4 * pop); }
		} else if (e == 4) {        // shadow: smoke and wisps that curl into a hole, which closes on them
			float s = 1.0 - k;
			if (i < 0.5) { cell = 16.0; sz = vec2(0.95 * (0.20 + 0.80 * s)) * smoothstep(0.0, 0.12, k); turn = -k * 6.0 + h1 * 6.28; line = 0.07; burn = smoothstep(0.8, 1.0, k); }
			else if (i < 1.5) { cell = 19.0; sz = vec2(0.46 * sin(PI * pow(k, 0.6)) + 0.10 * s); turn = k * 4.0; }
			else if (mod(i, 4.0) < 0.5) { cell = 17.0; float a = i * 2.399 + k * 3.6; flat_ = vec2(cos(a), sin(a)) * 0.75 * s; sz = vec2(0.55 * s + 0.05); turn = k * 7.0 + h1 * 6.28; line = 0.07; }
			else { cell = 18.0; float a = i * 2.399 + h1 + k * 3.4; float r = (0.95 + 0.25 * h2) * pow(s, 0.8); flat_ = vec2(cos(a), sin(a) * 0.85) * r; sz = vec2(0.24 + 0.10 * h3) * pow(s, 0.6) * smoothstep(0.0, 0.15, k); turn = h4 * 6.28; c0 = vec3(0.70, 0.27, 0.92); c1 = vec3(0.29, 0.10, 0.42); }
			pen = vec3(0.10, 0.03, 0.17);
		} else if (e == 5) {        // light: a flash, rays that rise round it, glints
			if (i < 0.5) { cell = 20.0; sz = vec2(1.0 * (0.45 + 0.55 * pop)); turn = 0.2 * k; burn = smoothstep(0.18, 0.60, k) * 1.0; line = 0.05; }
			else if (mod(i, 2.0) > 0.5 && i < 10.0) { cell = 21.0; float s = ((i - 1.0) * 0.5 - 2.0); if (n < 9.5) s = (i - 1.0) * 0.5 - floor(n * 0.5 - 0.5) * 0.5; float a = s * 0.46 + (h1 - 0.5) * 0.2; float H = (0.62 - 0.06 * abs(s)) * min(1.0, 0.35 + k * 3.5) * (0.85 + 0.35 * h2);
				flat_ = vec2(sin(a), cos(a)) * (H * 0.9 + 0.22 + 0.55 * q) - vec2(0.0, 0.25); turn = a; sz = vec2(0.42, H); burn = smoothstep(0.35, 0.95, k) * 0.9; line = 0.05; }
			else { cell = 22.0; o = out_ * (0.4 + 0.6 * h2) * (0.5 + 0.5 * q) + vec3(0.0, 0.2 + 1.3 * q * (0.5 + 0.7 * h3), 0.0); sz = vec2(0.28 + 0.14 * h4) * sin(PI * clamp(k * 1.2 - 0.2 * h1, 0.0, 1.0)); line = 0.04; }
			pen = vec3(0.45, 0.25, 0.04);
		} else {                    // aether: a turning arc, stars and prisms that swing out
			if (i < 0.5) { cell = 26.0; sz = vec2(0.55 + 0.50 * q); turn = k * 5.0 + h1 * 6.28; burn = smoothstep(0.35, 0.95, k); line = 0.06; }
			else if (i < 1.5) { cell = 24.0; sz = vec2(0.60 * (0.5 + 0.5 * pop)); turn = k * 1.5; burn = smoothstep(0.20, 0.70, k); line = 0.06; }
			else { cell = mod(i, 2.0) < 0.5 ? 24.0 : 25.0; float a = i * 2.399 + k * 2.4; flat_ = vec2(cos(a), sin(a)) * (0.30 + (0.60 + 0.35 * h2) * q); sz = (cell < 24.5 ? vec2(0.26) : vec2(0.24, 0.28)) * die * (0.8 + 0.5 * h3); turn = h4 * 6.28 + k * 3.0; line = 0.06; }
		}
	} else {
		float t = INSTANCE_CUSTOM.z; float v = MODEL_MATRIX[2].y; vec2 fly = (VIEW_MATRIX * vec4(dir, 0.0)).xy; float ahead = atan(fly.x, fly.y);
		if (i < 0.5) {              // the shot itself: a ball of fire, a splinter, a spark, a rock, a hole, a star
			if (what < 1.5) sz = vec2(0.0);
			else if (e == 0) { cell = 27.0; turn = ahead + PI; sz = vec2(1.0, 1.15 + 0.12 * sin(t * 40.0)); o = -dir * 0.30; }
			else if (e == 1) { cell = 4.0; turn = ahead; sz = vec2(1.45, 1.25); line = 0.08; }
			else if (e == 2) { cell = 10.0; pen = vec3(0.20, 0.10, 0.62); float j = calm ? 0.3 : h(floor(t * 20.0) + sd); turn = j * 6.0; sz = vec2(1.15 + 0.4 * j); line = 0.05; }
			else if (e == 3) { cell = 12.0; turn = t * 9.0; sz = vec2(1.0); }
			else if (e == 4) { cell = 19.0; turn = t * 5.0; sz = vec2(1.05 + 0.12 * sin(t * 26.0)); pen = vec3(0.10, 0.03, 0.17); }
			else if (e == 5) { cell = 20.0; turn = t * 2.0; sz = vec2(1.5); line = 0.05; pen = vec3(0.45, 0.25, 0.04); }
			else { cell = 24.0; turn = t * 6.0; sz = vec2(1.15); line = 0.07; }
		} else {                    // and what it leaves behind it: every piece is let go at the shot, stays where that was and is gone LEN later
			float LEN = 1.5 + 0.75 * stage; float g = t * v / LEN + i / (n - 1.0) + 0.13 * h1; float ph = fract(g); float s2 = sd + floor(g) * 5.3; float back = ph * LEN;
			float j1 = h(s2 + 6.0) - 0.5; float j2 = h(s2 + 7.0) - 0.5; float w = 1.0 - ph;
			o = (-dir * back + vec3(j1 * dir.z, 0.0, -j1 * dir.x) * (0.25 + 0.6 * ph)) / R + vec3(0.0, j2 * (0.35 + 0.5 * ph), 0.0) / R * 0.7;
			if (back > INSTANCE_CUSTOM.w) w = 0.0;
			if (e == 0) { cell = j1 > 0.0 ? 0.0 : 1.0; turn = ahead + PI + j1 * 0.9; sz = vec2(0.62, 0.80) * w; o.y += 0.5 * ph; if (mod(i, 3.0) < 0.5) { cell = 2.0; sz = vec2(0.24, 0.32) * w; line = 0.07; } }
			else if (e == 1) { bool mist = mod(i, 2.0) < 0.5; cell = mist ? 6.0 : 5.0; turn = mist ? 0.0 : j2 * 12.0 + ph * 4.0; sz = mist ? vec2(0.62, 0.52) * (0.4 + 0.9 * ph) : vec2(0.36) * w; burn = mist ? smoothstep(0.3, 1.0, ph) : 0.0; if (w <= 0.0) sz = vec2(0.0); line = 0.06; }
			else if (e == 2) { cell = 11.0; pen = vec3(0.20, 0.10, 0.62); float j = calm ? j1 : h(s2 + floor(t * 18.0)) - 0.5; turn = ahead + j * 3.0; sz = vec2(0.62, 0.72) * (0.35 + 0.65 * w) * step(0.001, w); burn = 0.7 * ph; line = 0.055; }
			else if (e == 3) { bool dust = mod(i, 2.0) < 0.5; cell = dust ? 14.0 : 13.0; turn = dust ? 0.0 : j2 * 9.0 + ph * 5.0; sz = dust ? vec2(0.62, 0.52) * (0.5 + 0.8 * ph) * step(0.001, w) : vec2(0.32) * w; burn = dust ? smoothstep(0.25, 1.0, ph) : 0.0; o.y -= dust ? 0.0 : 1.6 * ph * ph; if (dust) { c0 = vec3(0.72, 0.58, 0.40); c1 = vec3(0.93, 0.84, 0.66); } line = 0.07; }
			else if (e == 4) { cell = mod(i, 3.0) < 0.5 ? 17.0 : 18.0; turn = j2 * 9.0 - ph * 5.0; sz = vec2(cell < 17.5 ? 0.75 : 0.60) * w; if (cell > 17.5) { c0 = vec3(0.70, 0.27, 0.92); c1 = vec3(0.29, 0.10, 0.42); } pen = vec3(0.10, 0.03, 0.17); }
			else if (e == 5) { cell = 22.0; turn = 0.0; sz = vec2(0.66) * w * (0.6 + 0.8 * h(s2)); line = 0.04; pen = vec3(0.45, 0.25, 0.04); }
			else { cell = mod(i, 2.0) < 0.5 ? 24.0 : 25.0; turn = ph * 4.0 + j2 * 6.0; sz = vec2(0.42) * w; line = 0.06; }
		}
	}
	if (i > n - 0.5) sz = vec2(0.0);
	gone = vec2(0.5 + 0.5 * burn, line);
	vec2 p = (UV - 0.5) * 2.0; p.y = -p.y; p *= sz * 1.06;
	float c_ = cos(turn); float s_ = sin(turn);
	vec3 V = (VIEW_MATRIX * vec4(at + o * R, 1.0)).xyz + vec3((flat_ + vec2(p.x * c_ + p.y * s_, -p.x * s_ + p.y * c_)) * R, 0.0);
	VERTEX = V * (1.0 - NEAR / max(4.0, length(V))); NORMAL = vec3(0.0, 0.0, 1.0);
	UV = (vec2(mod(cell, 8.0), floor(cell / 8.0)) + mix(vec2(0.02), vec2(0.98), UV)) / vec2(8.0, 4.0);
}

void fragment() {
	vec3 d = texture(pieces, UV).rgb; float aa = fwidth(d.r) * 0.75 + 0.004;
	float a = smoothstep(gone.x - aa, gone.x + aa, d.r);
	if (a < 0.02) discard;
	float in_ = gone.x + max(gone.y, min(0.17, aa * 1.5));      // from far off its line stays a pixel wide
	vec3 c = mix(pen, c0, smoothstep(in_ - aa, in_ + aa, d.r));
	c = mix(c, c1, smoothstep(0.5 - aa, 0.5 + aa, d.g) * step(in_ - aa, d.r));
	c = mix(c, c2, smoothstep(0.5 - aa, 0.5 + aa, d.b) * step(in_ - aa, d.r));
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB); ALPHA = a;
}
