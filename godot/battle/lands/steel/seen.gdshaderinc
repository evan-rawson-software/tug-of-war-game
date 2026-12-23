// These shaders mix their colours in linear light. The Compatibility renderer wants them as sRGB: every colour goes out through seen(c, OUTPUT_IS_SRGB)
#include "res://godot/battle/shaders/colour.gdshaderinc"
vec3 seen(vec3 c, bool srgb) { return srgb ? to_srgb(c) : c; }
