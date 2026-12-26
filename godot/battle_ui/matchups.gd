# Good or bad against (Evan, 2026-12-23: "Build that too"; 2026-12-25: "Army bar and damage", with one word in place of the percentages,
# which were "still super confusing"): how one of your buildings' units fare against each enemy unit met in this battle, and the other
# way round, which of your buildings beat the enemy pointed at. One verdict: Strong, Weak, Can't hit, or none when it is about even.
# It weighs how hard they hit each other: the damage type against the armor type (GD.TYPE_TABLE) and the element ring (Sim.matchup), the
# same sums as Sim.dealDamage; no abilities, no levels, no total and no best pick. hud_lists.gd says it beside the enemy list,
# battle_hud.gd over the hand's cards, base_board.gd marks the base.
# A unit here is {"dt": damage type or null, "at": armor type, "el": element or null, "fly": it flies, "air": it can hit flyers,
# "dive": it only ever attacks the tower (a Gargoyle), so it can't hit any unit}.
extends RefCounted

const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const UI := preload("res://godot/battle_ui/ui_skin.gd")

# what a building's units are; {} for one that sends none (an aura). b: the placed building, null for a card
static func of_def(ctl, def: Dictionary, b = null) -> Dictionary:
	if def.get("unit") == null: return {}
	var u = Sim.effectiveSpec(ctl.shown_side(), b) if b != null else ctl.card_unit(def)
	if u == null: u = ctl.card_unit(def)
	if b != null: def = Sim.madeAs(ctl.shown_side(), b)
	return _unit(u.get("dt"), u.at, ctl.as_here(def).element, str(u.kind), u.get("traits", {}))

static func of_unit(u) -> Dictionary:
	return _unit(u.dt, u.at, Sim.elementOf(u), str(u.kind), u.traits)

# a line of battle_controller.gd seen_lines()
static func of_seen(s: Dictionary) -> Dictionary:
	return _unit(s.dt, s.at, s.el, str(s.kind).to_lower(), {"reach": s.air, "towerDive": s.get("dive", false)})

static func _unit(dt, at, el, kind: String, traits: Dictionary) -> Dictionary:
	return {"dt": dt, "at": at, "el": el, "fly": kind == "flying", "dive": Sim.truthy(traits.get("towerDive")),
		"air": kind in ["ranged", "caster", "flying"] or Sim.truthy(traits.get("reach")) or Sim.truthy(traits.get("flak"))}

# what unit a's hits on unit b are multiplied by. ring: whether elements count in this battle
static func deals(a: Dictionary, b: Dictionary, ring := true) -> float:
	if b.get("fly", false) and not a.get("air", true) or a.get("dive", false): return 0.0
	var m := float(GD.TYPE_TABLE[a.dt][b.at]) if a.dt != null else 1.0
	return m * Sim.matchup(a.el, b.el) if ring else m

static func ring_on(ctl) -> bool:
	return not ctl.st.has("evenRing")

# a word from here on: one side hits the other this many times as hard as it is hit. The element ring alone comes to 1.5, which
# decides little: in test battles of equal gold its side won 64%, 73% from here on and 85% above 2.6
const EDGE := 1.6
const WORDS := {"strong": "Strong vs", "weak": "Weak vs", "cant": "Can't hit", "": "Even vs"}

# "strong": a has the better of b, "weak": b of a, "cant": a can't hit b at all, "": about even
static func verdict(a: Dictionary, b: Dictionary, ring := true) -> String:
	if a.is_empty() or b.is_empty(): return ""
	var x := deals(a, b, ring); var y := deals(b, a, ring)
	if x == 0.0: return "cant"
	if x >= y * EDGE - 0.001: return "strong"
	return "weak" if y >= x * EDGE - 0.001 else ""

# the same as a number: 1, -1 or 0
static func beats(a: Dictionary, b: Dictionary, ring := true) -> int:
	return {"strong": 1, "weak": -1, "cant": -1}.get(verdict(a, b, ring), 0)

# good or bad for the player: green or red, and the word and its mark say it too (blue and amber when colourblind-safe)
static func colour(good: bool) -> Color:
	if UI.colorblind: return Color("#8fd0ff") if good else Color("#ffb03a")
	return Color("#9be08a") if good else Color("#ff8f78")

# the edge round what beats the enemy pointed at
static func edge_colour() -> Color:
	return Color("#56B4E9") if UI.colorblind else Color("#5fe05a")

const DIM := Color(0.4, 0.38, 0.4)

# the edge itself, over a card's button
class Edge extends Control:
	var col := Color.WHITE
	func _init() -> void:
		name = "Answer"
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		set_anchors_preset(Control.PRESET_FULL_RECT)
	func _draw() -> void:
		var s := StyleBoxFlat.new()
		s.draw_center = false; s.border_color = col
		s.set_border_width_all(UI.px(4.5)); s.set_corner_radius_all(UI.px(8))
		draw_style_box(s, Rect2(Vector2.ZERO, size).grow(-UI.px(1)))

# marks a card's button: an edge when its units beat the enemy pointed at, dark when it beats them
static func mark(b: Button, how: int) -> void:
	var e := b.get_node_or_null("Answer") as Control
	if how > 0 and e == null: e = Edge.new(); b.add_child(e)
	if e != null: e.visible = how > 0; e.set("col", edge_colour()); e.queue_redraw()
	if how < 0: b.modulate *= DIM

# the same on a building's model: a green rim, or in the dark
static var _mats := {}
static func model_overlay(how: int) -> Material:
	if how == 0: return null
	var key := "%d%s" % [how, UI.colorblind]
	if not _mats.has(key):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		if how > 0:   # the model a little fatter, its back faces only
			m.albedo_color = edge_colour(); m.cull_mode = BaseMaterial3D.CULL_FRONT
			m.grow = true; m.grow_amount = 0.035
		else:
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.albedo_color = Color(0.05, 0.04, 0.07, 0.6)
		_mats[key] = m
	return _mats[key]
