// standing water in the ditches and the flooded hollow. UV the ground's x, z; UV2.x depth. 5 texture reads
shader_type spatial;
render_mode depth_draw_never, specular_schlick_ggx, shadows_disabled;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float still = 0.0;
void fragment() {
	vec2 p = UV; float t = TIME * (1.0 - 0.7 * still);
	vec4 rp = texture(noise, p / 2.6 + vec2(t * 0.017, t * 0.011));
	vec2 g = (rp.rg + rp.br - 1.0) * 0.024;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(g.x, 1.0, g.y)), 0.0)).xyz);
	float scum = smoothstep(0.66, 0.90, texture(noise, p / 14.0 + vec2(0.2, 0.7)).g * 0.75 + rp.b * 0.25);
	float sn = texture(noise, p * vec2(0.034, 0.055) + g * 0.04 + 0.13).a * 0.62 + texture(noise, p * vec2(0.055, 0.090) + g * 0.04).r * 0.38;
	float sky = (0.30 * smoothstep(0.36, 0.62, sn) + 0.70 * smoothstep(0.475, 0.535, sn)) * smoothstep(0.10, 1.0, UV2.x);
	// the bank and the trees stand upside down in it: dark, broken into slivers
	float wood = smoothstep(0.40, 0.66, 0.5 + 0.17 * sin(p.x * 1.9 + 0.6 * sin(p.y * 0.8)) + 0.14 * sin(p.x * 0.83 + 2.0) + 0.9 * (texture(noise, vec2(p.x * 0.06, p.y * 0.035) + g.x * 0.3).g - 0.5) + 0.10 * smoothstep(0.5, 0.0, UV2.x));
	sky *= 1.0 - 0.6 * wood;
	vec3 c = mix(vec3(0.050, 0.058, 0.064), vec3(0.40, 0.45, 0.49), sky);
	bool above = PROJECTION_MATRIX[3][3] > 0.5;      // the minimap's camera: no sky to mirror
	ALBEDO = seen(above ? vec3(0.055, 0.075, 0.095) : mix(c, vec3(0.070, 0.064, 0.044), scum * 0.75), OUTPUT_IS_SRGB); METALLIC = above ? 0.0 : 0.82 * (1.0 - scum); ROUGHNESS = mix(0.06, 0.5, scum); SPECULAR = 0.6;
	ALPHA = smoothstep(0.0, 0.07, UV2.x) * mix(0.93, 0.8, scum);
}
