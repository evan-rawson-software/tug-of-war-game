// Everything that stands in the ink world: three flat tones chosen by the sun (paper, wash, ink), dry-brush breaks where one
// tone turns into the next, axe-cut brush strokes on the stone, thin ink on the facets' edges. It ignores the sky's light.
// LAMPS (the scenes of the stops, godot/ui/stage/place.gd): a fire also lights what is near it, in two flat steps.
#include "res://godot/battle/lands/ink/ink_inc.gdshaderinc"
uniform vec3 pal[48];
uniform float ink_at = 0.40;
varying vec3 wp;
varying vec3 c_lit;
varying vec3 c_mid;
varying vec3 c_ink;
varying vec4 mk;       // dry brush, its softness, brush strokes, facet line
varying float mist;
varying float turn;
varying vec3 hue;
varying float plain;     // 1 in the minimap's photograph (a camera with no perspective): lit without waiting for the sun

vec3 toned(float n_l, float sh) {
	float l = n_l + (mk.x - 0.5) * 0.16 + turn;
	float a = smoothstep(0.62 - mk.y * 0.2, 0.62 + mk.y * 0.2, l);
	float b = smoothstep(ink_at - mk.y * 0.2, ink_at + mk.y * 0.2, l);
	vec3 dark = mix(c_mid, c_ink, 0.72);
	vec3 c = mix(mix(c_ink, dark, a), mix(mix(c_ink, c_mid, b), c_lit, a), sh);
	c = mix(c, c_ink, mk.z * mix(0.0, mix(0.85, 0.35, a), b));      // strokes on lit stone
	c = mix(c, c_mid, mk.z * (1.0 - b) * 0.55);                     // and a few scratched out of the black
	c = mix(c, b * sh > 0.5 ? c_ink : mix(c_ink, c_mid, 0.75), mk.w);
	return in_mist(c, mist, hue);
}

void vertex() { wp = here((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz); }

void fragment() {
	int id = int(COLOR.r * 31.0 + 0.5);
	c_lit = pal[id * 3]; c_mid = pal[id * 3 + 1]; c_ink = pal[id * 3 + 2];
	if (id == 0) {            // the enemy's end turns to ochre stone
		float e = smoothstep(2.0, 34.0 + place.y, wp.x);
		c_lit = mix(c_lit, pal[3], e); c_mid = mix(c_mid, pal[4], e);
	}
	vec2 uv = UV + vec2(COLOR.g * 37.0, COLOR.g * 11.0);
	bool flat_top = UV2.x > 900.0;
	if (flat_top) uv = wp.zx * vec2(0.8, 1.0) + COLOR.g * 9.0;
	bool water = id == 12;
	if (water) uv = vec2(wp.x + wp.z * 0.7, wp.y * 0.5 + CLOCK * 1.5);
	vec4 t = texture(tex, uv * vec2(0.13, 0.075));
	float stone = id < 2 ? 1.0 : 0.0;
	float d = min(min(UV.x, UV2.x - UV.x), min(UV.y, UV2.y - UV.y) * 1.7);      // lines across a rock are finer than those down it
	float px = max(fwidth(wp.x), max(fwidth(wp.y), fwidth(wp.z))) * 0.8;
	float brk = texture(tex, uv.yx * 0.07 + 0.3).b;
	float w = COLOR.b * 0.13 * (0.35 + 1.1 * brk);
	float ln = (1.0 - smoothstep(w - px, w + px, d)) * step(0.01, COLOR.b) * smoothstep(0.10, 0.2, brk + 0.05);
	float st = smoothstep(0.48, 0.62, t.r) * (water ? 0.5 : stone);
	// where a tone turns on a face, it turns along the face: the brush runs dry toward one side and the foot
	float run = flat_top ? 0.0 : (UV.x / UV2.x - 0.5) * (COLOR.g > 0.5 ? 0.16 : -0.16) + (UV.y / UV2.y - 0.5) * -0.14;
	bool cloth = id >= 4 && id <= 7;
	turn = cloth ? 0.42 + 0.5 * max(0.0, NORMAL.z) : (water ? 0.3 : run);
	mk = vec4(cloth ? 0.5 : (id == 2 || id == 11 || id == 14 ? mix(0.5, t.g, 0.45) : t.g), clamp(fwidth(t.g) * 1.2, 0.02, 0.4), st, ln);
	mist = mist_at(wp, CLOCK);
	plain = ON_MAP;
	hue = map_mist(mist_hue(wp, CLOCK), plain);
	ALBEDO = vec3(1.0);
	if (plain > 0.5) EMISSION = SHOWN(toned(dot(NORMAL, normalize((VIEW_MATRIX * vec4(-11.0, 11.0, 2.2, 0.0)).xyz)), 1.0));
}

void light() {
	if (LIGHT_IS_DIRECTIONAL && plain < 0.5)      // cloth stays in its own colour, whatever shades it
		DIFFUSE_LIGHT += toned(dot(NORMAL, LIGHT), turn > 0.41 ? 1.0 : step(0.62, ATTENUATION));
#ifdef LAMPS
	if (!LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += mix(c_mid, c_lit, 0.75) * (1.0 - 0.8 * mk.w) * (1.0 - mist) * lamp(ATTENUATION, dot(NORMAL, LIGHT) + turn, mk.x) * LIGHT_COLOR;
#endif
}
