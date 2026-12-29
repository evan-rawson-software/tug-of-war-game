// The shaft of light over a unit that comes up in the middle of a fight (godot/battle/entrances.gd): it stands over the crowd, flat and
// hard-edged, and thins to a line. Its foot is at the instance's place; it turns about itself to face the camera.
// COLOR: whose it is; INSTANCE_CUSTOM.x: how far along (0 to 1).
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
varying flat vec4 cu;
varying flat vec4 col;

void vertex() {
	cu = INSTANCE_CUSTOM; col = COLOR;
	vec3 at = MODEL_MATRIX[3].xyz; float w = length(MODEL_MATRIX[0].xyz); float h = length(MODEL_MATRIX[1].xyz);
	vec3 to = CAMERA_POSITION_WORLD - at; vec2 g = normalize(to.xz + vec2(1e-4, 0.0));
	float up = 1.0 - pow(1.0 - min(1.0, cu.x * 4.0), 3.0);
	vec3 q = at + vec3(g.y, 0.0, -g.x) * VERTEX.x * w + vec3(0.0, (VERTEX.y + 0.5) * h * up, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(q, 1.0);
}

void fragment() {
	float x = abs(UV.x * 2.0 - 1.0); float y = 1.0 - UV.y; float k = cu.x;
	float wide = (1.0 - smoothstep(0.25, 1.0, k)) * (1.0 - 0.45 * y);
	float aa = fwidth(x) + 0.004;
	float in_ = smoothstep(wide + aa, wide - aa, x); float core = smoothstep(wide * 0.38 + aa, wide * 0.38 - aa, x);
	float top = 1.0 - smoothstep(0.55, 1.0, y);
	ALBEDO = ink_out(mix(col.rgb, mix(col.rgb, vec3(1.0), 0.72), core), OUTPUT_IS_SRGB);
	ALPHA = in_ * top * col.a * (0.55 + 0.35 * core);
}
