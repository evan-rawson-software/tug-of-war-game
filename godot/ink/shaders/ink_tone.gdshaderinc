// The two papers of Ink Legend, and ink_out(): hands the renderer what comes out as a picked (sRGB) colour after its tone curve and grading.
// Which curve that is depends on who looks (ink.gd): a picture's camera has the layer INK_PIC, the minimap's photographer only INK_MAP, any other is the battle's.
global uniform vec4 ink_tone;     // the battle's exposure, white (0: a linear tonemapper), saturation and contrast (ink.gd tone())
global uniform vec4 ink_tone_map; // the same for the minimap's photograph
#define INK_PIC 0x40000000u
#define INK_MAP 0x80000u
#define INK_TONE_PIC vec4(0.95, 1.6, 1.16, 1.1)
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define INK vec3(0.078, 0.067, 0.114)
#define CREAM vec3(0.957, 0.918, 0.835)
// what to hand the renderer so that c comes out as c: undoes the grading, then the tone curve
#define ink_out(c, srgb_target) ink_hand(c, srgb_target, CAMERA_VISIBLE_LAYERS)
vec3 ink_hand(vec3 c, bool srgb_target, uint eye) {
	if (srgb_target) return c;
	vec4 tone = (eye & INK_PIC) != 0u ? INK_TONE_PIC : eye == INK_MAP ? ink_tone_map : ink_tone;
	c = (c - 0.5) / tone.w + 0.5;
	c = mix(vec3(dot(c, vec3(1.0 / 3.0))), c, 1.0 / tone.z);
	c = to_linear(clamp(c, 0.0, 1.0));
	if (tone.y <= 0.0) return c / tone.x;
	const float fA = 0.88; const float fB = 0.6; const float fC = 0.1; const float fD = 0.2; const float fE = 0.01; const float fF = 0.3;
	float w = tone.y; float wt = (w * (fA * w + fC * fB) + fD * fE) / (w * (fA * w + fB) + fD * fF) - fE / fF;
	vec3 y = c * wt + fE / fF;
	vec3 b = fB * (y - fC);
	return (b + sqrt(b * b + 4.0 * fA * (1.0 - y) * fD * max(y * fF - fE, vec3(0.0)))) / (2.0 * fA * (1.0 - y)) / tone.x;
}
