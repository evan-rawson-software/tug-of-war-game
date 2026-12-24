// The sky the wet ground mirrors (never seen itself): broken overcast, and a low cold sun behind thin cloud in the far left.
shader_type sky;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float power = 1.0;
void sky() {
	vec3 d = EYEDIR; float up = max(d.y, 0.0);
	vec2 q = d.xz / (up + 0.22);
	float c = texture(noise, q * 0.16).r * 0.6 + texture(noise, q * 0.42 + vec2(0.3)).g * 0.4;
	float k = smoothstep(0.34, 0.66, c);
	vec3 col = mix(vec3(0.20, 0.25, 0.31), vec3(0.74, 0.80, 0.86), k);
	float s = max(dot(normalize(vec3(-0.66, 0.60, -0.52)), d), 0.0);
	col += vec3(1.0, 0.78, 0.50) * (pow(s, 5.0) * 0.42 + pow(s, 40.0) * 1.1) * (0.35 + 0.65 * k);
	col = mix(vec3(0.10, 0.10, 0.095), col, smoothstep(-0.05, 0.12, d.y));
	COLOR = col * power;
}
