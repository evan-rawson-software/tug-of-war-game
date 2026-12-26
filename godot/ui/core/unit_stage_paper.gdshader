// The unit stage's path (unit_stage_ground.gd): the battlefield's warm paper with its soft washes (road_body.gdshaderinc), in the light
shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform sampler2D tex : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 a = texture(tex, wp.xz * 0.045); vec4 b = texture(tex, wp.zx * vec2(0.16, 0.022) + 0.4);
	vec3 c = mix(vec3(0.855, 0.769, 0.580), vec3(0.760, 0.665, 0.480), smoothstep(0.0, 0.035, a.b - 0.60) * 0.6);
	c = mix(c, vec3(0.760, 0.665, 0.480), smoothstep(0.0, 0.03, b.g - 0.84) * 0.5);
	ALBEDO = ink_out(c * (0.985 + 0.03 * b.a), OUTPUT_IS_SRGB);
}
