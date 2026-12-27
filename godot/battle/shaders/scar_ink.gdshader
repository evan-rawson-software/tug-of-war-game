// The marks big attacks leave (battle_scars.gd), drawn in ink: scar.gdshader's sheets and its numbers, in three flat tones with hard borders. The loose
// ground round a mark is a thin wash, its cracks and its deep middle are ink, and nothing is lit.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;

uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D relief : hint_default_black, filter_linear_mipmap_anisotropic, repeat_disable;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
const vec2 CELLS = vec2(4.0, 3.0);
varying flat vec4 cu;
varying flat vec4 hot;
varying flat vec2 ax;

void vertex() { cu = INSTANCE_CUSTOM; hot = COLOR; ax = normalize((MODEL_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xz); }

vec3 srgb(vec3 c, bool done) { return done ? c : pow(c, vec3(1.0 / 2.2)); }

void fragment() {
	vec2 at = vec2(mod(cu.x + 0.01, CELLS.x), floor((cu.x + 0.01) / CELLS.x));
	vec2 uv = (floor(at) + clamp(UV, 0.004, 0.996)) / CELLS;
	vec4 p = texture(paint, uv); vec4 r = texture(relief, uv);
	float far = length(UV * 2.0 - 1.0);
	float open = smoothstep(cu.w * 1.25, cu.w * 1.25 - 0.10, far);
	float stay = smoothstep(0.0, 0.12, cu.y * 1.30 - (1.0 - r.a));
	float a = p.a * open * stay;
	vec3 c = srgb(p.rgb, OUTPUT_IS_SRGB);
	float l = max(c.r, max(c.g, c.b));
	float w = max(fwidth(l), 0.004);
	bool cold = c.b > c.r * 1.15 && l > 0.5;                       // ice: pale, its cracks white
	// lit from the upper left: the side of a stone or a rim that looks away goes one step darker
	vec2 n = r.rg * 2.0 - 1.0; float up = dot(vec2(ax.x * n.x - ax.y * n.y, ax.y * n.x + ax.x * n.y), vec2(-0.62, 0.78));
	vec3 ink = vec3(0.09, 0.08, 0.115);
	vec3 col; float cover;
	if (cold) {
		col = mix(vec3(0.44, 0.63, 0.78), vec3(0.70, 0.84, 0.92), smoothstep(0.80 - w, 0.80 + w, l));
		col = mix(col, vec3(0.96, 0.99, 1.0), smoothstep(0.93 - w, 0.93 + w, l));
		cover = 0.92;
	} else {
		float t = l + up * 0.10;
		vec3 mid = mix(c, vec3(l), 0.25) * 1.15; vec3 pale = mix(c, vec3(0.80, 0.74, 0.64), 0.55) * 1.12;
		col = mix(ink, mid, smoothstep(0.205 - w, 0.205 + w, t));
		col = mix(col, pale, smoothstep(0.44 - w, 0.44 + w, t));
		cover = mix(0.95, 0.90, smoothstep(0.2, 0.44, t));
	}
	// the painted rim fades out softly: here it is a wash with an edge of its own
	float edge = max(fwidth(a), 0.02);
	float wash = smoothstep(0.16 - edge, 0.16 + edge, a); float full = smoothstep(0.62 - edge, 0.62 + edge, a);
	float al = mix(wash * 0.34, cover, full) * hot.a * smoothstep(0.0, 0.35, cu.y);
	float glow = r.b * cu.z * open;
	col = mix(col, mix(hot.rgb, vec3(1.0, 0.95, 0.82), step(0.62, glow) * 0.8), smoothstep(0.22, 0.26, glow));
	al = max(al, smoothstep(0.22, 0.26, glow) * 0.95);
	ALBEDO = ink_out(col, OUTPUT_IS_SRGB); ALPHA = al;
}
