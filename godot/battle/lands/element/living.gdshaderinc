// What the stone, the crystals and the falling light share: colours, the slow bob of what hangs in the air, and the air itself.
// Everything is drawn in the battlefield's own frame (field.gd), so VERTEX is a place on it: x 0 the middle of the lane, whatever its length.
uniform float calm = 0.0;                 // Calm effects: 1 holds still what bobs and breathes
uniform float half_wide = 6.0;            // half the lane's width
uniform vec3 fog_col : source_color = vec3(0.17, 0.22, 0.27);
uniform vec3 fog_span = vec3(150.0, 420.0, 0.92);   // where the air's own fog begins and ends, and how thick it gets

// vertex colours are the paint as picked; the Compatibility renderer works with them as they are
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define lin(c) (OUTPUT_IS_SRGB ? (c) : to_linear(c))

// ph: when in its bob a piece is (0: it never moves); rows: how far down a chain this link is (field.gd _chain), its fixed end first
float bob(float ph, float rows, float t) {
	return ph > 0.001 ? sin(t * (0.35 + 0.25 * fract(ph * 7.3)) + ph * 40.0) * 0.28 * (1.0 - floor(rows / 16.0) / 15.0) * (1.0 - calm) : 0.0;
}
float breath(float x) { return mix(sin(x), 0.0, calm); }

// the air's own fog, but thin on what hangs near the player, so it keeps its form
vec4 air(float far, float z) {
	return vec4(fog_col, smoothstep(fog_span.x, fog_span.y, far) * fog_span.z * mix(1.0, 0.26, smoothstep(half_wide - 1.0, half_wide + 7.0, z)));
}
