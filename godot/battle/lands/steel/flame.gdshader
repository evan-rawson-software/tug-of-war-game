// the braziers' fire
shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never, shadows_disabled;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float still = 0.0;
void fragment() {
	float n = texture(noise, vec2(UV.x * 0.4, UV.y * 0.35 + TIME * 0.5 * (1.0 - 0.9 * still))).b;
	float k = smoothstep(0.25, 0.9, UV.y + (n - 0.5) * 0.8);
	ALBEDO = mix(vec3(0.9, 0.18, 0.02), vec3(1.8, 0.95, 0.35), k); ALPHA = smoothstep(0.05, 0.4, UV.y + (n - 0.5) * 0.9);
}
