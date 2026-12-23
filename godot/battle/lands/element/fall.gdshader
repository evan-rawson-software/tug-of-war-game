// Light that spills off an island's lip and thins out on its way down.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
#include "res://godot/battle/lands/element/living.gdshaderinc"
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying flat float ph;
void vertex() { ph = COLOR.a; VERTEX.y += bob(ph, 0.0, TIME); }
void fragment() {
	float a = texture(noise, vec2(UV.x * 0.35 + ph, UV.y * 0.16 - TIME * 0.05)).b;
	float b = texture(noise, vec2(UV.x * 0.8 + ph, UV.y * 0.5 - TIME * 0.11)).r;
	float s = smoothstep(0.30, 0.75, a * 0.6 + b * 0.55);
	float edge = smoothstep(0.0, 0.3, UV.x) * (1.0 - smoothstep(0.7, 1.0, UV.x));
	ALBEDO = clamp(COLOR.rgb * COLOR.rgb * s * edge * (1.0 - smoothstep(0.1, 1.0, UV.y)) * smoothstep(0.0, 0.02, UV.y) * 0.75, 0.0, 0.8);
}
