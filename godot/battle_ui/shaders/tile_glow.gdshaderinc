// The tile glow's uniforms and fragment, shared by tile_glow.gdshader and tile_glow_top.gdshader.

uniform vec4 col : source_color = vec4(1.0, 0.85, 0.45, 1.0);
uniform float fill = 0.15;
uniform float edge = 0.6;
uniform float pulse = 0.5;
uniform float dash = 0.0;
uniform float cross = 0.0;

void fragment() {
	vec2 q = abs(UV - 0.5) * 2.0;
	float d = 1.0 - max(q.x, q.y);              // 0 at the edge, 1 in the middle
	float rim = smoothstep(0.16, 0.0, d);
	float corner = step(0.62, min(q.x, q.y));
	if (dash > 0.5) {
		rim *= corner;
	}
	float a = rim * edge * (0.65 + 0.35 * pulse) + fill * (0.6 + 0.4 * pulse) * (1.0 - rim);
	float dx = min(abs(UV.x - UV.y), abs(UV.x + UV.y - 1.0));
	float inner = step(max(q.x, q.y), 0.62);
	a += cross * smoothstep(0.09, 0.045, dx) * inner * (2.2 + 0.6 * pulse);
	ALBEDO = col.rgb * a;
	ALPHA = 1.0;
}
