// Battle units: the painted texture shows mostly as its own light (like the browser demo's unit-models.js), a little
// sun and sky on top; team cloth takes the team colour, glow parts the element colour; hit flash, frozen tint and the
// cloak's dither come per unit (instance uniforms).
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform int kind = 0; // 0 painted body, 1 team cloth, 2 glow
uniform float lit = 0.62;
uniform float emis = 0.42;
uniform float rim = 0.22;
instance uniform vec3 team_col = vec3(1.0);
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 fx = vec4(0.0); // x: struck flash, y: frozen, z: cloaked, w: blow pulse
instance uniform vec4 look = vec4(0.0); // unit_looks.gd: x: dissolve (a powerful unit's death), y: rarity 0..2, z: power stage 0..4

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
// washes a colour toward another as paint would: done in linear light the same amount turns a unit nearly white
#define wash(c, to, k) (OUTPUT_IS_SRGB ? mix(c, to, k) : to_linear(mix(to_srgb(c), to, k)))

float h21(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	if (fx.z > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	vec3 base = texture(tex, UV).rgb;
	if (kind == 1) base *= lin(team_col);
	vec3 e;
	if (kind == 2) {
		base *= lin(elem_col);
		ALBEDO = vec3(0.0);
		e = base * (1.2 + 0.9 * fx.w + 0.18 * look.z) + lin(vec3(0.1 + 0.4 * fx.w));
	} else {
		ALBEDO = base * lit;
		float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		// the rim light: warm for every unit, whiter on a Silver one, golden on a Gold one
		vec3 rc = look.y < 0.5 ? vec3(1.0, 0.84, 0.6) : (look.y < 1.5 ? vec3(1.1, 1.2, 1.35) : vec3(1.7, 1.15, 0.35));
		e = base * emis + rc * pow(fr, 2.6) * rim * (OUTPUT_IS_SRGB ? 1.0 : 0.45);
	}
	ALBEDO = wash(ALBEDO, vec3(0.5, 0.75, 0.95), fx.y * 0.55);
	e = wash(e, vec3(0.25, 0.45, 0.6), fx.y * 0.5);
	// a short warm flash when struck: kept light, since a unit under steady fire is struck many times a second
	ALBEDO *= 1.0 - fx.x * 0.3;
	EMISSION = wash(e, vec3(1.0, 0.9, 0.8), fx.x * 0.26);
	if (look.x > 0.0) { // burning away into its element
		float n = vn(UV * 46.0) * 0.6 + vn(UV * 120.0) * 0.4;
		float k = look.x * 1.15 - 0.05;
		if (n < k) discard;
		EMISSION += lin(elem_col) * 2.2 * smoothstep(0.14, 0.0, n - k);
	}
}
