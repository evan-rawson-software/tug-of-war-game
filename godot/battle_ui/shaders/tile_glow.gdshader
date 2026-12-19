// A board tile lit up: a glowing border and a soft fill that breathe (the tiles a building fits on, the ghost's
// footprint, the controller's cursor), or a dashed gold border (a tile that opens next round).
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform vec4 col : source_color = vec4(1.0, 0.85, 0.45, 1.0);
uniform float fill = 0.15;
uniform float edge = 0.6;
uniform float pulse = 0.5;
uniform float dash = 0.0;

void fragment() {
	vec2 q = abs(UV - 0.5) * 2.0;
	float d = 1.0 - max(q.x, q.y);              // 0 at the edge, 1 in the middle
	float rim = smoothstep(0.16, 0.0, d);
	float corner = step(0.62, min(q.x, q.y));
	if (dash > 0.5) {
		rim *= corner;
	}
	float a = rim * edge * (0.65 + 0.35 * pulse) + fill * (0.6 + 0.4 * pulse) * (1.0 - rim);
	ALBEDO = col.rgb * a;
	ALPHA = 1.0;
}
