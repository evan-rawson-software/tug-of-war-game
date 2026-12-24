// dead grass: real blades, dark at the foot, pale at the tip, leaning with the wind. COLOR: the tuft's tint
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float still = 0.0;
#include "res://godot/battle/lands/steel/clouds.gdshaderinc"
varying vec3 t; varying float k;
void vertex() {
	k = UV.y;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float s = sin(TIME * 1.5 + w.x * 0.45 + w.z * 0.35) * 0.6 + sin(TIME * 3.7 + w.x * 1.9 + w.z) * 0.25;
	t = mix(vec3(dot(COLOR.rgb, vec3(0.3, 0.59, 0.11))), COLOR.rgb, 0.86) * cloud_light(noise, w.xz, TIME * (1.0 - still));
	VERTEX.x += s * k * k * 0.10 * (1.0 - still); NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.75));
}
void fragment() {
	ALBEDO = seen(t * mix(0.30, 1.12, k), OUTPUT_IS_SRGB); ROUGHNESS = 1.0; if (!FRONT_FACING) NORMAL = -NORMAL; BACKLIGHT = seen(t * 0.45 * k, OUTPUT_IS_SRGB);
}
