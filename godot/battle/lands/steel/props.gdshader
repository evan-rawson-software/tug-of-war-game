// what stands beside the road: wood, stone, iron, hide
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
#include "res://godot/battle/lands/steel/surface.gdshaderinc"
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	lay = layer_of(UV2.x); light = light_at(wp.xz, TIME); COLOR.rgb *= dye_of(UV2.x, INSTANCE_CUSTOM.x);
}
void fragment() {
	vec3 col; float ro; float me; vec2 g; float ao;
	surface(UV, COLOR, UV2.y, col, ro, me, g, ao);
	ALBEDO = seen(col * ao, OUTPUT_IS_SRGB); ROUGHNESS = ro; METALLIC = me; SPECULAR = 0.45;
	NORMAL = normalize(NORMAL + TANGENT * g.x * 1.1 + BINORMAL * g.y * 1.1);
}
