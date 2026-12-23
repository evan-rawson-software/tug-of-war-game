// The whole ground in one surface: the old paved road, the mud it is sinking into, banks, ditches, trampled straw. UV = x, z in the lane's own frame
// (0 is its middle). UV2.x = how far outside the fighting floor a point is (negative: inside). Texture packing: rg slope, b height, a a number per piece
// (paint.py). Texture reads: 5 on the road, 8 in its puddles, 5 in the fields, 9 at worst.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://godot/battle/lands/steel/seen.gdshaderinc"
uniform sampler2D cobble : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D yard : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D mud : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec2 walk = vec2(26.75, 5.95);             // half the lane's length and width
uniform vec4 base = vec4(-35.0, 0.0, 4.35, 4.35);  // the player's base: middle, half sizes
uniform vec2 burn = vec2(0.0);                     // half the scorched strip's size, 0 none: no water lies there
uniform vec2 shift = vec2(0.0);
uniform float water = -0.42;
uniform vec4 trail = vec4(10.0, 6.0, 0.62, 0.0);   // a cart track joining the road from the near side: x at the road, z there, slant, wobble
uniform float still = 0.0;
#include "res://godot/battle/lands/steel/clouds.gdshaderinc"
varying float wy;
varying vec3 wn;
varying vec3 clouds;
void vertex() { wy = VERTEX.y; wn = NORMAL; clouds = cloud_light(noise, UV, TIME * (1.0 - still)); }

float bell(float x, float w) { return exp(-x * x / (w * w)); }

void ground(vec2 p, float d, mat4 view, bool above, out vec3 albedo, out vec3 normal, out float rough, out float metal, out float spec, out float ao) {
	vec2 dx = dFdx(p), dy = dFdy(p);
	vec4 n1 = texture(noise, p / 47.0 + shift), n2 = texture(noise, p / 13.0 + shift.yx), n3 = texture(noise, p / 4.1);
	vec4 md = texture(mud, p / 9.6);
	float along = p.x * 26.75 / walk.x;            // as if the lane were solo's: 26.75 is the enemy's tower
	float foe = smoothstep(-6.0, 30.0, along);

	// ---- paving: setts across the road, rings round each tower
	vec2 q = p - vec2(sign(p.x) * walk.x, 0.0); float rq = length(q);
	float ring = step(rq, 5.02);
	vec4 cb = vec4(0.5, 0.5, 0.0, 0.5);
	if (d < 1.2) {
		vec2 pw = p + vec2(0.42 * sin(p.y * 0.34 + 1.0) + 0.30 * sin(p.y * 0.17 + p.x * 0.11), 0.38 * sin(p.x * 0.21) + 0.16 * sin(p.x * 0.53 + 2.0));      // the courses have sagged and drifted
		if (ring > 0.5) cb = textureGrad(yard, q / 10.4 + 0.5, dx / 10.4, dy / 10.4);
		else cb = textureGrad(cobble, pw / 12.8, dx / 12.8, dy / 12.8);
	}
	// how much of the paving is left: most of it at your end and in the yards, less toward the enemy; whole stretches sunk
	float keep = 0.62 + (n1.r - 0.5) * 1.5 + (n2.g - 0.5) * 1.1 - 0.12 * foe - 0.24 * bell(along - 1.0, 11.0) + 0.55 * smoothstep(8.0, 4.6, rq);
	keep -= smoothstep(-0.9, 0.5, d + (n3.b - 0.5) * 1.2) * 0.75 + 2.0 * smoothstep(0.0, 1.0, d);
	vec2 bq = abs(p - base.xy) - base.zw; float inbase = 1.0 - smoothstep(0.6, 2.2, max(bq.x, bq.y));
	keep = mix(keep, 0.42 + (n2.r - 0.5) * 1.2, inbase * step(p.x, -walk.x - 3.0));
	// two pairs of cart ruts that wander along the road
	float wa = (n1.g - 0.5) * 3.0; vec2 rz = vec2(p.y + 2.7 - wa, p.y - 2.5 - wa * 0.8); vec2 r1 = abs(rz) - 0.95;
	float deep = smoothstep(0.38, 0.66, n2.b) * 0.8 + 0.2; deep *= 1.0 - ring; deep *= smoothstep(0.6, -0.4, d) * (1.0 - inbase);
	vec2 rb = exp(-r1 * r1 / 0.05); float rut = max(rb.x, rb.y) * deep;
	float rutg = (rb.x * r1.x * sign(rz.x) + rb.y * r1.y * sign(rz.y)) * deep * 7.0;
	keep -= rut * 0.35;
	float mudh = 0.36 + (md.b - 0.5) * 0.5 - rut * 0.25;
	float up = cb.b * (1.0 - 0.95 * smoothstep(-0.10, 0.14, cb.a - keep));      // stones the mud has swallowed
	float k = smoothstep(-0.10, 0.10, up - mudh);
	float hgt = max(up, mudh + 0.22 * smoothstep(0.7, 0.2, keep));

	// ---- beyond the road: matted dead grass over mud
	float grass = smoothstep(0.36, 0.60, n1.b * 0.35 + n2.r * 0.40 + n3.g * 0.25 + 0.06 - 0.20 * smoothstep(1.6, 0.2, d) - 0.13 * foe);
	grass *= smoothstep(water + 0.05, water + 0.42, wy + (n3.b - 0.5) * 0.3) * smoothstep(0.55, 0.85, wn.y + (n3.r - 0.5) * 0.2);
	grass *= smoothstep(-0.2, 0.8, d + (n3.b - 0.5));
	float tk = p.y < trail.y ? 9.0 : (p.x - trail.x - (p.y - trail.y) * trail.z - 1.2 * sin(p.y * 0.25 + trail.w)) * 0.85;
	float track = smoothstep(2.1, 1.2, abs(tk) + (n3.b - 0.5) * 1.8) * step(0.0, p.y); float tr = bell(abs(tk) - 0.8, 0.22) * track;
	vec4 tf = vec4(0.5, 0.5, 0.42, 0.5);
	if (grass > 0.02) tf = textureGrad(turf, p / 8.0, dx / 8.0, dy / 8.0);
	grass = smoothstep(0.25, 0.75, grass + (tf.b - 0.42) * 0.9 * step(0.02, grass)) * (1.0 - track * 0.95);

	// ---- colours (linear)
	vec3 stone = mix(vec3(0.180, 0.192, 0.200), vec3(0.262, 0.270, 0.266), cb.a);
	stone = mix(stone, vec3(0.262, 0.246, 0.216), step(0.80, fract(cb.a * 7.3)) * 0.6);
	stone *= 0.93 + 0.18 * smoothstep(0.30, 0.70, md.b);
	stone *= (0.66 + 0.40 * cb.b) * (0.86 + 0.30 * n3.g) * (0.90 + 0.2 * n2.r);
	vec3 slime = mix(vec3(0.120, 0.117, 0.108), vec3(0.176, 0.171, 0.158), md.a) * (0.62 + 0.72 * md.b) * (0.80 + 0.4 * n2.g);
	vec3 dirt = mix(vec3(0.050, 0.042, 0.035), vec3(0.092, 0.077, 0.062), md.a) * (0.45 + 1.0 * md.b);
	float inroad = smoothstep(1.0, -0.8, d + (n2.b - 0.5) * 1.6 + (n3.b - 0.5) * 0.8);
	vec3 low = mix(dirt, slime, max(inroad, track * 0.42)) * (1.0 - 0.42 * rut - 0.30 * tr);
	vec3 straw = mix(vec3(0.046, 0.039, 0.027), vec3(0.172, 0.142, 0.092), tf.b * 1.15) * mix(vec3(0.80, 0.86, 0.80), vec3(1.10, 0.98, 0.86), tf.a) * (0.62 + 0.75 * n2.b);
	float ash = smoothstep(0.42, 0.72, foe * 0.55 + (n1.a - 0.5) * 0.9 + (n2.g - 0.5) * 0.5) * smoothstep(0.0, 1.5, d);
	straw = mix(straw, vec3(0.050, 0.045, 0.042) * (0.5 + 1.2 * tf.b), ash * 0.85); low = mix(low, low * 0.55, ash);
	vec3 col = mix(low, stone, k);
	col = mix(col, straw, grass);
	// the enemy's end has burnt before: soot on the stones round his tower, never so dark that a black outline is lost on it
	float soot = smoothstep(0.42, 0.78, smoothstep(13.0, 30.0, along) * 0.75 + (n2.g - 0.5) * 1.0 + (n3.r - 0.5) * 0.6);
	col *= mix(vec3(1.0), vec3(0.52, 0.46, 0.43), soot * smoothstep(1.5, -0.5, d));
	float ro = mix(mix(0.58, 0.40 - 0.16 * smoothstep(0.45, 0.65, n2.b), inroad), 0.46 - 0.20 * n3.g, k); ro = mix(ro, 0.92, grass);

	// ---- water lying in the ruts and hollows of the road
	float lie = smoothstep(0.60, 0.80, n2.a * 0.45 + n1.b * 0.30 + n3.a * 0.25 + rut * 0.17 + 0.03) * (1.0 - ring * 0.6);
	lie *= smoothstep(1.4, 0.2, d) * (1.0 - inbase * 0.8) * (1.0 - 0.35 * bell(along, 8.0) * bell(p.y * 5.95 / walk.y, 4.0));
	lie *= step(0.0, max(abs(p.x) - burn.x, abs(p.y) - burn.y));
	float pool = smoothstep(0.0, 0.10, lie * 1.05 - hgt);
	float damp = smoothstep(-0.34, 0.02, lie * 1.05 - hgt);
	// and the shore of the ditches
	float shore = smoothstep(0.30, 0.0, wy - water) * smoothstep(0.2, 1.0, d);
	damp = max(damp * inroad, shore);
	col *= 1.0 - 0.42 * damp; ro = mix(ro, 0.30, damp * 0.8);

	// ---- slopes
	vec2 g = mix((md.rg * 2.0 - 1.0) * 0.8 * mix(1.3, 0.75, inroad), (cb.rg * 2.0 - 1.0) * 0.62, k);
	g = mix(g, (tf.rg * 2.0 - 1.0) * 0.55, grass);
	g.y += rutg * 0.24 * (1.0 - k * 0.5);

	// ---- the light the clouds let through: the fight stands in it, the country round it lies under cloud
	float stage = 1.0 - 0.46 * smoothstep(0.0, 6.0, d) + 0.10 * bell(along - 1.0, 17.0) * smoothstep(1.0, -2.0, d);
	float soak = smoothstep(0.40, 0.68, n2.a * 0.5 + n1.g * 0.5) * inroad;      // broad wet stretches: darker, and they shine
	col *= 1.0 - 0.20 * soak; ro = mix(ro, 0.27, soak * 0.7);
	col *= 1.0 - 0.20 * smoothstep(-2.2, -0.2, d + (n3.r - 0.5) * 1.5) * inroad;
	col *= 1.0 + 0.36 * inroad * (1.0 - smoothstep(-0.6, 0.8, d));
	col *= stage * mix(mix(vec3(1.0), clouds, 0.14), clouds, smoothstep(-0.5, 4.0, d));
	col = mix(vec3(dot(col, vec3(0.3, 0.59, 0.11))), col, 0.86);
	metal = 0.0; spec = mix(0.5, 0.25, grass);
	// what still water mirrors: open sky, and the dark of clouds and trees. Where they fight it stays a mid grey, so a cream coat stands out on it
	if (pool > 0.0) {
		float t = TIME * (1.0 - 0.7 * still);
		vec2 rip = (textureLod(noise, p / 2.3 + vec2(t * 0.02, t * 0.013), 1.0).rg - 0.5) * 0.05;
		float sky = smoothstep(0.40, 0.66, textureLod(noise, p * vec2(0.045, 0.060) + rip * 0.15 + 0.37, 0.0).a * 0.75 + textureLod(noise, p * vec2(0.06, 0.10) + rip * 0.2, 0.0).r * 0.25);
		vec3 bright = mix(vec3(0.34, 0.38, 0.42), vec3(0.50, 0.55, 0.60), smoothstep(-1.5, 0.3, d));
		col = mix(col, above ? vec3(0.09, 0.11, 0.13) : mix(vec3(0.165, 0.188, 0.212), bright, sky), pool);
		g = mix(g, rip, pool);
		metal = above ? 0.0 : pool * 0.80; ro = mix(ro, 0.05, pool);
	}
	albedo = col; rough = ro;
	normal = normalize((view * vec4(normalize(normalize(wn) + vec3(g.x, 0.0, g.y)), 0.0)).xyz);
	ao = mix(1.0, 0.55 + 0.45 * smoothstep(0.0, 0.7, cb.b), k * (1.0 - pool));
}

void fragment() {
	if (wy < water - 0.14) { ALBEDO = seen(vec3(0.030, 0.028, 0.025), OUTPUT_IS_SRGB); ROUGHNESS = 0.9; }       // under water: it hides the rest
	else {
		vec3 c; vec3 n; float r; float m; float s; float a;
		ground(UV, UV2.x, VIEW_MATRIX, PROJECTION_MATRIX[3][3] > 0.5, c, n, r, m, s, a);
		ALBEDO = seen(c, OUTPUT_IS_SRGB); NORMAL = n; ROUGHNESS = r; METALLIC = m; SPECULAR = s; AO = a; AO_LIGHT_AFFECT = 0.35;
	}
}
