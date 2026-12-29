// Battle units: the painted texture shows mostly as its own light, a little
// sun and sky on top; team cloth takes the team colour, glow parts the element colour; hit flash, frozen tint and the
// cloak's dither come per unit (instance uniforms).
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform int kind = 0; // 0 painted body, 1 team cloth, 2 glow
uniform vec3 tint = vec3(1.0); // the practice dummy's plain paint (stage_dummy.gd)
uniform float lit = 0.62;
uniform float emis = 0.42;
uniform float rim = 0.22;
instance uniform vec3 team_col = vec3(1.0);
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 fx = vec4(0.0); // x: struck flash, y: frozen, z: cloaked, w: blow pulse
instance uniform vec4 look = vec4(0.0); // unit_looks.gd: x: dissolve (a powerful unit's death), y: rarity 0..2, z: power stage 0..4, w: its roll, -2..4 (0 average), and 0.4 more with Calm effects on
varying vec3 mp;
instance uniform float aether = 0.0; // 1: an Aether unit

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
// washes a colour toward another as paint would: done in linear light the same amount turns a unit nearly white
#define wash(c, to, k) (OUTPUT_IS_SRGB ? mix(c, to, k) : to_linear(mix(to_srgb(c), to, k)))
#include "res://godot/battle/shaders/night.gdshaderinc"
uniform float motion = 1.0; // 0 with Calm effects: an Aether unit's stars hold still
varying vec3 sky; // from the middle of the unit, along the view: where its stars are

float h21(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}

// the finish on the paint: how good its building's roll is. Worn and grimy below average, clean and polished above it,
// a warm sheen on a top roll, and foil, every colour as it turns, on a flawless one
vec3 finish(vec3 c, vec3 n, vec3 v, vec2 uv, float time, float roll, float move, out vec3 shine) {
	shine = vec3(0.0);
	float lum = dot(c, vec3(0.3, 0.59, 0.11));
	float cloth = kind == 1 ? 1.0 : 0.0;
	if (roll < -0.5) {
		float k = -roll * 0.5;
		c = mix(c, vec3(lum) * vec3(0.94, 0.88, 0.8), k * mix(0.42, 0.1, cloth));
		c *= 1.0 - k * mix(0.4, 0.24, cloth) * smoothstep(0.42, 0.72, vn(mp.xy * 5.0 + mp.z * 3.0) * 0.65 + vn(uv * 70.0) * 0.35);
		return c * (1.0 - 0.12 * k);
	}
	if (roll < 0.5) return c;
	float p = min(roll, 3.0) / 3.0;
	c = max(mix(vec3(lum), c, 1.0 + 0.16 * p), vec3(0.0)) * (1.0 + 0.1 * p);
	// a gleam passes over it now and then, more often the better the roll
	float every = roll < 2.5 ? 7.0 : 3.2;
	float at = fract(time * move / every - 0.15) * every;
	float d = mp.y * 0.55 + mp.x * 0.35 - at * 1.5 + 0.4;
	float gleam = move > 0.5 ? smoothstep(0.16, 0.0, abs(d)) : 0.0;
	float edge = 1.0 - clamp(dot(n, v), 0.0, 1.0);
	shine = vec3(1.0, 0.97, 0.88) * gleam * (roll < 1.5 ? 0.12 : 0.26) * mix(1.0, 0.5, cloth);
	if (roll > 2.5 && roll < 3.5) shine = vec3(1.0, 0.8, 0.42) * ((gleam * 0.55 + pow(edge, 1.6) * 0.3) * mix(1.0, 0.45, cloth));
	if (roll > 3.5) {
		// mother of pearl: long soft bands of colour over lightened paint, so the model's own light and dark still show
		vec3 f = rainbow(n.x * 0.16 + n.y * 0.12 + mp.y * 0.34 + mp.x * 0.22 - time * 0.1 * move, 0.62);
		c = mix(c, f * (0.2 + 0.95 * smoothstep(0.0, 0.75, lum)), kind == 0 ? 0.5 : (kind == 1 ? 0.06 : 0.35));
		shine = f * ((gleam * 0.45 + pow(edge, 1.7) * 0.4) * mix(1.0, 0.4, cloth));
	}
	return c;
}

void vertex() { mp = VERTEX; sky = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz - MODELVIEW_MATRIX[3].xyz; }

void fragment() {
	if (fx.z > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	vec3 base = texture(tex, UV).rgb * lin(tint);
	if (kind == 1) base *= lin(team_col) * (1.0 + 0.2 * aether); // the cloth stands out from an Aether unit's dark body
	vec3 shine = vec3(0.0);
	if (abs(look.w) > 0.45) {
		float roll = floor(look.w + 0.1);
		base = lin(finish(OUTPUT_IS_SRGB ? base : to_srgb(base), NORMAL, VIEW, UV, TIME, roll, look.w - roll < 0.2 ? 1.0 : 0.0, shine));
	}
	vec3 e;
	if (kind == 2) {
		base *= lin(elem_col);
		ALBEDO = vec3(0.0);
		e = base * (1.2 + 0.9 * fx.w + 0.18 * look.z) + lin(vec3(0.1 + 0.4 * fx.w));
	} else {
		float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		vec3 star = vec3(0.0);
		if (aether > 0.5 && kind == 0) { // Aether: its paint turns to night sky
			base = night(base, sky.xy);
			star = stars(sky.xy, TIME * motion) + night_rim(fr, -VERTEX.z);
		}
		ALBEDO = base * lit;
		// the rim light: warm for every unit, whiter on a Silver one, golden on a Gold one
		vec3 rc = look.y < 0.5 ? vec3(1.0, 0.84, 0.6) : (look.y < 1.5 ? vec3(1.1, 1.2, 1.35) : vec3(1.7, 1.15, 0.35));
		e = base * emis + rc * pow(fr, 2.6) * rim * (OUTPUT_IS_SRGB ? 1.0 : 0.45) * (look.w < -0.8 ? 0.5 : 1.0) * (1.0 - step(0.5, aether) * float(kind == 0)) + star;
	}
	e += lin(shine);
	ALBEDO = wash(ALBEDO, vec3(0.5, 0.75, 0.95), fx.y * 0.55);
	e = wash(e, vec3(0.25, 0.45, 0.6), fx.y * 0.5);
	// a short warm flash when struck: kept light, since a unit under steady fire is struck many times a second
	ALBEDO *= 1.0 - abs(fx.x) * 0.3;
	EMISSION = wash(e, fx.x < 0.0 ? team_col : vec3(1.0, 0.9, 0.8), fx.x < 0.0 ? -fx.x * 0.85 : fx.x * 0.26);   // struck, or new on the lane (entrances.gd)
	if (look.x > 0.0) { // burning away into its element
		float n = vn(UV * 46.0) * 0.6 + vn(UV * 120.0) * 0.4;
		float k = look.x * 1.15 - 0.05;
		if (n < k) discard;
		EMISSION += lin(elem_col) * 2.2 * smoothstep(0.14, 0.0, n - k);
	}
}
