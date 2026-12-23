// The bright edge round a unit (or a building) with a top roll (unit_looks.gd): its shape a step larger, seen from the
// inside, so only the outline shows. It keeps about the same width on screen near and far, and is drawn a little behind
// the model, so no lines cross the body. Amber with a glint going round it, or the whole rainbow for a flawless roll.
shader_type spatial;
render_mode unshaded, cull_front, skip_vertex_transform, shadows_disabled;

uniform vec3 col = vec3(1.0, 0.62, 0.16);
uniform float prism = 0.0;
uniform float motion = 1.0;
uniform float gone = 0.0;
uniform float thick = 3.0;      // pixels on a screen 1080 tall
uniform float back = 0.35;      // how far behind the model it is drawn
varying vec3 mp;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	mp = VERTEX;
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 n = normalize(mat3(MODELVIEW_MATRIX) * NORMAL);
	float px = 2.0 * -v.z / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	v.xyz += n * clamp(px * thick, 0.01, 0.12);
	v.xyz *= 1.0 + back / max(1.0, length(v.xyz));
	VERTEX = v.xyz; NORMAL = n;
}

void fragment() {
	if (gone > 0.0 && fract(sin(dot(floor(FRAGCOORD.xy / 2.0), vec2(12.98, 78.23))) * 43758.5) < gone) discard;
	float an = atan(mp.x, mp.z) / TAU;
	float g = abs(fract(an - mp.y * 0.18 - TIME * 0.22 * motion) - 0.5) * 2.0;
	vec3 c = mix(col, vec3(1.0, 0.95, 0.78), smoothstep(0.72, 1.0, g) * 0.85);
	if (prism > 0.5) c = rainbow(an + mp.y * 0.3 - TIME * 0.16 * motion, 0.62);
	ALBEDO = lin(c);
}
