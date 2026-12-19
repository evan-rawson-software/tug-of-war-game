// A board tile lit up: a glowing border and a soft fill that breathe (the tiles a building fits on, the ghost's
// footprint, the controller's cursor), or a dashed gold border (a tile that opens next round). cross: a red X on a
// tile of the placing ghost's footprint that is blocked.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
#include "res://godot/battle_ui/shaders/tile_glow.gdshaderinc"
