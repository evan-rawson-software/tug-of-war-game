// The building models' paint: the battle's painted look (godot/battle/shaders/painted.gdshader), but darker toward
// the model's own foot rather than the ground (the demo's ao(.62, 1.0) on buildings3d.js), and both sides drawn, since
// some of the demo's shapes (bowls, flags, wings) are seen from inside.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform float lit = 0.78;
uniform float emis = 0.16;
uniform float ao_min = 0.62;
uniform float ao_h = 1.0;
uniform float flash = 0.0;     // a pulse of light (placed, upgraded)
varying float ly;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	ly = VERTEX.y;
}

void fragment() {
	vec3 c = texture(tex, UV).rgb * lin(tint);
	float ao = mix(ao_min, 1.0, smoothstep(0.0, ao_h, ly));
	ALBEDO = c * ao * lit;
	EMISSION = c * ao * emis + vec3(1.0, 0.85, 0.5) * flash;
}
