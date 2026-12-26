# Co-op: whose base is whose, over the field (battle_hud.gd names): each teammate's name in their colour on the ground before their base, the
# colour of the line round it (lands/ink/field.gd) and of the ring under their units. Yours says "You".
extends Control

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const Coop := preload("res://godot/run/coop.gd")
const SPOT := Vector3(-1.7, 0.0, 6.1)      # on a base (base_board.gd): beside its mine
const SIZE := 22.0

var hud
var _sig := ""
var _seen := []

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_preset(Control.PRESET_FULL_RECT)

func refresh() -> void:
	var ctl = hud.ctl
	visible = ctl.players() > 1 and ctl.st.phase != "over"
	if not visible: return
	var sig := str([range(ctl.players()).map(func(p): return _name(p)), ctl.me, UI.k, UI.text_k, Coop.hex(0)])
	if sig == _sig: return
	_sig = sig; _seen = []
	for c in get_children(): remove_child(c); c.queue_free()
	for p in ctl.players():
		var l := UI.label(_name(p), SIZE, Coop.color(p).lightened(0.2), "display", 7)
		l.name = "Base%d" % p
		add_child(l)

func _name(p: int) -> String:
	var ctl = hud.ctl
	if 2 * p == ctl.me: return "You"
	var n: String = ctl.partner_name(p)
	return n if n.length() <= 14 else n.left(13).strip_edges() + "…"

# where they are on the screen: the price tags keep clear of them
func places() -> Array:
	return get_children().filter(func(l): return visible and l.visible).map(func(l): return Rect2(l.position + l.size * (1.0 - l.scale.x) / 2.0, l.size * l.scale))

# each stays with its base as the view moves, smaller from far off
func follow() -> void:
	if not visible or hud.board == null or hud.view == null: return
	var cam: Camera3D = hud.view.camera
	var now := [cam.global_transform, cam.fov, size]
	if now == _seen: return
	_seen = now
	for b in hud.view.get_children():
		if not b.has_method("stand"): continue
		var l := get_node_or_null("Base%d" % b.place_of.x) as Label
		if l == null: continue
		var at: Vector3 = b.global_transform * SPOT
		l.visible = not cam.is_position_behind(at)
		if not l.visible: continue
		l.reset_size()
		var p := cam.unproject_position(at)
		var k := clampf(p.distance_to(cam.unproject_position(at + cam.global_basis.x)) / UI.px(38), 0.72, 1.35)
		l.pivot_offset = l.size / 2.0; l.scale = Vector2.ONE * k
		l.position = (p - l.size / 2.0).round()
