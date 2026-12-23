// Fat blades of grass and reeds, in the turf's own colours. UV.y: 0 root .. 1 tip; the copy's custom: r light, g reed, b sway
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, cull_disabled;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
varying vec2 h; varying vec2 cu; varying float sun;
void vertex() {
	cu = INSTANCE_CUSTOM.rg; h = UV; vec2 o = here(vec3(0.0), MODEL_MATRIX).xz;
	land = lie(o); sun = sky(o, land.w);
	VERTEX.x += lane.z * UV.y * UV.y * (0.16 * sin(TIME * 1.6 + o.x * 0.9 + o.y * 0.6) + 0.06 * sin(TIME * 3.7 + o.x * 3.0)) * INSTANCE_CUSTOM.b;
}
void fragment() {
	float v = clamp(0.10 + h.y * 0.62 + (cu.r - 0.5) * 0.5 + (h.x > 0.5 ? 0.0 : 0.13), 0.0, 1.0);
	vec3 c = mix(turf(land.xy, v), mix(lin(vec3(0.17, 0.23, 0.20)), lin(vec3(0.48, 0.50, 0.30)), v), cu.g);
	ndl = mix(0.35, 0.85, h.y) * sun;
	c_lit = c * vec3(1.18, 1.08, 0.86); c_sh = c * vec3(0.42, 0.42, 0.56) + VIOLET * 0.12;
	if (ON_MAP) EMISSION += c_lit * 0.8;
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
