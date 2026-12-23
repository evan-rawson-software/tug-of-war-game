// The Scorched Ground twist in ink: a wide black wash laid across the lane, its edge torn by a dry brush, with embers in its cracks.
// It lies on the path like a mark (field.gd set_scorch).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
uniform vec2 size = vec2(8.0, 14.0);      // metres
varying vec2 at;       // metres from its middle
void vertex() { at = VERTEX.xz; }
void fragment() {
	vec4 a = texture(tex, at.yx * vec2(0.055, 0.030));
	vec4 b = texture(tex, at * 0.085 + 0.37);
	vec2 q = size * 0.5 - abs(at);
	float in_it = min(q.x + (a.b - 0.75) * 1.7 + (a.g - 0.5) * 0.5, q.y + (b.b - 0.6) * 1.2);
	float e = fwidth(in_it) + 0.02;
	float all = smoothstep(-e, e, in_it);
	float worn = smoothstep(0.10, 0.22, a.g + 0.35 * smoothstep(0.2, 1.6, in_it));      // dry streaks toward its edges
	float w = fwidth(b.b) * 0.8 + 0.006;
	float crack = max(smoothstep(0.016 + w, 0.016, abs(b.b - 0.46)), smoothstep(0.012 + w, 0.012, abs(a.b - 0.36)));
	crack *= smoothstep(0.5, 1.3, in_it);
	vec3 c = mix(vec3(0.062, 0.043, 0.036), vec3(0.125, 0.080, 0.056), step(0.55, b.b));
	ALBEDO = SHOWN(mix(c, vec3(1.0, 0.24, 0.03), crack));
	ALPHA = all * worn * 0.92;
}
