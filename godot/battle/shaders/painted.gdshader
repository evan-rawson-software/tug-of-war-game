// Scenery and towers: a hand-painted texture, lit softly by the sun and the sky, with some of the paint showing as its
// own light so colours stay rich in shade, and darker toward the ground (the demo's "darker near the ground").
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 rep = vec2(1.0);
uniform vec3 tint = vec3(1.0);
uniform float lit = 0.72;
uniform float emis = 0.14;
uniform float ao_min = 0.6;
uniform float ao_h = 1.3;
varying float wy;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	UV *= rep;
}

void fragment() {
	vec3 c = texture(tex, UV).rgb * lin(tint);
	float ao = mix(ao_min, 1.0, smoothstep(0.0, ao_h, wy));
	ALBEDO = c * ao * lit;
	EMISSION = c * ao * emis;
}
