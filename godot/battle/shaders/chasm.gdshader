// The chasm of a split lane (battle_field.gd set_chasm): a flat strip on the ground that looks as deep as `deep`, because each
// point is looked for along the eye's way down between two ragged walls. It stands still.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec2 size = vec2(40.0, 1.0);     // half its length, and half the width where nobody walks
uniform float seed = 0.0;
uniform float deep = 3.2;
uniform vec3 rock : source_color = vec3(0.45, 0.40, 0.34);      // the walls near the top
uniform vec3 dark : source_color = vec3(0.05, 0.04, 0.05);      // and far down
uniform vec3 ember : source_color = vec3(1.0, 0.36, 0.10);      // the light from below
uniform float glow = 0.5;
uniform vec3 ink : source_color = vec3(0.09, 0.08, 0.10);       // the line round its edge
uniform float line = 0.05;
uniform vec4 far_col : source_color = vec4(0.0);                // whose strip lies beyond it, and on this side of it (a: 0 for nobody's)
uniform vec4 near_col : source_color = vec4(0.0);

varying vec3 wp;
varying vec2 at;

void vertex() {
	at = VERTEX.xz;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float n1(vec2 p) { return textureLod(noise, p, 0.0).r; }

// how far the edge on this side (-1 or 1) is from the middle at x
float edge(float x, float side) {
	float a = n1(vec2(x * 0.034 + seed, 0.21 + side * 0.17)) - 0.5;
	float b = n1(vec2(x * 0.150 + seed * 1.7, 0.63 + side * 0.11)) - 0.5;
	float w = size.y * (0.92 + 1.1 * a + 0.75 * b);
	float ends = smoothstep(0.0, 5.0, size.x - abs(x) + 2.0 * b);
	return clamp(w, size.y * 0.45, size.y * 1.12) * ends - 0.02 * (1.0 - ends);
}

void fragment() {
	bool flat_ = PROJECTION_MATRIX[3][3] > 0.5;      // the minimap's camera, straight above
	vec3 ray = flat_ ? vec3(0.0, -1.0, 0.0) : normalize(wp - CAMERA_POSITION_WORLD);
	ray /= max(0.15, -ray.y);
	float side = at.y < 0.0 ? -1.0 : 1.0;
	float out_ = abs(at.y) - edge(at.x, side);       // metres outside its edge
	float soft = fwidth(at.y) + 0.005;
	vec3 c;
	float a;
	if (out_ < 0.0) {
		float y = 0.0;
		float hit = -1.0;
		float by = 1.0;
		vec2 p = at;
		for (int i = 0; i < 14; i++) {
			float ny = y + deep / 14.0;
			vec2 q = at + ray.xz * ny;
			float s = q.y < 0.0 ? -1.0 : 1.0;
			if (abs(q.y) > edge(q.x, s) * (1.0 - 0.35 * ny / deep)) {
				vec2 m = at + ray.xz * (y + ny) * 0.5;
				if (abs(m.y) > edge(m.x, s) * (1.0 - 0.35 * (y + ny) * 0.5 / deep)) ny = (y + ny) * 0.5;
				hit = ny; by = s; p = at + ray.xz * ny;
				break;
			}
			y = ny;
		}
		if (hit >= 0.0) {
			float k = hit / deep;
			// layers of rock, tilted a little, and blocks between them
			float lay = n1(vec2(p.x * 0.018 + seed, hit * 0.21 + p.x * 0.011));
			float block = n1(vec2(p.x * 0.31, hit * 0.13 + by * 0.4));
			float lit = 0.72 + 0.5 * step(0.5, lay) - 0.35 * step(0.56, block);
			c = mix(rock * lit * (by < 0.0 ? 1.0 : 0.55), dark, smoothstep(0.04, 0.46, k));
			c += ember * glow * smoothstep(0.3, 1.0, k) * 0.7;
		} else {
			vec2 q = at + ray.xz * deep;
			float v = n1(q * 0.12 + seed);
			c = dark + ember * glow * (0.35 + 1.2 * smoothstep(0.42, 0.75, v));
		}
		c = mix(ink, c, smoothstep(-line - soft, -line - soft * 3.0, out_));
		a = 1.0;
	} else {
		// its lip: the ink line, a broken edge in shade, short cracks, and the colour of whoever holds this strip
		float n = n1(vec2(at.x * 0.23 + seed, at.y * 0.4));
		float lip = smoothstep(0.42 + 0.5 * n, 0.0, out_);
		float crack = smoothstep(0.022, 0.006, abs(n1(at * vec2(0.13, 0.05) + seed) - 0.5)) * smoothstep(1.0, 0.1, out_);
		c = mix(rock * 0.62, ink, crack);
		a = max(lip * 0.55, crack * 0.8);
		vec4 own = side < 0.0 ? far_col : near_col;
		float band = smoothstep(soft, -soft, abs(out_ - 0.42) - 0.10) * own.a * smoothstep(0.30, 0.42, n1(at * 0.37 + 0.2)) * smoothstep(1.0, 4.0, size.x - abs(at.x));
		c = mix(c, own.rgb, band);
		a = max(a, band * 0.92);
		float l = smoothstep(line + soft, line, out_);
		c = mix(c, ink, l);
		a = max(a, l);
		a *= smoothstep(0.0, 1.2, size.x - abs(at.x));
	}
	if (flat_) { c = mix(dark, c, step(0.0, out_) * 0.5); a = step(out_, 0.25); }      // on the minimap a plain dark cut
	ALBEDO = c;
	ALPHA = a;
}
