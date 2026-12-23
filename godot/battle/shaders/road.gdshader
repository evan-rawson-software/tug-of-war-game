// The lane's floor (and the base's plot): worn flagstones that break up stone by stone into packed earth, ruts, scorched
// ground, puddles, and grass creeping in at a ragged edge. Its textures are painted by tools/paint_floor.py. UV holds the
// distance in world units to the mesh's sides (x) and ends (y); where the floor ends it is clear and the grass shows.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, depth_draw_opaque, cull_disabled;

uniform sampler2D stone : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tufts : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D dirt : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#include "res://godot/battle/shaders/floor.gdshaderinc"
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))
const vec2 STONE_REP = vec2(1.0 / 20.48, 1.0 / 10.24);
const float DIRT_REP = 1.0 / 10.24;
uniform vec2 walk = vec2(26.75, 6.4);      // the ground units walk on (half its length, half its width): never grass

void vertex() {
	wxz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec4 m = floor_mask();
	vec4 d = texture(dirt, wxz * DIRT_REP);
	vec4 s = texture(stone, wxz * STONE_REP);
	float big = texture(noise, wxz * 0.021).r;
	float small = texture(noise, wxz * 0.13 + vec2(0.37)).r;
	float side = enemy_side();

	// the mask says for each stone whether it is whole, sunk (earth creeping in over its rim) or gone
	float line = mix(1.10, 0.10, m.r);
	float sk = smoothstep(line - 0.06, line + 0.06, s.a);
	// the shade each stone throws on the earth beside it, away from the painted light
	const vec2 OFF = vec2(-0.05, -0.10);
	float shade = smoothstep(0.0, 0.30, texture(stone, (wxz + OFF) * STONE_REP, 1.5).a) * smoothstep(0.40, 0.95, mask_wide(wxz + OFF).r);

	vec3 earth = mix(d.rgb, vec3(dot(d.rgb, vec3(0.3, 0.59, 0.11))) * vec3(1.10, 1.04, 0.94), mix(0.30, 0.55, side));
	earth *= mix(vec3(1.12), vec3(0.86, 0.80, 0.80), side) * (0.76 + 0.48 * big);
	earth *= 1.0 - 0.42 * shade;
	// a sunken one is dusty
	vec3 slab = mix(stone_paint(s.rgb, side, big), earth, smoothstep(0.95, 0.40, m.r) * 0.45);
	vec3 c = mix(earth, slab, sk);
	c = mix(c, painted_light(c, m.g, d.a), 0.9 - 0.45 * sk * step(0.2, m.g));
	c = burn(c, clamp(m.b * (1.0 + (small - 0.5) * 0.4 + (d.a - 0.45) * 0.9), 0.0, 1.0));

	// puddles: a wet dark rim, then flat water with a band of sky in it
	float pud = max(0.0, 1.0 - m.a * 2.0);
	c *= 1.0 - 0.38 * smoothstep(0.05, 0.45, pud);
	float wet = smoothstep(0.52, 0.60, pud + (d.a - 0.45) * 0.25);
	float sky = smoothstep(0.42, 0.58, small);
	c *= 1.0 + 0.35 * smoothstep(0.42, 0.50, pud + (d.a - 0.45) * 0.25);
	c = mix(c, lin(mix(vec3(0.22, 0.25, 0.27), vec3(0.36, 0.42, 0.43), sky)), wet);

	// how far inside the floor this point is: the grass eats in at the edge, less so on stone
	vec2 q = max(vec2(3.0) - UV, vec2(0.0));
	float inside = 3.0 - length(q);
	float rag = (small - 0.5) * 1.5 + (d.a - 0.45) * 0.55 + (big - 0.5) * 0.8;
	float g = inside - 0.85 + rag + sk * 0.22;
	g = max(g, min(walk.y - abs(wxz.y), walk.x - abs(wxz.x - foe_x + walk.x)) + (small - 0.5) * 0.5);
	float moss = max(0.0, m.a * 2.0 - 1.0);
	c = mix(c, c * vec3(0.66, 0.84, 0.46), max(smoothstep(0.8, 0.1, g), smoothstep(0.25, 0.75, moss + (small - 0.5) * 0.6)) * mix(0.35, 0.7, sk));
	c *= mix(0.55, 1.0, smoothstep(0.0, 0.30, g));       // the grass's own shade on it
	c *= COOL;
	float a = smoothstep(0.0, 0.09, g);
	// tufts: thick along the edge, both sides of it, and scattered where it is mossy
	vec4 t = texture(tufts, wxz * DIRT_REP + vec2(0.19, 0.43));
	float dense = max(smoothstep(1.1, 0.0, abs(g - 0.05)) * mix(0.85, 0.45, side), moss * 0.36 - sk * 0.1);
	float tk = smoothstep(0.94 - dense, 1.04 - dense, t.a) * smoothstep(0.0, 0.35, inside);
	c = mix(c, t.rgb * mix(vec3(1.0), vec3(0.9, 0.78, 0.6), side), tk);
	ALPHA = max(a, tk);

	// embers left in the joints and cracks at the enemy's end
	float hot = smoothstep(0.35, 0.8, m.b) * smoothstep(foe_x - 22.75, foe_x - 10.75, wxz.x) * smoothstep(0.50, 0.68, small);
	float seam = max(shade * (1.0 - sk), smoothstep(0.34, 0.15, m.g));
	ALBEDO = c * lit;
	EMISSION = c * emis + vec3(0.95, 0.40, 0.10) * hot * seam * 0.36;
}
