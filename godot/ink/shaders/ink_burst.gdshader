// The burst at a new unit's feet (godot/battle/entrances.gd): a jagged star of flat colour with a pen line, which opens from its middle until
// only its points are left. COLOR: whose it is; INSTANCE_CUSTOM: how far along (0 to 1), its turn, and 1 for a ring of fire, 2 for a gold rim.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
varying flat vec4 cu;
varying flat vec4 col;

void vertex() { cu = INSTANCE_CUSTOM; col = COLOR; }

void fragment() {
	vec2 p = UV * 2.0 - 1.0 + 1e-4;
	float r = length(p); float k = cu.x; float aa = fwidth(r) * 1.2 + 0.002;
	float an = (atan(p.y, p.x) + cu.y) / TAU;
	float n = 13.0; float i = floor(an * n); float tri = 1.0 - abs(fract(an * n) - 0.5) * 2.0;
	float ln = 0.55 + 0.45 * fract(sin(mod(i, n) * 12.9898 + cu.y) * 43758.5);         // its points are not all as long
	float grow = 1.0 - pow(1.0 - min(1.0, k * 2.2), 3.0);
	float outer = grow * (0.56 + 0.38 * tri * ln);
	float inner = 0.90 * smoothstep(0.12, 1.0, k) * (0.62 + 0.38 * tri * ln);
	float d = max(r - outer, inner - r);                                                 // below 0 inside
	float line = 0.035;
	float on = smoothstep(aa, -aa, d - line * 0.5); float in_ = smoothstep(aa, -aa, d + line * 0.5);
	vec3 c = col.rgb;
	if (cu.z > 0.5 && cu.z < 1.5) c = mix(vec3(1.0, 0.86, 0.35), c, step(0.42, (r - inner) / max(0.01, outer - inner)));
	if (cu.z > 1.5) c = mix(vec3(1.0, 0.80, 0.22), c, step(0.45, (outer - r) / max(0.01, outer - inner)));
	ALBEDO = ink_out(mix(INK, c, in_), OUTPUT_IS_SRGB);
	ALPHA = on * col.a * (1.0 - smoothstep(0.86, 1.0, k));
}
