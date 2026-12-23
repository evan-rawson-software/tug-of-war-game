// The two papers of Ink Legend, and ink_out(): hands the renderer what comes out as a picked (sRGB) colour after its tone curve and grading.
global uniform vec4 ink_tone; // the picture's exposure, white, saturation and contrast (ink.gd tone())
#include "res://godot/battle/shaders/colour.gdshaderinc"
#define INK vec3(0.078, 0.067, 0.114)
#define CREAM vec3(0.957, 0.918, 0.835)
// what to hand the renderer so that c comes out as c: undoes the grading, then the filmic curve
vec3 ink_out(vec3 c, bool srgb_target) {
	if (srgb_target) return c;
	c = (c - 0.5) / ink_tone.w + 0.5;
	c = mix(vec3(dot(c, vec3(1.0 / 3.0))), c, 1.0 / ink_tone.z);
	c = to_linear(clamp(c, 0.0, 1.0));
	const float fA = 0.88; const float fB = 0.6; const float fC = 0.1; const float fD = 0.2; const float fE = 0.01; const float fF = 0.3;
	float w = ink_tone.y; float wt = (w * (fA * w + fC * fB) + fD * fE) / (w * (fA * w + fB) + fD * fF) - fE / fF;
	vec3 y = c * wt + fE / fF;
	vec3 b = fB * (y - fC);
	return (b + sqrt(b * b + 4.0 * fA * (1.0 - y) * fD * max(y * fF - fE, vec3(0.0)))) / (2.0 * fA * (1.0 - y)) / ink_tone.x;
}
