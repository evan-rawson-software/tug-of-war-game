// a thin column of smoke on a ribbon that turns to face the camera; UV.y 0 at its foot
shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 tint : source_color = vec3(0.42, 0.44, 0.47);
uniform float alpha = 0.8;
uniform float still = 0.0;
varying float ph;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; ph = fract(o.x * 0.37 + o.z * 0.21);
	float h = UV.y; vec3 at = o + vec3(5.5 * h * h + 0.8 * h, h * 11.0, 1.5 * h * h);
	at.x += sin(h * 6.0 - TIME * 0.5 * (1.0 - still) + ph * 6.0) * 0.45 * h;
	vec3 side = INV_VIEW_MATRIX[0].xyz;
	at += side * (UV.x - 0.5) * mix(0.7, 5.5, pow(h, 0.8));
	VERTEX = (inverse(MODEL_MATRIX) * vec4(at, 1.0)).xyz;
}
void fragment() {
	float w = 1.0 - abs(UV.x - 0.5) * 2.0;
	float n = texture(noise, vec2(UV.x * 0.35 + ph, UV.y * 0.8 - TIME * 0.045 * (1.0 - 0.8 * still))).b * 0.55 + texture(noise, vec2(UV.x * 0.16 + ph * 3.0, UV.y * 0.45 - TIME * 0.03 * (1.0 - 0.8 * still))).g * 0.6;
	float a = smoothstep(0.34, 0.80, n * (0.35 + 0.75 * smoothstep(0.0, 0.7, w)) + 0.12) * smoothstep(0.0, 0.5, w);
	a *= smoothstep(1.0, 0.35, UV.y) * smoothstep(0.0, 0.04, UV.y);
	ALBEDO = mix(tint * 0.55, tint * 1.5, UV.y); ALPHA = a * alpha;
}
