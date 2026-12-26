// The ground of the build area: one flat sheet under the buildings. Two paintings of the whole board (tools/paint_base.py),
// every tile ready to build on and every tile still wild; `state` says which each tile shows (R 1 open, about half: opens
// next round, 0 wild) and where buildings stand (G). Where they meet, the higher paint wins, so the border is ragged.
// The light on it is the lane floor's (floor.gdshaderinc).
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D open_paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D wild_paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D state : filter_linear, repeat_disable;      // 10 x 10: the 8 x 8 tiles and a rim
uniform sampler2D noise : filter_linear, repeat_enable;
uniform float lit = 0.66;
uniform float emis = 0.10;
uniform float bias = -0.06;           // how much more of a half cleared tile shows as ready
uniform vec3 tone = vec3(0.97);
uniform vec3 wild_tone = vec3(1.0);
const vec3 COOL = vec3(0.86, 0.97, 1.12);
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))      // the shades below are picked as paint, so both renderers show the same stone
varying vec2 at;             // in tiles from the board's middle

void vertex() {
	at = VERTEX.xz;
}

void fragment() {
	vec2 uv = at / 9.0 + 0.5;
	float n = texture(noise, at * 0.09).r;
	float small = texture(noise, at * 0.41 + vec2(0.3)).r;
	// the tile's state, held flat across the tile and turned over quickly at its border
	vec2 p = at + 4.5 + (vec2(n, small) - 0.5) * 0.10;
	vec2 i = floor(p); vec2 f = smoothstep(0.36, 0.64, fract(p));
	float k = texture(state, (i + f + 0.5) / 10.0).r;
	float near = texture(state, (at + 5.0) / 10.0).g;
	vec4 o = texture(open_paint, uv);
	vec4 w = texture(wild_paint, uv);
	float open = smoothstep(0.36, 0.44, k + bias * (1.0 - smoothstep(0.55, 0.90, k)) + (o.a - w.a) * 0.22 + (small - 0.5) * 0.30);
	vec3 wild = wild_tone * mix(0.80, 0.92, n);
	vec3 ready = tone * mix(0.66, 1.0, smoothstep(0.55, 0.90, k));      // half cleared: still dull
	float shade = (0.93 + 0.14 * n) * (1.0 - 0.30 * smoothstep(0.25, 0.95, near));      // darker round a building's foot
	vec3 c = mix(w.rgb * lin(wild * shade * COOL), o.rgb * lin(ready * shade * COOL), open);
	ALBEDO = c * lit;
	EMISSION = c * emis;
}
