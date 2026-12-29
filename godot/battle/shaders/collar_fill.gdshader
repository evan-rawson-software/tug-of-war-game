shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://godot/battle/shaders/collar.gdshaderinc"
uniform vec3 team[18];            // light, shade and shadow of the left side's cloth, the right's, and each co-op player's (ink.gd cloth())
uniform vec3 rim[6];              // the rims' metal on each side: gold, pale where the cloth is orange
varying vec3 vN;
varying vec3 vP;
varying vec4 vC;
varying flat float flags;
varying flat float kind;
varying vec3 vA;
varying flat float gap;           // how far apart the paws stand, in half bands
#define PAWS 6.0

void vertex() {
	flags = INSTANCE_CUSTOM.w; vC = CUSTOM1; kind = UV.x; vP = VERTEX; vA = CUSTOM0.xyz;
	gap = 3.1416 * (INSTANCE_CUSTOM.x + INSTANCE_CUSTOM.y) / PAWS / max(INSTANCE_CUSTOM.z, 0.001);
	mat3 m = mat3(MODEL_MATRIX);
	VERTEX = collar(VERTEX, CUSTOM0.xyz, INSTANCE_CUSTOM, UV.x, m, TIME);
	vec3 n = NORMAL;
	if (UV.x > 0.5) { vec3 up = normalize(transpose(m) * vec3(0.0, 1.0, 0.0)); vec3 z = normalize(cross(vec3(1.0, 0.0, 0.0), up) + vec3(0.0, 0.0, 0.001)); n = cross(up, z) * n.x + up * n.y + z * n.z; }
	vN = m * n;
}

// a paw print round (0, 0), about 1 high
float paw(vec2 q) {
	float d = length(q / vec2(0.36, 0.28) - vec2(0.0, -0.75));
	d = min(d, length((abs(q) * vec2(1.0, sign(q.y)) - vec2(0.36, 0.06)) / vec2(0.13, 0.17)));
	return min(d, length((vec2(abs(q.x), q.y) - vec2(0.15, 0.32)) / vec2(0.13, 0.18)));
}

void fragment() {
	if (mod(floor(flags / 8.0), 2.0) > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	float k = dot(normalize(vN), normalize(vec3(-0.52, 0.70, 0.50)));
	int shade = k < 0.02 ? 1 : 0;
	vec3 c = vC.rgb;
	if (vC.a < 0.0) {
		c = team[int(mod(flags, 8.0)) * 3 + shade];
		if (k > 0.92) c = mix(c, vec3(1.0), 0.14);
		vec2 q = vec2((fract(atan(vA.x, vA.z) / 6.2832 * PAWS) - 0.5) * gap, vP.y) / 1.15; if (paw(q) < 1.0) c = mix(CREAM, INK, shade == 1 ? 0.25 : 0.0);
	} else {
		if (kind < 0.5) c = rim[int(mod(flags, 8.0))];
		if (shade == 1) c = mix(c, vec3(0.45, 0.16, 0.04), 0.52);
		else if (k > 0.84) c = mix(c, vec3(1.0), 0.6);
		if (kind > 0.5) {          // the bell's slits, a hole at the end of each
			vec3 q = vP / 1.45 + vec3(0.0, 1.0, 0.0);
			float w = min(abs(q.x), abs(q.z)); float side = max(abs(q.x), abs(q.z));
			if ((q.y < 0.22 && w < 0.1) || (length(vec2(w, q.y - 0.22)) < 0.2 && side > 0.3)) c = INK;
		}
	}
	ALBEDO = ink_out(c, OUTPUT_IS_SRGB);
}
