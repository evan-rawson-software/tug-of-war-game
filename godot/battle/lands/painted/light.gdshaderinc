void light() {
	if (LIGHT_IS_DIRECTIONAL) DIFFUSE_LIGHT += mix(c_sh, c_lit, ndl * ATTENUATION);
	else DIFFUSE_LIGHT += c_lit * LIGHT_COLOR * ATTENUATION * 0.30;
}
