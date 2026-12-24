// The rune ring at the feet of a unit whose building has taken its path (level 4 and up), drawn with a pen: spear points for path A,
// round bosses for path B, over a flat disc in the team's colour. The same numbers go in as into look_ring.gdshader.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform float motion = 1.0;
uniform vec3 team0 : source_color = vec3(0.24, 0.44, 0.84);
uniform vec3 team1 : source_color = vec3(0.8, 0.27, 0.22);
varying flat vec4 cu;
varying flat vec4 el;

void vertex() { cu = INSTANCE_CUSTOM; el = COLOR; }

float band(float r, float at, float w) { return abs(r - at) - w; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0 + 1e-4;
	float r = length(p); float aa = fwidth(r) + 0.002; float s = cu.x;
	float an = atan(p.y, p.x) + cu.w + floor(TIME * motion * 8.0) / 8.0 * 0.22;
	float d = band(r, 0.6, 0.030 + 0.008 * (s - 2.0));          // how far from the drawn shapes: below 0 inside
	float n = 4.0 + 2.0 * (s - 2.0); float cell = TAU / n; float q = (fract(an / cell) - 0.5) * cell;
	vec2 l = vec2(cos(q), sin(q)) * r;
	if (cu.y > 1.5) d = min(d, length(l - vec2(0.74, 0.0)) - 0.085);
	else if (cu.y > 0.5) d = min(d, max(0.60 - l.x, (abs(l.y) - 0.12 * (1.0 - (l.x - 0.60) / 0.36)) * 0.95));
	if (s > 2.5) d = min(d, band(r, 0.46, 0.014));
	float line = 0.030;
	float on = smoothstep(aa, -aa, d - line); float in_ = smoothstep(aa, -aa, d);
	float disc = smoothstep(aa, -aa, r - 0.60) * 0.40;
	vec3 t = to_srgb(el.a < 0.5 ? team0 : team1);
	vec3 c = mix(mix(t * 0.8, INK, on), el.rgb, in_);
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
	ALPHA = max(disc, on * 0.95) * cu.z;
}
