// The towers' big arrow (godot/battle/tower_arrow.gd) in Ink Legend's flat colours. UV.x: the part's colour (0 wood, 1 dark binding,
// 2 steel, 3 the shot's own: the tower's element, or its side until it has one); UV.y: 1 on the half of the head that is a step darker. One batch draws them all, so COLOR is the shot's.
#include "res://godot/ink/shaders/ink_tone.gdshaderinc"
varying flat vec2 part;
varying vec3 wn;
