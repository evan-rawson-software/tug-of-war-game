// The ground a Siege Cart counts units on (battle/siege_cart.gd): a wash in the colour of the team that pushes it, a pen line round it,
// and chevrons running the way it rolls. Grey while nobody wins the push.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform vec2 radius = vec2(5.0, 7.65);   // metres along the lane and across it
uniform float half_lane = 5.95;
uniform vec3 col : source_color = vec3(0.8);
uniform float go = 0.0;                  // 1: it rolls to the enemy's tower, -1: to yours
uniform float run = 0.0;                 // how far the chevrons have run, in metres
uniform float show = 1.0;
varying vec2 at;
void vertex() { at = VERTEX.xz; }
void fragment() {
	vec2 q = at / radius;
	float f = length(q);
	float d = (1.0 - f) * f / max(length(q / radius), 1e-3);      // metres to the line, about
	float side = half_lane - abs(at.y);
	float w = fwidth(at.y) + 0.01;
	float inside = smoothstep(0.0, w, d) * smoothstep(0.0, w, side);
	float line = inside * (1.0 - smoothstep(0.17, 0.17 + w, d));
	float x = at.x * go;
	float lane = 1.0 - smoothstep(0.95, 0.95 + w, abs(at.y));
	float c = fract((x + abs(at.y) * 0.8 - run) / 1.35);
	float chev = abs(go) * lane * step(1.9, x) * smoothstep(0.28, 0.40, d) * step(c, 0.42) * inside;
	vec3 k = mix(col, vec3(1.0), 0.18);
	ALBEDO = ink_out(mix(k, vec3(1.0, 0.98, 0.92), chev * 0.75), OUTPUT_IS_SRGB);
	ALPHA = show * max(inside * 0.20, max(line * 0.95, chev));
}
