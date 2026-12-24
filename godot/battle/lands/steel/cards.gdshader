// pine boughs and bare twigs: cards.png holds a bough (left half) and a twig spray (right half); r shade, g how near the tip
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
uniform sampler2D tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float cut = 0.42;
uniform float still = 0.0;
varying float h;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; h = COLOR.a;
	float k = (UV.x < 0.5 ? UV.x * 2.0 : UV.x * 2.0 - 1.0) * (1.0 - still);
	VERTEX.y += sin(TIME * 1.3 + w.x * 0.6 + w.z * 0.9) * 0.05 * k; VERTEX.x += sin(TIME * 0.8 + w.x * 0.25) * 0.05 * h * (1.0 - still);
}
void fragment() {
	vec4 t = texture(tex, UV);
	if (t.a < cut) discard;
	vec3 c = COLOR.rgb * (0.35 + 1.25 * t.r);
	if (UV.x < 0.5) c = mix(c, c * vec3(1.35, 1.35, 1.15), t.g * 0.6);
	ALBEDO = seen(c * (0.45 + 0.55 * h), OUTPUT_IS_SRGB); ROUGHNESS = 0.9;
	if (!FRONT_FACING) NORMAL = -NORMAL;
	BACKLIGHT = seen(c * 0.4, OUTPUT_IS_SRGB);
}
