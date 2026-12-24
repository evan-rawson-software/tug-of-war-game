// The placing ghost: a see-through hologram of the building's own model, in the state colour (green-gold where it
// fits, red where it doesn't), with a bright rim, fine scan lines, a light sweep rising through it and a soft pulse.
// A faint copy of the model's own paint shows through, so it still reads as that building.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;

uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform vec3 tint = vec3(1.0);
uniform vec4 col : source_color = vec4(0.78, 0.95, 0.5, 1.0);
uniform float base_y = 0.0;     // world height of the ghost's foot
uniform float height = 1.5;     // world height of the ghost
uniform float calm = 0.0;       // Calm effects: no pulse, sweep or crawl
uniform float strength = 1.0;   // the whole ghost's opacity (fades in)
uniform float ink = 0.0;        // 1: an Ink Legend model (docs/ink-legend.md), whose corners say what they are made of: UV.x its palette slot, COLOR.r light in the corners
varying vec3 wpos;
varying vec3 wn;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL;
}

void fragment() {
	vec3 paint = texture(tex, UV).rgb * tint;
	if (ink > 0.5) {   // in two flat steps, black where it is black
		float slot = floor(UV.x * 32.0); float l = dot(normalize(wn) * (FRONT_FACING ? 1.0 : -1.0), normalize(vec3(-0.52, 0.70, 0.50))) * 0.5 + 0.5;
		paint = vec3(slot < 0.5 || slot == 7.0 ? 0.05 : (slot == 3.0 || slot == 4.0 || slot == 13.0 ? 0.55 : 1.0) * (l > 0.6 ? 1.0 : l > 0.34 ? 0.6 : 0.22));
	}
	float lum = dot(paint, vec3(0.3, 0.59, 0.11));
	float facing = clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0);
	float rim = pow(1.0 - facing, 2.4);
	float t = TIME * (1.0 - calm);
	float h = clamp((wpos.y - base_y) / max(0.2, height), 0.0, 1.0);
	float scan = pow(0.5 + 0.5 * sin(wpos.y * 46.0 - t * 5.0), 8.0);
	float s = fract(t * 0.45) * 1.4 - 0.2;
	float sweep = exp(-pow((h - s) * 8.0, 2.0)) * (1.0 - calm);
	float pulse = 0.88 + 0.12 * sin(t * 4.2);
	// the paint's light and dark kept (so the shape reads), washed in the state colour
	vec3 body = col.rgb * (0.12 + lum * 1.0) + paint * 0.12;
	vec3 c = body + col.rgb * (rim * 1.0 + sweep * 0.6 + scan * 0.35) + vec3(rim * 0.4);
	float a = 0.27 + lum * 0.2 + rim * 0.7 + scan * 0.12 + sweep * 0.25;
	// stronger toward the foot, as if projected up from the board
	a *= mix(1.15, 0.85, h);
	ALBEDO = c;
	ALPHA = clamp(a * pulse * strength, 0.0, 0.92);
}
