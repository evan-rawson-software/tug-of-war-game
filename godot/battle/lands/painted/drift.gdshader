// leaves and motes that drift by; the copy's custom: its colour, and a where in its fall it is. wind 0 (Calm effects): they lie on the air
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform float wind = 1.0;
varying vec3 col; varying vec2 u;
vec3 lin(vec3 c) { return mix(pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045))); }
void vertex() {
	float t = TIME * step(0.5, wind);
	float k = fract(INSTANCE_CUSTOM.a + t * 0.055); float w = INSTANCE_CUSTOM.a * 40.0; u = UV * 2.0 - 1.0;
	float a = sin(t * 1.7 + w) * 1.1; float b = t * 0.9 + w;
	vec3 p = VERTEX; p = vec3(p.x * cos(b) , p.x * sin(b) * 0.4 + p.y * sin(a), p.y * cos(a) + p.x * sin(b) * 0.6);
	vec3 o = vec3((k - 0.5) * 6.0 + sin(t * 0.8 + w) * 0.5, (1.0 - k) * 4.2, sin(t * 0.6 + w * 2.0) * 0.5);
	float grow = smoothstep(0.0, 0.08, k) * smoothstep(1.0, 0.94, k);
	VERTEX = p * grow + o / length(MODEL_MATRIX[0].xyz); col = lin(INSTANCE_CUSTOM.rgb);
}
void fragment() { if (abs(u.y) > (1.0 - u.x * u.x) * 0.95) discard; ALBEDO = col * (u.y > 0.0 ? 1.05 : 0.72); }
