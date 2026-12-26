shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://godot/ink/shaders/ink_arrow.gdshaderinc"

void vertex() { part = UV; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); }
void fragment() {
	// three hard steps: lit, shade, ink shadow
	float l = dot(normalize(wn), normalize(vec3(-0.52, 0.70, 0.30))) - part.y * 0.7;
	vec3 a = vec3(0.659, 0.435, 0.259); vec3 b = vec3(0.427, 0.255, 0.161); vec3 c = vec3(0.165, 0.098, 0.125);     // ink.gd PAL wood
	if (part.x > 4.5) { a = vec3(1.0, 0.808, 0.243); b = vec3(0.82, 0.50, 0.12); c = vec3(0.40, 0.20, 0.10); }
	else if (part.x > 3.5) { a = mix(COLOR.rgb, vec3(1.0), 0.86); b = mix(COLOR.rgb, vec3(1.0), 0.62); c = mix(COLOR.rgb, vec3(1.0), 0.40); }
	else if (part.x > 2.5) { a = COLOR.rgb; b = mix(a * 0.62, INK, 0.10); c = mix(a * 0.34, INK, 0.25); }
	else if (part.x > 1.5) { a = vec3(0.93, 0.95, 0.98); b = vec3(0.50, 0.57, 0.68); c = vec3(0.27, 0.32, 0.42); }
	else if (part.x > 0.5) { a = vec3(0.30, 0.26, 0.36); b = vec3(0.19, 0.16, 0.24); c = INK; }
	ALBEDO = ink_out(l > 0.25 ? a : l > -0.45 ? b : c, OUTPUT_IS_SRGB);
}
