// The Warband building models (assets/buildings/v2), the Warband tower and the unit standing at a spawner's door: as
// the demo's buildings3d.js guardMat, the painted texture shows mostly as its own light (a little sun at 0.45, the paint
// as 0.62 emission); team cloth takes the team colour, glow parts the element colour and ignore the light.
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int kind = 0;          // 0 painted body, 1 team cloth, 2 glow
uniform vec3 col = vec3(1.0);  // the team colour (kind 1) or the element glow (kind 2)
uniform float lit = 0.45;
uniform float emis = 0.62;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void fragment() {
	vec3 base = texture(tex, UV).rgb;
	if (kind == 2) {
		ALBEDO = vec3(0.0);
		EMISSION = base * lin(col);
	} else {
		if (kind == 1) base *= lin(col);
		ALBEDO = base * lit;
		EMISSION = base * emis;
	}
}
