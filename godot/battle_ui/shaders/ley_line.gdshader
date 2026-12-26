// The Ley Line battle twist: a still band of blue light along one row of the base, brightest along its middle and edges,
// and fainter over the tiles that aren't open yet.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;

uniform int tiles = 8;
uniform int open = 0;   // a bit for each open tile, from the left

void fragment() {
	float lit = ((open >> int(clamp(UV.x, 0.0, 0.999) * float(tiles))) & 1) == 1 ? 1.0 : 0.75;
	float v = abs(UV.y - 0.5) * 2.0;
	float ends = smoothstep(0.0, 0.03, UV.x) * smoothstep(1.0, 0.97, UV.x);
	float a = 0.30 + 0.75 * exp(-v * v * 40.0) + 0.7 * smoothstep(0.16, 0.0, abs(v - 0.93));
	ALBEDO = vec3(0.25, 0.75, 1.0) * a * ends * lit;
	ALPHA = 1.0;
}
