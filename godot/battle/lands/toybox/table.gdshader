// The table the playset stands on, and the room beyond: oak boards that go soft and pale with distance.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 room : source_color = vec3(0.80, 0.755, 0.70);
uniform float back = 0.0;        // how much deeper the playset is on a wider lane
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = mat2(vec2(0.985, 0.174), vec2(-0.174, 0.985)) * wp.xz;
	float away = smoothstep(26.0, 75.0, -wp.z - back + abs(wp.x) * 0.25);
	vec3 c = texture(tex, p / 34.0, away * 4.0).rgb;
	c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))) * vec3(1.06, 1.0, 0.93), c, 0.72) * 0.80;      // smoked oak: quieter than anything on the lane
	ALBEDO = mix(c, room, away * 0.55);
	ROUGHNESS = 0.46; SPECULAR = 0.4;
}
