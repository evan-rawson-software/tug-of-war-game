// The rarity pieces (unit_looks.gd): polished silver or gold, painted as three bands of light by where a face points,
// with a slow glint sweeping up the gold ones. COLOR.g * 8 is the power stage a piece needs to show.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;

uniform vec3 dark : source_color;
uniform vec3 mid : source_color;
uniform vec3 light : source_color;
uniform float glint = 0.0;
uniform float motion = 1.0;
uniform vec4 look = vec4(0.0); // x: stage, y: energy strength, z: dissolve, w: tier
varying float hy;

void vertex() {
	if (look.w < 0.5) VERTEX = vec3(0.0);
	hy = VERTEX.y + VERTEX.x * 0.6;
}

void fragment() {
	vec3 n = normalize(NORMAL);
	vec3 up = normalize((VIEW_MATRIX * vec4(-0.3, 1.0, 0.45, 0.0)).xyz);
	float k = dot(n, up) * 0.5 + 0.5;
	float fr = pow(1.0 - clamp(abs(dot(n, VIEW)), 0.0, 1.0), 2.0);
	vec3 c = mix(dark, mid, smoothstep(0.12, 0.5, k));
	c = mix(c, light, smoothstep(0.66, 0.92, k) * 0.85 + fr * 0.35);
	float g = fract(TIME * 0.22 * motion - hy * 0.35);
	c += light * smoothstep(0.93, 0.98, g) * smoothstep(1.0, 0.98, g) * glint * motion * 0.8;
	if (look.z > 0.0 && fract(sin(dot(floor(FRAGCOORD.xy / 2.0), vec2(12.98, 78.23))) * 43758.5) < look.z) discard;
	ALBEDO = c * 0.45;
	EMISSION = c * 0.52;
}
