// Team cloth: hangs from its top edge (UV.y 0) and stirs. COLOR.r: whose it is (0 yours, 1 the enemy's), g: the pale border, b: how lit.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform vec3 mine : source_color = vec3(0.24, 0.44, 0.84);
uniform vec3 theirs : source_color = vec3(0.80, 0.27, 0.22);
uniform vec3 border : source_color = vec3(0.91, 0.85, 0.71);
uniform float calm = 0.0;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
void vertex() {
	float k = UV.y * UV.y;
	float w = sin(TIME * 1.5 + UV.y * 3.5 + VERTEX.x * 1.3 + VERTEX.z) * 0.10 + sin(TIME * 2.3 + UV.y * 6.0) * 0.03;
	VERTEX += NORMAL * w * k * mix(1.0, 0.15, calm);
}
void fragment() {
	vec3 c = mix(COLOR.r > 0.5 ? theirs : mine, border, COLOR.g * 0.75) * COLOR.b;
	float g = texture(noise, UV * vec2(0.5, 1.0)).b;
	c *= mix(0.75, 1.15, g) * mix(1.1, 0.8, UV.y);
	float fold = 0.88 + 0.12 * sin(UV.x * 15.0 + UV.y * 1.5);
	ALBEDO = clamp(c * fold * 0.7, 0.0, 1.0);
	EMISSION = clamp(c * fold * 0.22, 0.0, 1.0);
}
