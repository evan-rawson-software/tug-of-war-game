// What a unit's trait hangs on it (unit_traits.gd), cut from the same flat ink as the Ink Legend models. One mesh for each trait and one
// instance for each unit: a corner is a part's own shape (VERTEX, times the part's size, INSTANCE_CUSTOM.w) at the part's place round the
// body (CUSTOM0, times half the body's width, height and depth, INSTANCE_CUSTOM.xyz), so the parts keep their shape on every body.
// w below 0: the unit is cloaked. CUSTOM1: the part's colour, and in a: 1 shaded, 0.5 a flame, 0 flat. UV.x: which part, for what moves.
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform float motion = 1.0;
uniform float turning = 0.0;      // how fast the parts go round the body (the drops)
varying flat float cloak;

vec3 part(vec3 v, vec3 at, vec4 inst, float a, float id, float time) {
	float t = floor(time * motion * 12.0) / 12.0; float s = abs(inst.w);
	if (a > 0.4 && a < 0.6 && motion > 0.5) v.y *= 1.0 + 0.22 * sin(t * 17.0 + id * 2.4) * step(0.3, v.y);
	vec3 p = v * s + at * inst.xyz;
	if (turning > 0.0) { float r = time * motion * turning; float c = cos(r); float q = sin(r); p = vec3(c * p.x + q * p.z, p.y + 0.10 * s * sin(time * motion * 2.0 + id * 1.7), c * p.z - q * p.x); }
	return p;
}
