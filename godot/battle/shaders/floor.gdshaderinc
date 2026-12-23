// Shared by the road and the tower plazas: where a point is on the lane, what the mask says there, and how the paint
// changes from the player's end (pale, tended) to the enemy's (dark, burnt, embers in the joints).
uniform sampler2D mask : filter_linear, repeat_disable;       // tools/paint_floor.py: R paving, G painted light, B scorch, A puddle / moss
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec4 mask_box = vec4(-44.0, -18.0, 80.0, 36.0);       // x, z, width, depth in the world
uniform float foe_x = 26.75;     // where the enemy's tower stands: further off on co-op's longer lane
uniform float again = 0.0;       // how many times more the mask's middle comes on a longer lane (battle_field.gd _place_floor)
uniform float lit = 0.66;
uniform float emis = 0.10;
const vec3 COOL = vec3(0.86, 0.97, 1.12);      // takes back some of the sun's orange
varying vec2 wxz;

vec4 mask_at(vec2 p) {
	return texture(mask, (p - mask_box.xy) / mask_box.zw);
}

// The mask covers solo's lane. Past its sides and in the middle of a longer lane a part of it comes again, moved by whole
// repeats of the paving (flagstone.png), so each stone's edge still falls on a stone, and eased from one part to the next
const vec2 PAVING = vec2(20.48, 10.24);
const float MID = 10.0;
vec4 mask_along(vec2 p) {
	if (again < 0.5) return mask_at(p);
	float j = clamp(round((p.x - MID) / PAVING.x), 0.0, again - 1.0);
	float w = smoothstep(-2.0, 2.0, p.x - MID - j * PAVING.x);
	return mix(mask_at(p - vec2(j * PAVING.x, 0.0)), mask_at(p - vec2((j + 1.0) * PAVING.x, 0.0)), w);
}

vec4 mask_wide(vec2 p) {
	vec4 m = mask_along(p);
	float w = smoothstep(15.5, 17.0, abs(p.y));
	return w > 0.0 ? mix(m, mask_along(p - vec2(0.0, sign(p.y) * PAVING.y)), w) : m;
}

vec4 floor_mask() {
	return mask_wide(wxz);
}

// 0 at the player's tower, 1 at the enemy's
float enemy_side() {
	return smoothstep(-22.0, foe_x - 0.75, wxz.x);
}

vec3 stone_paint(vec3 c, float side, float n) {
	c *= mix(vec3(1.04, 1.03, 1.02), vec3(0.80, 0.73, 0.72), side);
	return c * (0.88 + 0.24 * n);
}

vec3 burn(vec3 c, float scorch) {
	float g = dot(c, vec3(0.3, 0.59, 0.11));
	return mix(c, vec3(g) * vec3(0.56, 0.50, 0.49), scorch * 0.80);
}

// ruts, craters and cracks, laid on in flat dabs rather than a soft blur (h: the paint's own height breaks their edges)
vec3 painted_light(vec3 c, float g, float h) {
	float l = g * 2.0 - 1.0;
	float rough = (h - 0.45) * 0.10;
	float dark = smoothstep(0.05, 0.13, -l + rough) * 0.20 + smoothstep(0.17, 0.25, -l + rough) * 0.14 + smoothstep(0.35, 0.80, -l) * 0.36;
	float pale = smoothstep(0.06, 0.16, l + rough) * 0.20;
	return c * (1.0 - dark * vec3(0.94, 1.0, 1.0) + pale * vec3(1.0, 0.92, 0.78));
}
