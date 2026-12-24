// the light the clouds let through, drifting slowly over the country beside the road: a tint to multiply by. Read in the vertex shader: it is broad.
vec3 cloud_light(sampler2D nz, vec2 p, float t) {
	float k = smoothstep(0.36, 0.64, textureLod(nz, p / 52.0 + vec2(t * 0.0035, t * 0.001), 1.0).r * 0.75 + textureLod(nz, p / 95.0 + 0.41, 1.0).a * 0.25);
	return mix(vec3(0.60, 0.68, 0.79), vec3(1.46, 1.30, 1.06), k);
}
