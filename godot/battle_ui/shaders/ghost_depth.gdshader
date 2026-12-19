// The placing ghost's first pass: writes only its depth, so the hologram pass after it (ghost_holo.gdshader, drawn as
// this material's next pass) shows just the model's front-most surfaces instead of a muddle of overlapping insides.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_always, cull_disabled, shadows_disabled;

// pushed a hair away from the camera, so the hologram pass in front of it never fights it for depth
void vertex() {
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vp.xyz *= 1.002;
	POSITION = PROJECTION_MATRIX * vp;
}

void fragment() {
	ALBEDO = vec3(0.0);
	ALPHA = 0.0;
}
