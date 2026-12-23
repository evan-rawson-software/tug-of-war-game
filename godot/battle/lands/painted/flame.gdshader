// a painted flame: three flat colours, cream at its heart. calm: it stands still
shader_type spatial;
render_mode unshaded;
uniform float wind = 1.0;
varying vec3 q; varying vec3 vn;
void vertex() { q = VERTEX; VERTEX.x += sin(TIME * 7.0 + VERTEX.y * 5.0) * 0.07 * VERTEX.y * wind; vn = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	float t = q.y / 1.3 + (1.0 - clamp(vn.z, 0.0, 1.0)) * 0.75;
	vec3 c = mix(vec3(1.0, 0.80, 0.36), vec3(1.0, 0.42, 0.07), smoothstep(0.35, 0.50, t)); ALBEDO = mix(c, vec3(0.62, 0.10, 0.03), smoothstep(0.80, 0.98, t));
}
