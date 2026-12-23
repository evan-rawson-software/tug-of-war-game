// low mist in the hollows and before the wood: UV the ground's x, z; UV2.x how much can lie here
shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 tint : source_color = vec3(0.60, 0.66, 0.71);
uniform float thick = 1.0;
uniform float still = 0.0;
void fragment() {
	vec2 p = UV; float t = TIME * (1.0 - still);
	float n = texture(noise, p * vec2(0.018, 0.045) + vec2(t * 0.004, t * 0.001)).g * 0.6 + texture(noise, p * vec2(0.045, 0.095) + vec2(t * 0.009, 0.0)).r * 0.4;
	ALBEDO = tint; ALPHA = clamp(UV2.x * smoothstep(0.26, 0.80, n) * thick, 0.0, 0.8);
}
