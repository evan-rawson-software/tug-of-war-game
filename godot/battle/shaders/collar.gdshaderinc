// The collar of a tamed unit (unit_collar.gd): one mesh, one instance for each unit. A corner is a part's own shape (VERTEX, times the
// collar's size, INSTANCE_CUSTOM.z) at its place round the neck (CUSTOM0, times half the neck's width and depth, INSTANCE_CUSTOM.xy).
// The instance's y runs along the neck, z to its front. INSTANCE_CUSTOM.w: whose it is (1 the red side, 2 to 5 a co-op player), 8 cloaked, and 16 times a number of the unit's own.
// UV.x: 0 the band, 1 the bell. CUSTOM1: a colour, or in a below 0 the side's.
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform float motion = 1.0;

vec3 collar(vec3 v, vec3 at, vec4 inst, float id, mat3 m, float time) {
	float s = inst.z; vec3 p = v * s + at * vec3(inst.x, 1.0, inst.y);
	if (id < 0.5) return p;
	float t = floor(time * motion * 12.0) / 12.0 + floor(inst.w / 16.0) * 0.7;
	vec3 up = normalize(transpose(m) * vec3(0.0, 1.0, 0.0));          // the bell hangs down, however the neck is held
	vec3 z = normalize(cross(vec3(1.0, 0.0, 0.0), up) + vec3(0.0, 0.0, 0.001)); vec3 x = cross(up, z);
	float q = 0.26 * sin(t * 5.0) * motion; v = vec3(cos(q) * v.x - sin(q) * v.y, sin(q) * v.x + cos(q) * v.y, v.z);
	return at * vec3(inst.x, 1.0, inst.y) + vec3(0.0, 0.0, 0.42 * s) + (x * v.x + up * v.y + z * v.z) * s;
}
