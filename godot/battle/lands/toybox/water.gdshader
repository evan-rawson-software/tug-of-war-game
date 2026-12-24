// The pond: a pool of tinted resin, darker in the middle, glossy, with slow rings.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D detail : filter_linear_mipmap, repeat_enable;
uniform vec3 mid;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float k = clamp(length(UV), 0.0, 1.0);
	float a = texture(detail, wp.xz * 0.045 + TIME * vec2(0.006, 0.004)).b;
	float b = texture(detail, wp.xz * 0.06 - TIME * vec2(0.005, 0.007) + 0.4).b;
	vec3 c = mix(vec3(0.022, 0.125, 0.145), vec3(0.13, 0.35, 0.33), smoothstep(0.35, 1.0, k + (a - 0.5) * 0.35));
	float line = smoothstep(0.035, 0.0, abs(a + b - 1.02)) * smoothstep(0.2, 0.9, k);
	c = mix(c, vec3(0.45, 0.68, 0.63), line * 0.35);
	vec3 n = normalize(vec3((a - 0.5) * 0.10, 1.0, (b - 0.5) * 0.10));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	// the studio window, mirrored in the resin
	vec3 v = normalize(wp - CAMERA_POSITION_WORLD); vec3 m = reflect(v, normalize(vec3((a - 0.5) * 0.014, 1.0, (b - 0.5) * 0.014)));
	vec3 m0 = mid - CAMERA_POSITION_WORLD; m0.y = -m0.y;
	vec2 q = m.xz / m.y - m0.xz / m0.y - vec2(-0.028, 0.022); q = mat2(vec2(0.97, 0.24), vec2(-0.24, 0.97)) * q; q = abs(q);
	float win = smoothstep(0.075, 0.062, q.x) * smoothstep(0.050, 0.038, q.y) * smoothstep(0.003, 0.007, q.x) * smoothstep(0.003, 0.007, q.y);
	EMISSION = vec3(0.80, 0.90, 0.92) * win * 0.20;
	ALBEDO = OUTPUT_IS_SRGB ? pow(c, vec3(0.4545)) : c; ROUGHNESS = 0.08; SPECULAR = 0.55;
}
