// The level trim on buildings (building_trim.gd), all of a building's solid pieces in one draw: gold, cloth and gems.
// COLOR.rgb is the paint as picked; COLOR.a says what it is: 1 gold, 0.5 a gem (its own light), 0 cloth, wood and plain paint.
// UV2.x: how far this corner sways (cloth, from the bar down), UV2.y: 1 on the crown, which floats.
// Lit mostly by itself so it stays bright in the shade of its neighbours.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;

instance uniform float calm = 0.0;   // 1: Calm effects, nothing moves
varying vec3 wn;
varying vec3 wp;

#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

void vertex() {
	float t = TIME * (1.0 - calm);
	float s = MODEL_MATRIX[3].x * 1.7 + MODEL_MATRIX[3].z * 2.3;
	VERTEX.x += UV2.x * 0.05 * sin(t * 2.1 + s + VERTEX.y * 5.0);
	VERTEX.z += UV2.x * (0.03 + 0.05 * sin(t * 2.7 + s + VERTEX.y * 7.0));
	VERTEX.y += UV2.y * 0.035 * sin(t * 1.8 + s);
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 n = normalize(wn) * (FRONT_FACING ? 1.0 : -1.0);
	float l = clamp(dot(n, normalize(vec3(-0.35, 0.8, 0.5))) * 0.5 + 0.5, 0.0, 1.0);
	vec3 c = COLOR.rgb;
	if (COLOR.a > 0.75) {
		// gold: brown in the shade, its own colour, pale on top, and a gleam passing over it now and then
		vec3 dark = c * vec3(0.42, 0.26, 0.12);
		vec3 pale = mix(c, vec3(1.0, 0.95, 0.6), 0.75);
		c = mix(mix(dark, c, smoothstep(0.3, 0.82, l)), pale, smoothstep(0.82, 0.93, l));
		float g = fract((wp.x + wp.z * 0.6 + wp.y * 0.5) * 0.16 - TIME * 0.22);
		c += vec3(1.0, 0.95, 0.7) * smoothstep(0.035, 0.0, abs(g - 0.5)) * 0.55 * (1.0 - calm);
	} else if (COLOR.a > 0.25) {
		c = mix(c * 0.72, mix(c, vec3(1.0), 0.65), smoothstep(0.25, 0.95, l));
	} else {
		c *= mix(0.5, 1.0, l) * (0.93 + 0.07 * sin(UV.x * 6.2832)) * (1.0 - 0.18 * UV.y);
	}
	c = lin(min(c, vec3(1.0)));
	ALBEDO = c * 0.25;
	EMISSION = c * 0.78;
}
