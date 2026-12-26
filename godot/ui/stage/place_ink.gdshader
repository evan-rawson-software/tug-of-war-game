// What stands at a stop of the run (place.gd): the battlefield's ink, and the light of the fires there
shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, cull_back;
#define LAMPS
#include "res://godot/battle/lands/ink/ink_body.gdshaderinc"
