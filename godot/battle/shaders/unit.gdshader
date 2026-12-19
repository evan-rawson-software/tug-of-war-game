// Battle units: the painted texture shows mostly as its own light (like the browser demo's unit-models.js), a little
// sun and sky on top; team cloth takes the team colour, glow parts the element colour; hit flash, frozen tint and the
// cloak's dither come per unit (instance uniforms).
shader_type spatial;
render_mode cull_back, diffuse_lambert, specular_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform int kind = 0; // 0 painted body, 1 team cloth, 2 glow
uniform float lit = 0.62;
uniform float emis = 0.42;
uniform float rim = 0.22;
instance uniform vec3 team_col = vec3(1.0);
instance uniform vec3 elem_col = vec3(1.0);
instance uniform vec4 fx = vec4(0.0); // x: struck flash, y: frozen, z: cloaked, w: blow pulse

void fragment() {
	if (fx.z > 0.5 && mod(floor(FRAGCOORD.x) + floor(FRAGCOORD.y), 2.0) < 1.0) discard;
	vec3 base = texture(tex, UV).rgb;
	if (kind == 1) base *= team_col;
	vec3 e;
	if (kind == 2) {
		base *= elem_col;
		ALBEDO = vec3(0.0);
		e = base * (1.2 + 0.9 * fx.w) + vec3(0.1 + 0.4 * fx.w);
	} else {
		ALBEDO = base * lit;
		float fr = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
		e = base * emis + vec3(1.0, 0.84, 0.6) * pow(fr, 2.6) * rim;
	}
	ALBEDO = mix(ALBEDO, vec3(0.5, 0.75, 0.95), fx.y * 0.55);
	e = mix(e, vec3(0.25, 0.45, 0.6), fx.y * 0.5);
	// a short warm flash when struck: kept light, since a unit under steady fire is struck many times a second
	ALBEDO *= 1.0 - fx.x * 0.3;
	EMISSION = mix(e, vec3(1.0, 0.9, 0.8), fx.x * 0.4);
}
