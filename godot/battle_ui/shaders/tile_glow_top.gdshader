// tile_glow.gdshader drawn over everything: the blocked tiles under the placing ghost, crossed out in red, show
// through the building that blocks them.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, depth_test_disabled, shadows_disabled;
#include "res://godot/battle_ui/shaders/tile_glow.gdshaderinc"
