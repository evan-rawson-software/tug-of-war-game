// Drifting motes: small diamonds of light that rise, wander and fade.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
uniform float calm = 0.0;
varying float k;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float r = fract(o.x * 3.71 + o.z * 1.93); float t = TIME * (1.0 - calm);
	float u = fract(t * (0.03 + 0.03 * r) + r);
	o += vec3(sin(t * 0.4 + r * 40.0) * 0.7, (u - 0.5) * 9.0, cos(t * 0.33 + r * 23.0) * 0.7);
	k = smoothstep(0.0, 0.2, u) * (1.0 - smoothstep(0.6, 1.0, u)) * (0.6 + 0.4 * sin(t * 1.7 + r * 60.0));
	float s = length(MODEL_MATRIX[0].xyz);
	POSITION = PROJECTION_MATRIX * (VIEW_MATRIX * vec4(o, 1.0) + vec4(VERTEX.xy * s, 0.0, 0.0));
}
void fragment() {
	vec2 q = abs(UV - 0.5) * 2.0;
	float d = q.x + q.y;
	ALBEDO = clamp(COLOR.rgb * COLOR.rgb * k * (1.0 - smoothstep(0.2, 0.55, d) + 0.25 * (1.0 - smoothstep(0.2, 1.0, d))), 0.0, 0.8);
}
