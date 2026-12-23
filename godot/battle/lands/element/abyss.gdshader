// Far below everything: a dusk sea of cloud in two storeys (cloud.png: R height, G moonlight, B open or in a crease), parted
// along a river of pale light that runs under the middle of the lane and lights the banks beside it.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform float veil = 0.0;                 // the Thick Fog twist
uniform vec3 veil_col : source_color = vec3(0.42, 0.50, 0.54);
uniform sampler2D noise : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D cloud : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 deep : source_color = vec3(0.075, 0.125, 0.18);
uniform vec3 shade : source_color = vec3(0.13, 0.20, 0.27);
uniform vec3 lit : source_color = vec3(0.36, 0.48, 0.54);
uniform vec3 dusk_shade : source_color = vec3(0.23, 0.185, 0.28);
uniform vec3 dusk_lit : source_color = vec3(0.60, 0.44, 0.50);
uniform vec3 river_a : source_color = vec3(0.62, 0.86, 0.80);
uniform vec3 river_b : source_color = vec3(0.92, 0.77, 0.78);
uniform vec2 under_lane = vec2(0.0);      // the place down here (in the world) that shows behind the middle of the lane
uniform vec3 rim : source_color = vec3(0.24, 0.28, 0.36);   // the air at the world's edge: the background's own colour
uniform float calm = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = wp.xz; float t = TIME * (1.0 - calm);
	vec2 q = p - under_lane;
	vec2 dir = normalize(vec2(0.62, -0.78));
	float along = dot(q, dir); float off = dot(q, vec2(-dir.y, dir.x));
	off += sin(along * 0.030 + 0.4) * 13.0 + sin(along * 0.071 + 1.3) * 4.5;
	float near_river = exp(-off * off * 0.0016);
	float halo = exp(-abs(off) * 0.040);
	float warm = smoothstep(-60.0, 90.0, q.x + 0.4 * q.y + 30.0);
	vec3 rv = mix(river_a, river_b, smoothstep(-35.0, 60.0, along));
	vec3 cs = mix(shade, dusk_shade, warm); vec3 cl = mix(lit, dusk_lit, warm);
	// the river: long threads of light
	float n2 = texture(noise, vec2(along * 0.010 - t * 0.012, off * 0.045)).r;
	float n3 = texture(noise, vec2(along * 0.017 - t * 0.021, off * 0.085 + 0.4)).r;
	float core = 1.0 - smoothstep(4.0, 17.0, abs(off));
	vec3 a = texture(cloud, p / 205.0 + t * vec2(0.0009, 0.0003)).rgb;
	vec3 col = mix(deep, cs, 0.10 + 0.30 * a.b) + rv * halo * 0.14;
	col = mix(col, rv * (0.20 + 0.50 * smoothstep(0.38, 0.75, n2) + 0.45 * smoothstep(0.52, 0.8, n3)), core);
	// the lower storey, a little sunk in blue
	float ma = smoothstep(0.0, 0.13, a.r - 0.17 - 0.62 * near_river);
	vec3 ca = mix(cs, cl, a.g * a.g * 0.60) * (0.62 + 0.5 * a.b);
	ca += rv * halo * (0.10 + 0.35 * (1.0 - ma)) ;
	// the upper one throws its shadow on it
	vec2 pb = p / 150.0 + t * vec2(0.0019, 0.0005) + vec2(0.31, 0.12);
	float shb = texture(cloud, pb - vec2(0.030, 0.020)).r;
	ca *= 1.0 - 0.42 * smoothstep(0.55, 0.75, shb);
	col = mix(col, ca, ma);
	vec3 b = texture(cloud, pb).rgb;
	float mb = smoothstep(0.0, 0.12, b.r - 0.60 - 0.5 * near_river);
	vec3 cb = mix(cs * 1.25, cl * 1.12, b.g) * (0.60 + 0.52 * b.b);
	col = mix(col, cb, mb * 0.95);
	col = mix(col, veil_col * (0.55 + 1.6 * dot(col, vec3(0.3, 0.5, 0.2))), veil);
	// seen from low down it runs out into the air, long before its edge or the camera's reach
	float drop = -(INV_VIEW_MATRIX * vec4(normalize(VERTEX), 0.0)).y;
	ALBEDO = clamp(mix(rim, col, smoothstep(0.27, 0.43, drop)), 0.0, 1.0);
}
