// Foliage: sprays of fat leaves on the skin of round clumps. NORMAL is the clump's. COLOR.r luck, g how high in the crown, b how deep inside;
// the copy's custom colour is its paint. 2 texture reads a pixel
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, cull_disabled;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
uniform sampler2D tex : filter_linear_mipmap, repeat_disable;
varying vec3 vc; varying vec3 paint;
void vertex() {
	vc = COLOR.rgb; paint = lin(INSTANCE_CUSTOM.rgb);
	wp = here(VERTEX, MODEL_MATRIX); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); land = lie(wp.xz);
	float o = MODEL_MATRIX[3].x;
	float w = lane.z * (0.05 * sin(TIME * 1.1 + o) + 0.035 * sin(TIME * 2.3 + wp.x * 1.7 + wp.z)) * clamp(VERTEX.y * 0.35, 0.0, 1.2);
	VERTEX.x += w; VERTEX.z += w * 0.5;
}
void fragment() {
	vec4 t = texture(tex, UV); float s = texture(brush, (wp.xz + vec2(wp.y * 0.4, wp.y)) * 0.16).g;
	if (t.a < 0.5) discard;
	float v = clamp(t.r * 0.62 + (vc.r - 0.5) * 0.26 + (vc.g - 0.5) * 0.34 + (s - 0.5) * 0.30 + 0.06, 0.0, 1.0);
	vec3 lo = paint * vec3(0.26, 0.30, 0.44) + VIOLET * 0.07; vec3 hi = paint * vec3(1.75, 1.50, 1.05) + vec3(0.030, 0.022, 0.004);
	vec3 c = v < 0.5 ? mix(lo, paint, v * 2.0) : mix(paint, hi, v * 2.0 - 1.0);
	c *= mix(0.55, 1.0, vc.g) * mix(1.0, 0.42, vc.b);
	ndl = smoothstep(-0.05, 0.75, dot(normalize(wn), sun_dir) + (s - 0.5) * 0.30 + (t.r - 0.55) * 0.30) * mix(1.0, sky(wp.xz, land.w), 0.85);
	c_lit = c * vec3(1.22, 1.08, 0.80); c_sh = c * vec3(0.42, 0.47, 0.62) + VIOLET * 0.10;
	if (ON_MAP) EMISSION += c_lit * 0.8;
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
