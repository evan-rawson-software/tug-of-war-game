// The motes round a powerful unit, cut from paper in its element's shape: tongues of fire, splinters of ice, bolts, chips of stone, hooks of
// shadow, rays, prisms; each with an ink edge. The same numbers go in as into look_motes.gdshader.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform float motion = 1.0;
varying flat vec4 col;
varying flat float shape;
varying flat float turn;

float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }

void vertex() {
	float i = UV2.x; float sd = INSTANCE_CUSTOM.x * 57.0 + i * 3.7; float e = INSTANCE_CUSTOM.y; shape = floor(e + 0.5);
	float sp = e < 0.5 ? 0.75 : (e < 1.5 ? 0.38 : (e < 2.5 ? 0.6 : (e < 3.5 ? 0.3 : (e < 4.5 ? 0.42 : (e < 5.5 ? 0.32 : 0.12)))));
	float t = floor(TIME * mix(0.12, 1.0, motion) * 12.0) / 12.0;
	float k = fract(t * sp * (0.8 + 0.4 * h(sd)) + h(sd + 1.0));
	float an = h(sd + 2.0) * TAU; float r = 0.45 + 0.55 * h(sd + 3.0); float y = k; float size = 0.060 + 0.038 * h(sd + 4.0);
	size *= smoothstep(0.0, 0.15, k) * smoothstep(1.0, 0.7, k); turn = 0.0;
	if (e < 0.5) { r *= 1.0 - 0.45 * k; an += sin(k * 6.0 + sd) * 0.4; size *= 1.3; }
	else if (e < 1.5) { y = 1.0 - k; an += k * 0.9; turn = h(sd + 6.0) * 6.28 + t; }
	else if (e < 2.5) { an += t * (0.8 + h(sd)); y = 0.25 + 0.6 * h(sd + 5.0); r = 0.9; turn = h(sd + 6.0) * 3.0; size *= 1.3; }
	else if (e < 3.5) { an += t * 0.7; y = 0.1 + 0.28 * h(sd + 5.0) + 0.05 * sin(t + sd); r = 0.95; turn = h(sd + 6.0) * 6.28 + t * 0.5; }
	else if (e < 4.5) { an += k * 4.0; r = 0.95 - 0.5 * k; turn = k * 5.0 + sd; size *= 1.2; }
	else if (e < 5.5) { an += k * 0.6; size *= 1.1; }
	else { an = TAU * (i / max(1.0, INSTANCE_CUSTOM.z) + INSTANCE_CUSTOM.x) + t * 0.35; r = 0.95; y = 0.2 + 0.75 * h(sd + 5.0) + 0.04 * sin(t * 0.8 + sd); size *= 1.3; }
	vec3 w = (MODEL_MATRIX * vec4(cos(an) * r, y, sin(an) * r, 1.0)).xyz;
	if (i + 0.5 > INSTANCE_CUSTOM.z) size = 0.0;
	size *= smoothstep(0.0, 0.5, INSTANCE_CUSTOM.w);
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz + vec3((UV - 0.5) * 2.0 * size * length(MODEL_MATRIX[1].xyz), 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0); col = vec4(COLOR.rgb, 1.0);
}

float seg(vec2 p, vec2 a, vec2 b, float w0, float w1) { vec2 q = b - a; float t = clamp(dot(p - a, q) / dot(q, q), 0.0, 1.0); return length(p - a - q * t) - mix(w0, w1, t); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float c_ = cos(turn); float s_ = sin(turn); p = mat2(vec2(c_, s_), vec2(-s_, c_)) * p;
	float d; vec3 hot = mix(col.rgb, vec3(1.0), 0.75); vec3 c;
	if (shape < 0.5) { vec2 q = vec2(p.x - 0.18 * sin(p.y * 3.2), p.y); float w = 0.40 * sqrt(clamp(1.0 - abs(q.y + 0.25) / (q.y > -0.25 ? 1.15 : 0.6), 0.0, 1.0)); d = abs(q.x) - w; c = d < -0.20 ? hot : d < -0.09 ? vec3(1.0, 0.74, 0.16) : col.rgb; }
	else if (shape < 1.5) { d = abs(p.x) * 2.6 + abs(p.y) - 0.82; d *= 0.45; c = p.x < 0.0 ? hot : col.rgb; }
	else if (shape < 2.5) { d = min(seg(p, vec2(0.25, 0.85), vec2(-0.22, 0.05), 0.04, 0.12), min(seg(p, vec2(-0.22, 0.05), vec2(0.20, -0.02), 0.12, 0.10), seg(p, vec2(0.20, -0.02), vec2(-0.2, -0.85), 0.11, 0.02))); c = d < -0.05 ? hot : col.rgb; }
	else if (shape < 3.5) { d = max(max(abs(p.x) - 0.52, abs(p.y) - 0.42), abs(p.x + p.y * 0.7) - 0.58); c = p.y + p.x * 0.4 > 0.05 ? mix(col.rgb, vec3(1.0), 0.2) : col.rgb * 0.62; }
	else if (shape < 4.5) { float r = length(p - vec2(0.0, -0.1)); float a = atan(p.y + 0.1, p.x); d = abs(r - 0.5) - 0.17 * clamp((a + 2.6) / 3.6, 0.0, 1.0); if (a < -2.6 || a > 2.4) d = 0.5; c = INK; }
	else if (shape < 5.5) { d = (abs(p.x) * 4.0 + abs(p.y) - 0.9) * 0.3; c = p.x < 0.0 ? hot : vec3(1.0, 0.80, 0.30); }
	else { d = (abs(p.x) * 1.9 + abs(p.y) - 0.82) * 0.5; c = p.x < -0.08 ? vec3(1.0) : p.y > 0.1 ? col.rgb : vec3(1.0, 0.50, 0.78); }
	if (d > 0.09) discard;
	if (d > 0.0) c = shape > 3.5 && shape < 4.5 ? col.rgb : INK;
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
}
