// torn banners: UV2.y is how freely a point swings; the hem is in rags
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
#include "res://godot/battle/lands/steel/surface.gdshaderinc"
varying float free;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; free = UV2.y;
	lay = layer_of(UV2.x); light = light_at(wp.xz, TIME); COLOR.rgb *= dye_of(UV2.x, INSTANCE_CUSTOM.x);
	float f = free * free * (1.0 - 0.85 * still);
	float a = TIME * 1.7 * (1.0 - still) + wp.x * 0.7 + wp.z * 0.5;
	VERTEX += vec3(0.16, 0.02, 0.10) * f * sin(a + free * 2.4) + vec3(0.05, 0.0, 0.07) * f * sin(a * 2.7 + free * 5.0);
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
}
void fragment() {
	vec3 col; float ro; float me; vec2 g; float ao;
	surface(UV, COLOR, 0.0, col, ro, me, g, ao);
	float rag = texture(noise, UV * vec2(0.55, 0.16)).b * 0.6 + texture(noise, UV * 0.33 + 0.4).g * 0.5;
	if (rag < smoothstep(0.62, 1.04, free) || (rag < 0.36 && free > 0.25)) discard;
	ALBEDO = seen(col, OUTPUT_IS_SRGB); ROUGHNESS = 0.9; SPECULAR = 0.2;
	NORMAL = normalize(NORMAL + TANGENT * g.x + BINORMAL * g.y);
	BACKLIGHT = seen(col * 0.35, OUTPUT_IS_SRGB);
}
