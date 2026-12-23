// a shaft of sun through the crowns
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform sampler2D brush : filter_linear_mipmap, repeat_enable;
uniform float wind = 1.0;
void fragment() {
	float s = texture(brush, vec2(UV.y * 0.05 + TIME * 0.004 * step(0.5, wind), UV.x * 0.55), 2.0).r;
	float a = smoothstep(0.0, 0.32, UV.x) * smoothstep(1.0, 0.68, UV.x) * smoothstep(0.0, 0.16, UV.y) * smoothstep(1.0, 0.35, UV.y);
	ALBEDO = vec3(1.0, 0.80, 0.48) * a * mix(0.5, 1.2, s) * 0.17;
}
