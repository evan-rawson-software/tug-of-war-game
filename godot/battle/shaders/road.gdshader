// The road (and anything else laid on the grass that fades out at its edge): as ground.gdshader, with the vertex
// alpha fading it into the grass.
// The field: painted grass in two sizes so the tiling never shows, broad patches of lighter and darker grass, and a
// warm haze far away. The road and the yards are drawn over it as their own meshes.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, depth_draw_opaque, cull_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise : filter_linear, repeat_enable;
uniform vec2 rep = vec2(48.0, 36.0);
uniform vec2 size = vec2(260.0, 200.0);
uniform vec3 light_patch = vec3(1.0, 0.98, 0.84);
uniform vec3 dark_patch = vec3(0.6, 0.7, 0.58);
uniform float lit = 0.62;
uniform float emis = 0.1;
uniform vec3 tint = vec3(0.86, 0.9, 0.8);
uniform float tex_scale = 1.0;
uniform float sat = 1.0;
varying vec2 wxz;

void vertex() {
	wxz = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}

void fragment() {
	vec2 uv = wxz * tex_scale;
	vec3 a = texture(tex, UV * rep + uv).rgb;
	vec3 b = texture(tex, (UV * rep + uv) * 0.37 + vec2(0.31, 0.17)).rgb;
	vec3 c = mix(a, b, 0.45);
	float n = texture(noise, wxz * 0.018).r;
	float n2 = texture(noise, wxz * 0.07 + vec2(0.5)).r;
	c *= mix(dark_patch, light_patch, smoothstep(0.3, 0.7, n));
	c *= 0.9 + 0.2 * n2;
	c *= tint;
	c = mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, sat);
	ALBEDO = c * lit;
	EMISSION = c * emis;
	ALPHA = COLOR.a;
}
