// The cut gems that circle over a unit or a building with a top roll (unit_looks.gd): the lit pips of its roll's frame,
// come off the card. One small mesh for each owner, moved here. INSTANCE_CUSTOM: x seed, y 1 for a flawless roll's
// rainbow, z how far out they circle, w how many. COLOR: their colour, its alpha how much they have come out.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, shadows_disabled;
uniform float motion = 1.0;
varying flat vec3 col;
varying flat float lit;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	float i = UV2.x; float n = INSTANCE_CUSTOM.w;
	float an = (i / n) * TAU + INSTANCE_CUSTOM.x * TAU + TIME * 0.8 * motion;
	vec3 o = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 w = o + vec3(cos(an) * INSTANCE_CUSTOM.z, 0.05 * sin(an * 2.0 + TIME * 1.6 * motion), sin(an) * INSTANCE_CUSTOM.z);
	float px = 2.0 * length((VIEW_MATRIX * vec4(w, 1.0)).xyz) / (abs(PROJECTION_MATRIX[1][1]) * 1080.0);
	float size = i + 0.5 > n ? 0.0 : max(0.13, px * 8.0) * COLOR.a;     // never smaller than about 10 pixels across
	float sp = TIME * 1.4 * motion + i * 1.7; float c = cos(sp); float s = sin(sp);
	vec3 p = VERTEX; p = vec3(p.x * c - p.z * s, p.y, p.x * s + p.z * c);
	vec3 nn = vec3(NORMAL.x * c - NORMAL.z * s, NORMAL.y, NORMAL.x * s + NORMAL.z * c);
	VERTEX = (VIEW_MATRIX * vec4(w + p * size, 1.0)).xyz;
	NORMAL = normalize(mat3(VIEW_MATRIX) * nn);
	col = INSTANCE_CUSTOM.y > 0.5 ? rainbow(i / n + TIME * 0.12 * motion, 0.55) : COLOR.rgb;
	// each cut face takes the light its own way
	lit = 0.8 + 0.42 * max(0.0, dot(nn, normalize(vec3(-0.35, 0.8, 0.5)))) + 0.55 * smoothstep(0.86, 1.0, dot(NORMAL, normalize(vec3(0.25, 0.35, 0.9))));
}

void fragment() {
	ALBEDO = lin(min(mix(col * lit, vec3(1.0), clamp(lit - 1.05, 0.0, 0.8)), vec3(1.0)));
}
