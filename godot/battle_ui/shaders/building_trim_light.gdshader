// The light in a building's level trim (building_trim.gd), all of it in one draw. UV2.x says which:
// 1 the curtain standing on the base's rim (UV.x along the rim in tiles, UV.y from its foot to its top),
// 2 the sunburst behind the crown and 3 a gem's lamp (both turned to the camera: VERTEX is their middle, UV the corner,
// UV2.y how big). Nothing flashes: it drifts and breathes slowly, and Calm effects holds it still.
shader_type spatial;
render_mode blend_mix, unshaded, cull_disabled, depth_draw_never, shadows_disabled;

instance uniform float calm = 0.0;
instance uniform float strength = 1.0;   // less on a base with many level 9 buildings

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	float t = TIME * (1.0 - calm);
	if (UV2.x > 1.5) {
		float s = MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 2.3;
		vec3 r = normalize(INV_VIEW_MATRIX[0].xyz); vec3 u = normalize(INV_VIEW_MATRIX[1].xyz); vec3 b = normalize(INV_VIEW_MATRIX[2].xyz);
		float k = length(MODEL_MATRIX[0].xyz);
		vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		if (UV2.x < 2.5) w.y += 0.035 * k * sin(t * 1.8 + s);
		w += (r * UV.x + u * UV.y) * UV2.y * k + b * k * (UV2.x < 2.5 ? -0.3 : 0.1);
		VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	}
}

float hash(float x) { return fract(sin(x * 91.7) * 4375.5); }

void fragment() {
	float t = TIME * (1.0 - calm);
	vec3 c = COLOR.rgb;
	float a = 0.0;
	if (UV2.x < 1.5) {
		float y = UV.y;
		float x = UV.x;
		// tongues of light of different heights that rise and sink, brightest at the rim, with sparks going up in it
		float h = 0.62 + 0.2 * sin(x * 5.0 + t * 0.9) + 0.14 * sin(x * 11.0 - t * 1.3);
		a = pow(clamp(1.0 - y / h, 0.0, 1.0), 0.9) * 0.9;
		float col = floor(x * 9.0);
		vec2 q = vec2(fract(x * 9.0) - 0.5, fract(y * 1.0 - t * (0.12 + 0.12 * hash(col)) + hash(col + 7.0)) - 0.5);
		float sp = smoothstep(0.3, 0.0, length(q * vec2(1.0, 5.0))) * (1.0 - y);
		a = max(a, sp * 0.95);
		c = mix(c, vec3(1.0), clamp(sp + smoothstep(0.16, 0.0, y) * 0.75, 0.0, 1.0));
	} else {
		float r = length(UV);
		if (UV2.x < 2.5) {
			float an = atan(UV.y, UV.x);
			float ray = 0.5 + 0.5 * cos(an * 10.0 + t * 0.5);
			float len = 0.82 + 0.18 * cos(an * 5.0 + t * 0.25);
			a = smoothstep(0.35, 0.75, ray + (0.5 - r) * 0.7) * smoothstep(len, len * 0.35, r) * 0.9;
			a = max(a, smoothstep(0.7, 0.1, r) * 0.85);
			c = mix(c, vec3(1.0, 1.0, 0.92), smoothstep(0.75, 0.0, r) * 0.7);
		} else {
			a = pow(clamp(1.0 - r, 0.0, 1.0), 2.0) * (0.75 + 0.12 * sin(t * 2.0 + UV2.y * 40.0));
			c = mix(c, vec3(1.0), smoothstep(0.35, 0.0, r) * 0.8);
		}
	}
	ALBEDO = lin(c);
	ALPHA = clamp(a, 0.0, 1.0) * strength;
}
