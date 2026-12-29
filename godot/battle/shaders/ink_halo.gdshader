// The light round a tower's crystal, cut from paper: a star of flat rays that turns and breathes, always square to the camera, behind the crystal.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
uniform vec3 col[4];                      // as picked (sRGB), for each player of a keep (ink_gem.gdshader)
uniform float pulse = 0.5;                // how far it reaches, 0 to 1
uniform float motion = 1.0;
varying flat int who;

void vertex() {
	who = clamp(int(INSTANCE_CUSTOM.x + 0.5), 0, 3);
	mat4 m = VIEW_MATRIX * MODEL_MATRIX; float s = length(MODEL_MATRIX[0].xyz); vec4 c = m * vec4(0.0, 0.0, 0.0, 1.0); vec4 p = c + vec4(VERTEX.xy * s, 0.0, 0.0);
	p.xyz += normalize(p.xyz) * (PROJECTION_MATRIX[3][3] > 0.5 ? 0.0 : 0.9 * s); if (PROJECTION_MATRIX[3][3] > 0.5) p.z -= 0.9 * s;
	POSITION = PROJECTION_MATRIX * p;
}
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float t = floor(TIME * motion * 8.0) / 8.0; float r = length(p); float aa = fwidth(r) + 0.004;
	float a = atan(p.y, p.x) + t * 0.10; float n = 10.0; float i = floor(a / TAU * n + 0.5); float d = abs(a - i * TAU / n) * r;
	float far = (mod(i, 2.0) < 0.5 ? 0.94 : 0.66) * (0.80 + 0.28 * pulse) + 0.05 * sin(i * 2.7 + t * 2.0);
	float ray = smoothstep(aa, -aa, d - 0.075 * (1.0 - r / far)) * step(r, far) * step(0.30, r);
	ALBEDO = ink_out(mix(col[who], vec3(1.0), 0.35), OUTPUT_IS_SRGB); ALPHA = ray * 0.95;
}
