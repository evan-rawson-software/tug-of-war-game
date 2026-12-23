// A colour handed to a shader as plain numbers (an instance uniform, a tint, a MultiMesh or vertex colour) is the paint
// as picked, sRGB. The Compatibility renderer works in sRGB; Forward+ works in linear light, where the same numbers come
// out pale, so every such colour goes through lin() first.
vec3 to_linear(vec3 c) {
	return mix(pow((max(c, vec3(0.0)) + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}

vec3 to_srgb(vec3 c) {
	c = max(c, vec3(0.0));
	return mix(1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, c * 12.92, lessThan(c, vec3(0.0031308)));
}

// round the colour wheel once for every whole number, s: how strong the colours are
vec3 rainbow(float h, float s) {
	return mix(vec3(1.0), clamp(abs(mod(h * 6.0 + vec3(0.0, 4.0, 2.0), 6.0) - 3.0) - 1.0, 0.0, 1.0), s);
}
