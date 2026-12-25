// The bubble of a Shielded unit while its shield holds: clear in the middle, so the unit shows, with a firm edge and a cut of light.
// INSTANCE_CUSTOM.x: 1 whole, down to 0 as it pops.
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled, blend_mix;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform vec4 col = vec4(0.7, 0.64, 1.0, 1.0);
varying flat float whole;
varying vec3 vN;

void vertex() {
	whole = INSTANCE_CUSTOM.x;
	mat3 m = mat3(MODEL_MATRIX);      // an egg, longer one way than another: its own normals, or the edge comes out thick on one side
	vN = mat3(VIEW_MATRIX) * (m[0] * VERTEX.x / dot(m[0], m[0]) + m[1] * VERTEX.y / dot(m[1], m[1]) + m[2] * VERTEX.z / dot(m[2], m[2]));
}

void fragment() {
	vec3 n = normalize(vN); float f = dot(n, VIEW);          // 1 in the middle, 0 at the edge
	float w = clamp(fwidth(f), 0.001, 0.2);
	float rim = 1.0 - smoothstep(0.34 - w, 0.34 + w, f);
	float ink = 1.0 - smoothstep(0.13 - w, 0.13 + w, f);
	vec2 q = n.xy - vec2(-0.50, 0.52); q = vec2(q.x * 0.72 + q.y * 0.69, q.y * 0.72 - q.x * 0.69);
	float cut = 1.0 - smoothstep(0.9, 1.1, length(q / vec2(0.20, 0.055)));
	vec3 c = mix(mix(col.rgb, vec3(1.0), 0.35), col.rgb, rim);
	c = mix(c, vec3(1.0), cut); c = mix(c, INK, ink);
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
	ALPHA = max(max(0.11, rim * 0.72), max(cut * 0.95, ink * 0.8)) * whole;
}
