// The stream, painted: UV.x across (-1..1), UV.y along (world units), COLOR.r how steep it falls, g still (the pool), b foam. 4 texture reads a pixel
shader_type spatial;
render_mode specular_disabled, ambient_light_disabled, cull_disabled;
#include "res://godot/battle/lands/painted/common.gdshaderinc"
varying vec3 vc;
void vertex() { wp = VERTEX; wn = NORMAL; vc = COLOR.rgb; land = lie(VERTEX.xz); }
void fragment() {
	float fall = vc.r; float sp = mix(mix(0.55, 0.12, vc.g), 3.4, fall);
	vec2 u = vec2(UV.x * mix(0.17, 0.55, fall), UV.y * mix(0.10, 0.045, fall) - TIME * sp * mix(0.10, 0.12, fall));
	float a = texture(brush, u.yx).b; float b = texture(brush, u.yx * vec2(1.7, 2.3) + 0.31).b; float k = smoothstep(0.1, 0.4, fall);
	vec3 deep = lin(vec3(0.175, 0.250, 0.255)); vec3 midc = lin(vec3(0.270, 0.375, 0.350)); vec3 pale = lin(vec3(0.470, 0.545, 0.470)); vec3 foam = lin(vec3(0.86, 0.85, 0.74));
	a = mix(a, texture(brush, vec2(UV.y * 0.035 - TIME * 0.26, UV.x * 0.20)).r, k); b = mix(b, texture(brush, vec2(UV.y * 0.05 - TIME * 0.33, UV.x * 0.34 + 0.4)).r, k);
	float t = a * 0.42 + b * 0.30 + (1.0 - abs(UV.x)) * 0.22 + fall * 0.35;
	vec3 c = mix(deep, midc, smoothstep(0.22, 0.62, t)); c = mix(c, pale, smoothstep(0.66, 0.78, t) * 0.55);
	c = mix(c, deep * 0.6, smoothstep(0.35, 0.85, abs(UV.x)) * 0.55 * (1.0 - fall));
	c = mix(c, foam, max(smoothstep(0.12, 0.0, abs(abs(UV.x) - 0.80 + (b - 0.5) * 0.22)) * smoothstep(0.42, 0.55, a) * 0.55, fall * smoothstep(0.42, 0.66, a * 0.7 + b * 0.5) * 0.92));
	c = mix(c, foam, smoothstep(0.42, 0.60, vc.b + (a - 0.5) * 0.9 + (b - 0.5) * 0.5) * 0.85);
	ndl = 0.9 * mix(1.0, sky(wp.xz, land.w), 0.7); c_lit = c; c_sh = c * vec3(0.42, 0.46, 0.60) + VIOLET * 0.12;
	if (ON_MAP) EMISSION += c_lit * 0.8;
	ALBEDO = vec3(1.0);
}
#include "res://godot/battle/lands/painted/light.gdshaderinc"
