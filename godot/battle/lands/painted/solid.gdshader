// Everything solid: stone, bark, planks, cloth. COLOR: the paint, times the copy's own; COLOR.a 0: the cloth of a side, in the copy's custom colour.
// UV.x moss that settles on top, UV.y height in the piece (0 its foot); UV2.x + a raised edge (gets the bright stroke), - a seam (gets ink);
// UV2.y: 1 cloth that stirs. 4 texture reads a pixel
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
varying vec3 vc;
uniform sampler2D grass : filter_linear_mipmap, repeat_enable;
uniform float cap = 0.0;                                                    // 1: turf on every flat top (the cliffs)
void vertex() {
	vc = mix(INSTANCE_CUSTOM.rgb, COLOR.rgb, COLOR.a);
	wp = here(VERTEX, MODEL_MATRIX); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); land = lie(wp.xz);
	if (UV2.y > 0.0) { float s = sin(TIME * 2.1 + wp.x * 1.3 + wp.y * 1.7) * 0.10 * UV2.y * lane.z; VERTEX += NORMAL * s; }
}
void fragment() {
	vec3 n = normalize(wn); vec2 sf = strokes(wp, n, 0.16); float s = sf.x; float f = sf.y;
	vec3 base = lin(vc) * (0.80 + 0.40 * s) * (0.92 + 0.16 * f);
	base = mix(base, base * mix(vec3(0.80, 0.75, 0.94), vec3(1.10, 1.0, 0.82), s), 0.45);
	float edge = UV2.x + (s - 0.5) * 0.5;
	float raised = smoothstep(0.42, 0.62, edge) * step(0.12, UV2.x); float seam = smoothstep(0.30, 0.8, -UV2.x + (f - 0.5) * 0.3);
	// moss, or turf on top of a cliff
	float g = texture(grass, wp.xz / 15.0).r - 0.36;
	float top = smoothstep(0.50, 0.74, n.y + g * 0.9 + (s - 0.5) * 0.2);
	float sit = max(top * UV.x, cap * smoothstep(0.60, 0.72, n.y + g * 0.45));
	base = mix(base, turf(land.xy, clamp(0.46 + g * 1.05, 0.0, 1.0)), sit * 0.92);
	base *= mix(0.52, 1.0, smoothstep(-0.05, 0.55, UV.y + (s - 0.5) * 0.12));  // dark feet
	base = mix(base, VIOLET * 0.35, seam * 0.6 * (1.0 - sit));
	ndl = smoothstep(0.02, 0.86, dot(n, sun_dir) + (s - 0.5) * 0.30) * mix(1.0, sky(wp.xz, land.w), 0.85);
	vec3 cream = vec3(1.0, 0.86, 0.62);
	c_lit = base * vec3(1.18, 1.05, 0.86) + raised * (1.0 - sit * 0.7) * smoothstep(0.15, 0.6, n.y - n.x * 0.5 + n.z * 0.35) * (base * 0.40 + cream * 0.07);
	if (ON_MAP) EMISSION += c_lit * 0.8;
	c_sh = base * vec3(0.36, 0.33, 0.43) + VIOLET * 0.17 + raised * base * 0.12;
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
