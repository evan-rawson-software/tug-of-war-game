// The marks big attacks leave on the lane (battle_scars.gd), painted by tools/paint_scars.py: burnt, smashed or frozen
// ground under everything that moves. The sun lights their relief, whichever way each one is turned.
// INSTANCE_CUSTOM: x the cell of the sheet, y how much is left of it (1 fresh, 0 gone), z heat (1 just struck, 0 cold),
// w how far it has opened. COLOR: the colour it glows in while it is hot; its alpha: how strongly the paint covers.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled, depth_draw_never;

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
const vec3 COOL = vec3(0.86, 0.97, 1.12);      // as the road: takes back some of the sun's orange
const vec2 CELLS = vec2(4.0, 3.0);
varying flat vec4 cu;
varying flat vec4 hot;
varying flat vec2 ax;      // which way the picture's x runs on the ground

void vertex() {
	cu = INSTANCE_CUSTOM; hot = COLOR;
	ax = normalize((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xz);
}

void fragment() {
	vec2 at = (vec2(mod(cu.x + 0.01, CELLS.x), floor((cu.x + 0.01) / CELLS.x)));
	vec2 uv = (floor(at) + clamp(UV, 0.004, 0.996)) / CELLS;
	vec4 p = texture(paint, uv);
	vec4 r = texture(relief, uv);
	float far = length(UV * 2.0 - 1.0);
	float open = smoothstep(cu.w * 1.25, cu.w * 1.25 - 0.25, far);
	// it goes the way tracks do: the crumbs and thin parts first, the deep middle last
	float stay = smoothstep(0.0, 0.30, cu.y * 1.30 - (1.0 - r.a));
	float a = p.a * open * stay * smoothstep(0.0, 0.7, cu.y) * hot.a;
	vec2 l = (r.rg * 2.0 - 1.0) * stay;
	vec3 n = normalize(vec3(ax.x * l.x - ax.y * l.y, 0.75, ax.y * l.x + ax.x * l.y));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	float glow = r.b * cu.z * open;
	p.rgb *= COOL;
	ALBEDO = p.rgb * 0.72;
	EMISSION = p.rgb * 0.06 + lin(mix(hot.rgb, vec3(1.0, 0.95, 0.85), 0.35 * glow * glow)) * glow * 1.5;
	a = max(a, glow * 0.9);
	// a dark layer blended in linear light comes out thinner than the same one in sRGB, a pale one thicker
	float pale = smoothstep(0.25, 0.60, dot(p.rgb, vec3(0.33)));
	ALPHA = OUTPUT_IS_SRGB ? a : mix(1.0 - pow(1.0 - min(a, 1.0), 1.7), pow(a, 1.25), pale);
}
