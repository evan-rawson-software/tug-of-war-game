// Scorched Ground: the same paving burnt black, heat still in its joints and cracks, breaking up raggedly at its edges
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
uniform sampler2D cobble : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec2 half_size = vec2(5.0, 7.0);
uniform float still = 0.0;
varying vec2 p;
void vertex() { p = VERTEX.xz; }        // the lane's own frame, as in land.gdshader
void fragment() {
	vec2 pw = p + vec2(0.42 * sin(p.y * 0.34 + 1.0) + 0.30 * sin(p.y * 0.17 + p.x * 0.11), 0.38 * sin(p.x * 0.21) + 0.16 * sin(p.x * 0.53 + 2.0));
	float h = texture(cobble, pw / 12.8).b;
	vec4 n1 = texture(noise, p / 13.0), n2 = texture(noise, p / 4.3);
	vec2 q = half_size - abs(p) + (vec2(n1.g, n1.r) - 0.5) * 2.6 + (n2.g - 0.5) * 1.2;
	float rim = smoothstep(0.0, 0.9, q.x) * smoothstep(0.0, 0.6, q.y);
	float joint = smoothstep(0.42, 0.16, h);
	float crack = smoothstep(0.024, 0.0, abs(n2.g - 0.5)) + smoothstep(0.018, 0.0, abs(n1.b - 0.47));
	float beat = 0.80 + 0.20 * sin(TIME * 1.6 * (1.0 - still) + n1.r * 20.0);
	float heat = max(joint * 0.62 * smoothstep(0.40, 0.62, n1.b * 0.5 + n2.r * 0.5), min(crack, 1.0)) * smoothstep(0.75, 1.0, rim);
	ALBEDO = seen(mix(vec3(0.020, 0.017, 0.016), vec3(0.060, 0.053, 0.050), h * (0.5 + n2.g)), OUTPUT_IS_SRGB);
	EMISSION = seen(mix(vec3(0.42, 0.055, 0.008), vec3(0.95, 0.30, 0.06), heat * heat) * heat * beat, OUTPUT_IS_SRGB);
	ALPHA = rim * 0.93;
}
