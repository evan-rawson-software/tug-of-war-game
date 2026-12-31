// Ink Legend (docs/ink-legend.md): flat colour in hard steps, solid ink shadows, pen lines of varying weight. One look for every unit, building and
// tower. A vertex says what it is made of: UV.x its palette slot (strokes.py PAL), UV.y its line weight, COLOR (ambient occlusion, edge, a number of its
// part, and a value of its own: how far down a cloth, how near the heart of a flame). CUSTOM0 is its place at rest, TANGENT its smoothed normal.
// All colours here are sRGB as picked; ink_out() hands the renderer what comes out as that colour after its tone curve and grading.
uniform vec3 team; uniform vec3 teamD; uniform vec3 teamK;
uniform vec3 fac; uniform vec3 facD; uniform vec3 facK;   // a building's roofs, and its cloth unless that is its banner (team_cloth): its faction's colour (ink.gd FACTIONS)
uniform float team_cloth = 1.0;
uniform vec3 met; uniform vec3 metD; uniform vec3 metH;
uniform vec3 el; uniform vec3 elD; uniform vec3 elH; uniform vec3 elI;
uniform vec3 pal[48];       // slots 16 to 31: light, middle, dark
uniform float eid = 5.0;    // the element, 0 to 6
uniform float rar = 0.0;    // rarity, 0 to 2
uniform float lev = 0.0;    // how far the element has taken hold, 0 to 2
uniform float rol = 1.0;    // the finish: 0 worn, 1 good, 1.5 a top roll, 2 flawless
uniform float motion = 1.0; // 0 with Calm effects
// What happens to one unit. The simple (OpenGL) renderer has room for only 256 instances with these and leaves out the bodies past that, so there units are
// drawn by the PLAIN shaders and get the numbers through a material of their own (ink.gd feel()). Buildings, towers and still figures never need them
#if defined(BUILDING)
const vec4 fx = vec4(0.0); const vec4 look = vec4(0.0);
#elif defined(PLAIN)
uniform vec4 fx = vec4(0.0); uniform vec4 look = vec4(0.0);
#else
instance uniform vec4 fx = vec4(0.0);   // x: struck flash, y: frozen, z: cloaked, w: blow pulse
instance uniform vec4 look = vec4(0.0); // x: burning away
#endif
varying vec3 vP; varying vec3 vN; varying vec4 vC; varying float vPl; varying vec3 vW;

#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
#define GOLD vec3(1.0, 0.761, 0.165)     // (ink.gd METAL[2])
#define GOLD_D vec3(0.659, 0.349, 0.059)
#define GOLD_H vec3(1.0, 0.953, 0.706)
bool isE(float n) { return abs(eid - n) < 0.5; }
bool isP(float p, float n) { return abs(p - n) < 0.5; }
// a corner's slot. Two more than strokes.py has, 33 and 34 (building_trim.gd): cloth and field that are the side's colour whatever the building's are
float ink_slot(float u) { return floor(u * 32.0) + 0.5; }
float ink_plain(float s) { return s > 34.0 ? 13.5 : s > 33.0 ? 3.5 : s; }
float ink_time(float t) { return floor(t * motion * 8.0) / 8.0; } // drawn eight times a second

float h31(vec3 p) { p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p) {
	vec3 i = floor(p); vec3 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
vec3 foil(float h) { h = fract(h) * 6.0; return h < 1.0 ? vec3(1.0, 0.62, 0.74) : h < 2.0 ? vec3(1.0, 0.86, 0.5) : h < 3.0 ? vec3(0.62, 0.97, 0.72) : h < 4.0 ? vec3(0.52, 0.88, 1.0) : h < 5.0 ? vec3(0.72, 0.66, 1.0) : vec3(1.0); }
vec3 prism(float h) { h = fract(h) * 5.0; return h < 1.0 ? vec3(0.27, 0.94, 0.70) : h < 2.0 ? vec3(1.0) : h < 3.0 ? vec3(1.0, 0.50, 0.78) : h < 4.0 ? vec3(0.40, 0.62, 1.0) : vec3(0.74, 1.0, 0.86); }

// where things move: cloth sways by its hem, flames lick, loose pieces bob
vec3 ink_move(vec3 pos, vec3 rest, float pl, vec4 c, float time, float amp) {
	float rb = c.b * 6.28318;
	if (isP(pl, 3.0) || isP(pl, 4.0) || isP(pl, 23.0) || isP(pl, 24.0)) { float s = c.a * c.a; pos += vec3(sin(time * 1.15 + rest.y * 3.5), 0.35 * sin(time * 1.4 + rest.x * 5.0), cos(time * 0.95 + rest.x * 4.0)) * 0.022 * s * amp; }
	if (isP(pl, 12.0)) pos.y += sin(time * 1.25 + rb) * 0.03;
	if ((isP(pl, 5.0) || isP(pl, 12.0)) && isE(0.0)) pos.xz += vec2(sin(time * 3.1 + rest.y * 8.0 + rb), cos(time * 2.7 + rest.y * 7.0 + rb)) * 0.012;
	if (isP(pl, 5.0) && isE(4.0)) pos.xz += vec2(sin(time * 1.3 + rest.y * 5.0), cos(time * 1.1 + rest.y * 4.0)) * 0.010;
	return pos;
}
bool ink_torn(float p, float f, vec3 P, float edge) {
	if (rol > 0.5 || f < 0.55 || !(isP(p, 3.0) || isP(p, 4.0) || isP(p, 23.0) || isP(p, 24.0))) return false;
#ifdef BUILDING
	float z = abs(fract(P.x * 13.0 + P.z * 11.0) - 0.5) * 2.0; return f + 0.38 * z * z + 0.12 * vnoise(P * vec3(17.0, 3.0, 17.0)) > edge;
#else
	float z = abs(fract(P.x * 4.1 + P.z * 3.1) - 0.5) * 2.0; return f + 0.38 * z * z + 0.12 * vnoise(P * vec3(6.0, 1.0, 6.0)) > edge;
#endif
}
// burning away into its element: true where it is gone, k the glowing edge
bool ink_gone(vec3 P, out float k) {
	k = 0.0;
	if (look.x <= 0.0) return false;
	float n = vnoise(P * 9.0) * 0.6 + vnoise(P * 21.0) * 0.4; float e = look.x * 1.15 - 0.05;
	k = step(n, e + 0.09); return n < e;
}
