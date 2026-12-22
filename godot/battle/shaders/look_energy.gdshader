// Power on a unit (unit_looks.gd): a skin of light over its weapon (COLOR.r 0) and shards of its element on its shoulders
// and back (COLOR.r 1). UV.x runs from base to tip, COLOR.a how solid, COLOR.g * 8 the power stage it needs to show.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, blend_premul_alpha, shadows_disabled;

uniform float flow = 0.6;
uniform float motion = 1.0;
uniform float faint = 0.0; // 0..1: the shards fade among a crowd
uniform float dusk = 0.0;  // Shadow: dark hearts and bright edges
uniform vec3 elem_col : source_color = vec3(1.0);
uniform vec4 look = vec4(0.0, 1.0, 0.0, 0.0); // x: stage, y: strength, z: dissolve, w: tier
varying vec4 c;

#define see(a) (OUTPUT_IS_SRGB ? (a) : pow(max(a, 0.0), 1.45)) // a see-through layer reads stronger when blended in linear light

float h21(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	c = COLOR;
	if (look.x + 0.1 < COLOR.g * 8.0) VERTEX = vec3(0.0);
}

void fragment() {
	float fr = 1.0 - clamp(dot(normalize(NORMAL), VIEW), 0.0, 1.0);
	float nz = vn(vec2(UV.x * 5.0 - TIME * flow * motion, UV.y * 6.0));
	float s = clamp(look.y, 0.0, 1.0) * (1.0 - look.z);
	vec3 hot = mix(elem_col, vec3(1.0), 0.65);
	if (c.r < 0.5) {
		float k = c.a * (0.5 + 0.15 * look.x) * (0.45 + 0.75 * nz + 0.5 * fr) * s; k = see(k);
		ALBEDO = mix(elem_col, hot, nz * 0.6) * k;
		ALPHA = k * 0.55;
	} else {
		float edge = smoothstep(0.35, 0.9, fr);
		vec3 body = mix(elem_col * 0.75, elem_col * 1.15, nz);
		body = mix(body, hot, max(edge * 0.7, smoothstep(0.55, 1.0, UV.x) * 0.8));
		body = mix(body, mix(elem_col * 0.16, elem_col * 1.3, max(edge, UV.x * UV.x)), dusk);
		float a = c.a * s * mix(1.0, 0.75, UV.x) * (1.0 - faint * 0.88); a = see(a);
		ALBEDO = body * a;
		ALPHA = a * 0.85;
	}
}
