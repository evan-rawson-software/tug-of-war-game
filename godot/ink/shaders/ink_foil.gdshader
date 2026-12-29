// The border of a top roll: a die-cut edge round the whole figure, set back so that it shows only outside the silhouette. Gold for a top roll,
// holographic foil for a flawless one.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://godot/ink/shaders/ink_head.gdshaderinc"
uniform float px = 10.0;
uniform float mn = 0.012;
uniform float mx = 0.075;
uniform float back = 1.6;
uniform float flat_out = 0.0; // 1: none round flat drawn shapes (buildings)

void vertex() {
	float t = ink_time(TIME); vP = CUSTOM0.xyz; vPl = ink_plain(ink_slot(UV.x)); float s = length(MODEL_MATRIX[1].xyz);
	if (flat_out > 0.5) vP = VERTEX;
	float d = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float w = clamp(px * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / s, mn, mx); if (PROJECTION_MATRIX[3][3] > 0.5) w = clamp(px * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / s, mn, mx);
	if (flat_out > 0.5) w *= step(0.01, UV.y);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 n = normalize(NORMAL);   // as in ink_line.gdshaderinc
#else
	vec3 n = normalize(TANGENT);
#endif
	vec4 v = MODELVIEW_MATRIX * vec4(ink_move(VERTEX, vP, floor(vPl), COLOR, t, 1.0) + n * w, 1.0);
	POSITION = PROJECTION_MATRIX * v; vec4 q = PROJECTION_MATRIX * vec4(v.xy, v.z - back * s, 1.0); POSITION.z = q.z / q.w * POSITION.w;
}
void fragment() {
	float burn; if (ink_gone(vP, burn)) discard;
	if (fx.z > 0.5) discard;
	float h = vP.y * 0.55 + atan(vP.x, 0.6 + abs(vP.z)) * 0.22 + ink_time(TIME) * 0.10;
	ALBEDO = ink_out(rol > 1.75 ? mix(foil(floor(h * 12.0) / 12.0), vec3(1.0), 0.25) : fract(h * 6.0) < 0.5 ? vec3(1.0, 0.72, 0.20) : vec3(1.0, 0.86, 0.45), OUTPUT_IS_SRGB);
}
