// The Scorched Ground battle twist: charred earth with embers glowing in its cracks, ragged at its edges. It stands still.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled, depth_draw_never;

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	float big = texture(noise, at * 0.06).r;
	float a = texture(noise, at * 0.11 + vec2(0.31, 0.7)).r;
	float b = texture(noise, at * 0.19 + vec2(0.63, 0.2)).r;
	vec2 q = min(UV, 1.0 - UV);
	float rim = smoothstep(0.0, 0.16, q.x + (big - 0.5) * 0.14) * smoothstep(0.0, 0.10, q.y + (a - 0.5) * 0.08);
	float crack = max(smoothstep(0.030, 0.0, abs(a - 0.5)), smoothstep(0.022, 0.0, abs(b - 0.47)));
	ALBEDO = mix(vec3(0.05, 0.035, 0.03), vec3(0.11, 0.07, 0.05), big);
	EMISSION = vec3(1.0, 0.28, 0.05) * crack * rim * (0.5 + 1.1 * big);
	ALPHA = rim * 0.86;
}
