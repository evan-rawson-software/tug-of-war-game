// Crystals: opaque, light gathered at the tips (vertex colour), brighter planes where they catch the moon, a slow breath.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
#include "res://godot/battle/lands/element/living.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 haze : source_color = vec3(0.20, 0.27, 0.33);
varying flat float ph;
varying vec3 wp;
void vertex() {
	ph = COLOR.a;
	wp = VERTEX;
	VERTEX.y += bob(ph, 0.0, TIME);
}
void fragment() {
	vec3 c = lin(COLOR.rgb);
	float fr = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	vec3 d = vec3(UV, UV2.x);
	float px = clamp(length(fwidth(wp)) * 0.7, 0.001, 0.16);
	float line = (1.0 - smoothstep(0.0, max(0.035, px * 0.8), min(d.x, min(d.y, d.z)))) * min(1.0, 0.05 / px + 0.3);
	float vein = texture(noise, wp.xy * 0.13 + wp.z * 0.07).r;
	float hz = (1.0 - smoothstep(-48.0, -6.0, wp.y)) * 0.9;
	FOG = air(length(VERTEX), wp.z);
	ALBEDO = clamp(c * 0.6 * (1.0 - hz), 0.0, 1.0);
	EMISSION = clamp(c * (0.50 + 0.65 * vein + 1.1 * fr + 0.8 * line) * (0.88 + 0.12 * breath(TIME * 0.7 + ph * 30.0 + wp.x)) * (1.0 - hz * 0.7) + haze * hz * 0.5, 0.0, 1.0);
}
