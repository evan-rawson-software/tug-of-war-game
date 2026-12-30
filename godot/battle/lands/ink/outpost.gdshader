// The ground where the Outpost is won (battle/outpost_view.gd): a wash in its holder's colour between two broad brushed lines across the lane, and
// the colour of whoever is taking it spreading over it from the middle.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
uniform vec2 size = vec2(8.0, 14.0);      // metres
uniform vec3 owner_col : source_color = vec3(0.95, 0.91, 0.82);
uniform vec3 taker_col : source_color = vec3(1.0);
uniform float owned = 0.0;
uniform float fill = 0.0;                 // how far it is taken
uniform float flash = 0.0;                // it has just changed hands
varying vec2 at;       // metres from its middle
void vertex() { at = VERTEX.xz; }
void fragment() {
	vec4 a = texture(tex, at.yx * vec2(0.055, 0.030));
	vec4 b = texture(tex, at * 0.085 + 0.37);
	vec2 q = size * 0.5 - abs(at);
	float ends = smoothstep(0.0, 0.5, q.y + (b.b - 0.6) * 0.8);
	float line = smoothstep(0.42, 0.34, abs(q.x - 0.42 + (a.b - 0.5) * 0.16)) * smoothstep(0.08, 0.2, a.g + 0.12);
	float ink = smoothstep(0.62, 0.54, abs(q.x - 0.42 + (a.b - 0.5) * 0.16)) * smoothstep(0.08, 0.2, a.g + 0.12);
	float in_it = smoothstep(0.7, 0.9, q.x);
	float reach = fill * size.x * 0.5 + (b.b - 0.55) * 0.6 * step(0.001, fill);
	float taken = in_it * smoothstep(0.06, -0.06, abs(at.x) - reach) * step(0.001, fill);
	float rim = in_it * smoothstep(0.16, 0.08, abs(abs(at.x) - reach)) * step(0.001, fill);
	vec3 c = owner_col;
	float al = in_it * mix(0.0, 0.62, owned) * (0.8 + 0.4 * b.g);
	c = mix(c, taker_col, taken); al = mix(al, 0.75, taken);
	c = mix(c, vec3(0.03, 0.025, 0.03), ink); al = max(al, ink * 0.8);
	c = mix(c, mix(owner_col, vec3(1.0), 0.05), line); al = max(al, line * 0.95);
	c = mix(c, vec3(1.0), rim * 0.7); al = max(al, rim * 0.9);
	c = mix(c, vec3(1.0), flash * 0.6); al = max(al, flash * 0.5 * in_it);
	ALBEDO = SHOWN(c);
	ALPHA = al * ends;
}
