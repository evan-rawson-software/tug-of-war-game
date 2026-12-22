// The rune ring at the feet of a unit whose building has taken its path (level 4 and up): spear points for path A,
// round bosses for path B, as the standard on its building. A soft disc in the team's colour lies inside it.
// INSTANCE_CUSTOM: x stage (2..4), y path (0 none, 1 A, 2 B), z strength, w turn. COLOR: the element.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform float motion = 1.0;
varying flat vec4 cu;
varying flat vec4 el;
varying flat vec3 team;
uniform vec3 team0 : source_color = vec3(0.24, 0.44, 0.84);
uniform vec3 team1 : source_color = vec3(0.8, 0.27, 0.22);

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
#define see(a) (OUTPUT_IS_SRGB ? (a) : pow(max(a, 0.0), 1.45)) // a see-through layer reads stronger when blended in linear light

void vertex() {
	cu = INSTANCE_CUSTOM; el = COLOR;
	team = COLOR.a < 0.5 ? team0 : team1;
}

float band(float r, float at, float w, float aa) { return smoothstep(w + aa, w - aa, abs(r - at)); }

void fragment() {
	vec2 p = UV * 2.0 - 1.0 + 1e-4;
	float r = length(p); float aa = fwidth(r) + 0.004;
	float an = atan(p.y, p.x) + cu.w + TIME * 0.22 * motion;
	float s = cu.x;
	float a = band(r, 0.6, 0.03 + 0.006 * (s - 2.0), aa);
	float n = 4.0 + 2.0 * (s - 2.0);
	float cell = TAU / n; float q = (fract(an / cell) - 0.5) * cell;
	vec2 l = vec2(cos(q), sin(q)) * r;
	if (cu.y > 1.5) a = max(a, smoothstep(0.085 + aa, 0.085 - aa, length(l - vec2(0.73, 0.0))));
	else if (cu.y > 0.5) {
		float k = (l.x - 0.63) / 0.33;
		a = max(a, step(0.0, k) * smoothstep(aa, -aa, abs(l.y) - 0.1 * (1.0 - k)));
	}
	if (s > 2.5) a = max(a, band(r, 0.47, 0.014, aa) * 0.8);
	if (s > 3.5) {
		float t = fract((atan(p.y, p.x) - TIME * 0.3 * motion) / TAU * 16.0);
		a = max(a, band(r, 0.38, 0.05, aa) * smoothstep(0.25, 0.3, t) * smoothstep(0.75, 0.7, t) * 0.8);
	}
	float disc = smoothstep(0.62, 0.35, r) * 0.42;
	float glow = smoothstep(0.35, 0.6, r) * smoothstep(1.0, 0.6, r) * 0.22 * (s - 1.0) / 3.0;
	vec3 c = lin(mix(el.rgb, vec3(1.0), 0.18));
	float al = max(a * 0.9, max(glow, disc));
	ALBEDO = mix(mix(team, lin(el.rgb), step(disc, glow)), c, a);
	ALPHA = see(al * cu.z);
}
