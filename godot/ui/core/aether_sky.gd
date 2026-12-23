# Finding Aether should feel like finding something: a night sky with slow stars behind the building's picture, and a soft
# sea-green light round its card. It sits under the picture and outside the card, so the roll's frame (roll_mark.gd, holographic
# for a perfect one) shows over it as on any other. Everything drifts slowly, nothing flashes, and with Calm effects it stands still.
#   AetherSky.behind(picture)                     the sky, drawn behind a picture
#   AetherSky.behind(picture, {"inset": 4, "strength": 0.8})   quieter, for buttons
#   AetherSky.around(card, 14, 10)                the light round a card: how far it reaches, the card's corner radius
extends ColorRect

const NIGHT := "float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
// one star in some of the squares of a grid; the few big ones have four points
float stars(vec2 p, float cell, float share, float t) {
	vec2 i = floor(p / cell);
	if (hash(i + 7.3) > share) return 0.0;
	vec2 c = (vec2(hash(i), hash(i + 3.1)) * 0.6 + 0.2) * cell;
	vec2 d = abs(p - i * cell - c);
	float big = step(0.72, hash(i + 5.7));
	float dot_ = smoothstep(1.5, 0.4, length(d)) * (0.55 + 0.45 * hash(i + 1.9));
	float ray = smoothstep(cell * 0.2, 0.0, d.x + d.y * 9.0) + smoothstep(cell * 0.2, 0.0, d.y + d.x * 9.0);
	return (max(dot_, big * min(ray, 1.0))) * (0.86 + 0.14 * sin(t * 0.7 + hash(i) * 6.28));
}
float starlight(vec2 q, float t) {
	return clamp(stars(q + vec2(t * 1.3, t * 0.35), 17.0, 0.6, t) * 0.75 + stars(q + vec2(t * 2.2, t * 0.6) + 40.0, 31.0, 0.55, t), 0.0, 1.0);
}
// the sky at uv (0 to 1), q the same place in pixels
vec3 night(vec2 uv, vec2 q, float t) {
	vec2 u = uv - 0.5;
	vec3 col = mix(vec3(0.085, 0.055, 0.26), vec3(0.05, 0.22, 0.33), smoothstep(0.05, 1.0, uv.y));
	float cloud = noise(q * 0.028 + vec2(t * 0.02, 0.0)) * 0.65 + noise(q * 0.065 - vec2(t * 0.03, 4.0)) * 0.35;
	float band = smoothstep(0.55, 0.0, abs(u.y + u.x * 0.55 + (cloud - 0.5) * 0.5));
	col += band * cloud * vec3(0.10, 0.42, 0.42);
	col += smoothstep(0.55, 0.0, length(u * vec2(1.0, 1.15))) * vec3(0.10, 0.24, 0.30);
	return mix(col, vec3(0.88, 1.0, 0.96), starlight(q, t));
}
"
const SKY := "shader_type canvas_item;
uniform vec2 px = vec2(100.0);
uniform float radius = 8.0;
uniform float strength = 1.0;
uniform float flow = 1.0;
uniform float zoom = 1.0;
" + NIGHT + "void fragment() {
	float t = TIME * flow;
	vec2 p = UV * px;
	vec3 col = night(UV, p / zoom, t);
	vec2 e = abs(p - px * 0.5) - px * 0.5 + radius;
	float d = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) - radius;
	COLOR = vec4(col, strength * smoothstep(0.5, -0.5, d));
}"
const LIGHT := "shader_type canvas_item;
uniform vec2 px = vec2(100.0);
uniform float reach = 12.0;
uniform float radius = 8.0;
uniform float flow = 1.0;
void fragment() {
	vec2 e = abs(UV * px - px * 0.5) - px * 0.5 + reach + radius;
	float d = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) - radius;
	float a = pow(clamp(1.0 - d / reach, 0.0, 1.0), 1.8) * (0.86 + 0.08 * sin(TIME * flow * 0.8));
	a *= smoothstep(-4.0, -3.0, d);   // nothing under the card itself
	COLOR = vec4(mix(vec3(0.20, 0.80, 0.72), vec3(0.72, 1.0, 0.90), smoothstep(reach * 0.35, 0.0, d)), a);
}"
static var _shaders := {}

static func behind(pic: Control, o := {}) -> ColorRect:
	var s := _make(SKY)
	var n := float(o.get("inset", 0.0))
	s.offset_left = n; s.offset_top = n; s.offset_right = -n; s.offset_bottom = -n
	s.show_behind_parent = true
	s.name = "AetherSky"
	s.material.set_shader_parameter("radius", float(o.get("radius", 8.0)))
	s.material.set_shader_parameter("strength", float(o.get("strength", 1.0)))
	s.material.set_shader_parameter("zoom", float(o.get("zoom", 1.0)))
	pic.add_child(s)
	return s

static func around(card: Control, reach: float, radius: float) -> ColorRect:
	var s := _make(LIGHT)
	s.offset_left = -reach; s.offset_top = -reach; s.offset_right = reach; s.offset_bottom = reach
	s.name = "AetherLight"
	s.material.set_shader_parameter("reach", reach)
	s.material.set_shader_parameter("radius", radius)
	card.add_child(s)
	return s

static func _make(code: String) -> ColorRect:
	if not _shaders.has(code):
		_shaders[code] = Shader.new(); _shaders[code].code = code
	var s = load("res://godot/ui/core/aether_sky.gd").new()
	s.material = ShaderMaterial.new(); s.material.shader = _shaders[code]
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	s.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	s.resized.connect(func(): s.material.set_shader_parameter("px", s.size))
	return s

func _ready() -> void:
	material.set_shader_parameter("px", size)
	drift(self)

# moves with time, or stands still with Calm effects on
static func drift(c: Control) -> void:
	var gs := c.get_tree().root.get_node_or_null("GameSettings")
	if gs == null: return
	var set_ := func(_section = ""): c.material.set_shader_parameter("flow", 0.0 if gs.calm() else 1.0)
	set_.call()
	gs.changed.connect(set_)
	c.tree_exiting.connect(func(): if gs.changed.is_connected(set_): gs.changed.disconnect(set_))
