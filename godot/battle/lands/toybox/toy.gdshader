// Every toy of the Toy Box: plastic, lacquered and bare wood, felt, plywood edges, brass. One material, so the whole set
// is a few draw calls. COLOR: the paint. UV: x the material, y the height of the ground below. UV2: wood grain, in world units.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2D detail : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 side_a = vec3(0.985, 1.0, 1.015);   // the whole field leans a little cool on your side,
uniform vec3 side_b = vec3(1.035, 1.0, 0.955);   // a little warm on the enemy's
uniform vec2 lane = vec2(0.0, 26.75);           // the lane's middle in the world and half its length
uniform float sway = 1.0;                        // Calm effects: 0
varying vec3 wp;
varying vec3 wn;
varying float ao;
varying flat float kind;

vec3 lin(vec3 c) { c = max(c, vec3(0.0)); return pow(c, vec3(2.2)); }
float h1(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
vec2 sm(float a, float b, float k) { float h = clamp(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return vec2(mix(b, a, h) - k * h * (1.0 - h), h); }
// signed distance to one side of a jigsaw tile: a line with a round tab going out of the tile or a bite into it
float side(float d, float d2, bool tab, float k) { return tab ? sm(d, d2, k).x : -sm(-d, d2, k).x; }
float jig(vec2 p, float rad) {   // 0 on the seams, less inside a tile (tile size 1)
	vec2 c = floor(p); float f = 1.0;
	for (int it = 0; it < 2; it++) {
		vec2 q = p - c;
		bool r = h1(c) > 0.5; bool l = h1(c - vec2(1, 0)) <= 0.5; bool b = h1(c + 7.3) > 0.5; bool t = h1(c + 7.3 - vec2(0, 1)) <= 0.5;
		float o = rad * 0.62; float k = rad * 0.45;
		float fr = side(q.x - 1.0, length(q - vec2(1.0 + (r ? o : -o), 0.5)) - rad, r, k);
		float fl = side(-q.x, length(q - vec2(l ? -o : o, 0.5)) - rad, l, k);
		float fb = side(q.y - 1.0, length(q - vec2(0.5, 1.0 + (b ? o : -o))) - rad, b, k);
		float ft = side(-q.y, length(q - vec2(0.5, t ? -o : o)) - rad, t, k);
		f = max(max(fr, fl), max(fb, ft));
		if (f <= 0.0) break;
		c += f == fr ? vec2(1, 0) : (f == fl ? vec2(-1, 0) : (f == fb ? vec2(0, 1) : vec2(0, -1)));
	}
	return f;
}

void vertex() {
	kind = UV.x;
	if (kind > 5.5 && kind < 6.5) VERTEX.xz += 0.07 * sway * VERTEX.y * vec2(sin(TIME * 7.0 + VERTEX.y * 3.0), cos(TIME * 6.0 + VERTEX.y * 2.5)) * step(0.3, VERTEX.y - UV.y);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	ao = VERTEX.y - UV.y;
}

void fragment() {
	vec3 c = OUTPUT_IS_SRGB ? COLOR.rgb : lin(COLOR.rgb);      // Compatibility works in sRGB
	vec4 big = texture(detail, wp.xz * 0.035 + wp.y * 0.05);
	float foot = mix(0.66, 1.0, smoothstep(-0.05, 0.75, ao));
	float rough = 0.34; float spec = 0.5;
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	if (kind < 0.5) {                      // moulded plastic: soft sheen, faintly uneven
		rough = 0.13 + 0.12 * big.b; spec = 0.6;
	} else if (kind < 1.5) {               // lacquered wood: grain just showing
		float g = texture(detail, UV2 * vec2(0.09, 0.42)).r;
		c *= mix(0.90, 1.05, smoothstep(0.1, 0.7, g));
		rough = 0.42 + 0.14 * g; spec = 0.45;
	} else if (kind < 2.5) {               // bare wood
		float g = texture(detail, UV2 * vec2(0.075, 0.36)).r;
		c *= mix(vec3(0.70, 0.62, 0.55), vec3(1.08), smoothstep(0.05, 0.75, g));
		rough = 0.58; spec = 0.35;
	} else if (kind < 3.5 || kind > 6.5) { // felt and flock: matt, fibres, a pale bloom where it curves away
		float f = texture(detail, wp.xz * 0.42 + wp.y * 0.3).g;
		float f2 = texture(detail, wp.xz * 0.11).b;
		c *= 0.78 + 0.30 * f + 0.14 * f2;
		if (kind > 6.5) {
			c *= 0.93 + 0.14 * big.b;
			float pix = fwidth(wp.x) + fwidth(wp.z);
			if (wn.y > 0.98) {
				float d = -jig(wp.xz / 11.0 + 0.27, 0.148) * 11.0;
				c *= 1.0 - 0.38 * smoothstep(0.11 + pix * 0.6, 0.02, d);
				c *= 1.0 + 0.09 * smoothstep(0.10, 0.18, d) * smoothstep(0.42, 0.18, d);
			}
		}
		c += vec3(0.75, 0.85, 0.75) * c * fres * 0.9;
		rough = 1.0; spec = 0.12;
	} else if (kind < 4.5) {               // plywood edge: thin layers, light and dark by turns
		float y = wp.y * 5.2;
		float l = fract(y); float band = smoothstep(0.42, 0.5, l) * smoothstep(1.0, 0.92, l);
		float g = texture(detail, vec2(wp.x + wp.z, wp.y * 3.0) * vec2(0.3, 0.35)).r;
		c *= mix(1.0, 0.70, band) * mix(0.86, 1.06, g);
		rough = 0.62; spec = 0.3;
	} else if (kind < 5.5) {
		METALLIC = 0.75; rough = 0.34;
	} else {
		EMISSION = c * 0.85; rough = 0.25;
	}
	c *= mix(side_a, side_b, smoothstep(-lane.y, lane.y, wp.x - lane.x));
	ALBEDO = c * foot;
	AO = foot; AO_LIGHT_AFFECT = 0.0;
	ROUGHNESS = rough; SPECULAR = spec;
}
