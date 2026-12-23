// A little picture on the minimap (a tower): the ink line round it that the marks have too.
shader_type canvas_item;

uniform float line = 1.6;        // how thick, in the picture's pixels on screen
uniform float flash : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 s = vec2(dFdx(UV.x), dFdy(UV.y)) * line;
	float a = 0.0;
	for (int i = 0; i < 12; i++) {
		float t = float(i) * TAU / 12.0;
		a = max(a, texture(TEXTURE, UV + vec2(cos(t), sin(t)) * s).a);
	}
	vec3 col = mix(vec3(0.07, 0.043, 0.063), c.rgb / max(c.a, 0.001), c.a);
	COLOR = vec4(mix(col, vec3(1.0, 0.95, 0.85), flash * c.a * 0.7), max(a, c.a));
}
