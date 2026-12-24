// The photo studio, seen only in reflections: a pale room, one big soft box upper left, a strip on the right, the warm table below.
shader_type sky;
float softbox(vec3 d, vec3 c, vec2 half_size, float edge) {
	vec3 f = normalize(c); vec3 r = normalize(cross(vec3(0, 1, 0), f)); vec3 u = cross(f, r);
	float k = dot(d, f); if (k <= 0.0) return 0.0;
	vec2 q = abs(vec2(dot(d, r), dot(d, u)) / k) - half_size;
	return smoothstep(edge, -edge, max(q.x, q.y));
}
void sky() {
	vec3 d = EYEDIR;
	vec3 c = mix(vec3(0.42, 0.39, 0.36), vec3(0.74, 0.74, 0.75), smoothstep(-0.05, 0.6, d.y));
	c = mix(c, vec3(0.20, 0.145, 0.10), smoothstep(0.02, -0.15, d.y));
	c += vec3(1.0, 0.97, 0.92) * 4.4 * softbox(d, vec3(-0.58, 0.80, 0.02), vec2(0.40, 0.30), 0.13);
	c += vec3(0.92, 0.96, 1.0) * 1.5 * softbox(d, vec3(0.9, 0.45, -0.35), vec2(0.16, 0.7), 0.07);
	COLOR = c;
}
