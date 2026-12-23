// The motes round a powerful unit, one small mesh of quads per unit moved entirely here, so a crowd of them is one draw
// call and no script time. INSTANCE_CUSTOM: x seed, y element (0..6), z how many, w strength. UV2.x: the quad's number.
// Fire rises and flickers out, frost sinks, storm darts round the body, earth circles low, shadow coils up, light drifts,
// aether is small four-point stars that circle slowly.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, depth_draw_never, blend_add, shadows_disabled;
uniform float motion = 1.0;
varying flat vec4 col;
varying flat float shape;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
#define see(a) (OUTPUT_IS_SRGB ? (a) : pow(max(a, 0.0), 1.45)) // a see-through layer reads stronger when blended in linear light

float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }

void vertex() {
	float i = UV2.x; float sd = INSTANCE_CUSTOM.x * 57.0 + i * 3.7;
	float e = INSTANCE_CUSTOM.y;
	float sp = e < 0.5 ? 0.75 : (e < 1.5 ? 0.38 : (e < 2.5 ? 0.6 : (e < 3.5 ? 0.3 : (e < 4.5 ? 0.42 : (e < 5.5 ? 0.32 : 0.12)))));
	float t = TIME * mix(e > 5.5 ? 0.0 : 0.12, 1.0, motion); // Aether's hold quite still with Calm effects
	float k = fract(t * sp * (0.8 + 0.4 * h(sd)) + h(sd + 1.0));
	float an = h(sd + 2.0) * TAU; float r = 0.35 + 0.6 * h(sd + 3.0); float y = k; float size = 0.05 + 0.05 * h(sd + 4.0);
	float al = smoothstep(0.0, 0.15, k) * smoothstep(1.0, 0.55, k);
	shape = 0.0;
	if (e < 0.5) { r *= 1.0 - 0.45 * k; an += sin(k * 6.0 + sd) * 0.4; size *= 1.5 * (1.0 - 0.6 * k); }
	else if (e < 1.5) { y = 1.0 - k; an += k * 0.9; shape = 1.0; size *= 1.15; }
	else if (e < 2.5) { an += t * (1.6 + h(sd)) ; y = 0.25 + 0.6 * h(sd + 5.0) + 0.08 * sin(t * 3.0 + sd); r = 0.85; al = 0.55 + 0.45 * sin(k * 6.283); shape = 1.0; }
	else if (e < 3.5) { an += t * 0.7; y = 0.1 + 0.28 * h(sd + 5.0) + 0.05 * sin(t + sd); r = 0.95; al = 0.9; shape = 2.0; size *= 1.25; }
	else if (e < 4.5) { an += k * 4.0; r = 0.95 - 0.6 * k; size *= 1.05; }
	else if (e > 5.5) { an = TAU * (i / max(1.0, INSTANCE_CUSTOM.z) + INSTANCE_CUSTOM.x) + t * 0.35; r = 0.95 + 0.12 * h(sd + 3.0); y = 0.2 + 0.75 * h(sd + 5.0) + 0.04 * sin(t * 0.8 + sd); al = 0.95; shape = 3.0; size *= 1.55; }
	else { an += k * 0.6; size *= 0.85 + 0.2 * sin(k * 12.0); }
	vec3 o = vec3(cos(an) * r, y, sin(an) * r);
	vec3 w = (MODEL_MATRIX * vec4(o, 1.0)).xyz;
	if (i + 0.5 > INSTANCE_CUSTOM.z) { size = 0.0; al = 0.0; }
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz + vec3((UV - 0.5) * 2.0 * size * length(MODEL_MATRIX[1].xyz), 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
	col = vec4(lin(COLOR.rgb), al * INSTANCE_CUSTOM.w);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float d = shape < 0.5 ? length(p) : abs(p.x) * 1.35 + abs(p.y);
	if (shape > 2.5) { vec2 q = abs(p); d = (q.x + q.y + 7.0 * q.x * q.y); }
	float a = see(smoothstep(1.0, 0.0, d)); float core = smoothstep(0.45, 0.1, d);
	ALBEDO = (col.rgb * (a * a + core * 0.6) + lin(vec3(core * 0.45))) * see(col.a);
	ALPHA = 1.0;
}
