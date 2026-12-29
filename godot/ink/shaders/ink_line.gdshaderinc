// The pen line: the model again, a step larger along its smoothed normals, seen from inside. Heavier on the side away from the light.
#include "res://godot/ink/shaders/ink_head.gdshaderinc"
uniform float px = 2.7;      // its width in pixels on a picture 1000 high, and the least and the most in the model's metres
uniform float mn = 0.0035;
uniform float mx = 0.022;

void vertex() {
	float t = ink_time(TIME); vP = CUSTOM0.xyz; vC = COLOR; vPl = ink_plain(ink_slot(UV.x));
#ifdef BUILDING
	vP = VERTEX;
#endif
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 n = normalize(NORMAL);   // OpenGL gives every point of a skinned model the same tangent: lines would swell one way, over the cloth
#else
	vec3 n = normalize(TANGENT);
#endif
	float s = length(MODEL_MATRIX[1].xyz);
	float d = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
	float w = clamp(px * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / s, mn, mx) * UV.y * 4.0;
	if (PROJECTION_MATRIX[3][3] > 0.5) w = clamp(px * 2.0 / (abs(PROJECTION_MATRIX[1][1]) * 1000.0) / s, mn, mx) * UV.y * 4.0;
	vec3 wn = normalize(mat3(MODEL_MATRIX) * n);
	w *= 1.0 - 0.45 * dot(wn, normalize(vec3(-0.52, 0.70, 0.30))); w *= 1.0 + 0.35 * (vnoise(vP * 14.0 + floor(t * 3.0) * 0.7) - 0.5);
	VERTEX = ink_move(VERTEX, vP, floor(vPl), COLOR, t, 1.0) + n * w;
}
void fragment() {
	float p = floor(vPl); float burn;
	if (fx.z > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	if (ink_gone(vP, burn) || ink_torn(p, vC.a, vP, 1.07)) discard;
	ALBEDO = ink_out(isP(p, 5.0) || isP(p, 6.0) || isP(p, 12.0) ? elI : INK, OUTPUT_IS_SRGB);
}
