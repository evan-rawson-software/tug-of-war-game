# Co-op: everyone's faction and element counts in one table, yours first (Evan, 2026-12-24: "Yes, show them", to a partner's
# counts beside yours in markets and rewards). Only to look at and plan around: nothing changes hands. A column for each of the 10
# factions and 6 elements (and Aether, once somebody has one), always in the same place, so nothing jumps as the team buys and sells; a row for each player, their
# commander's face framed in their colour. A number on gold: its bonus is on. The dots under yours are the marks where a bonus switches on. The columns
# of the card you are looking at light up (mark). Names and what a bonus does are in the tooltips. The counts come with every
# view of the run (coop.gd view); main.gd refreshes the table where it stands when only a partner's changed.
# Used by the market and the starting shop (shop.gd), the rewards (offer.gd) and the deck window (deck_window.gd).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

const GROUP := "team_counts"
const FACE := 30
const HEAD := 34      # the icons' row
const MINE := 42      # your row, with its dots
const ROW := 31       # a partner's

var order: Array = []         # player numbers, you first
var _blocks: Array = []       # [{tags, at (Vector2), w}]
var _cw := 50.0               # a column's width
var _tall := 0.0              # a block's height
var _cells := {}              # "p tag" -> Label
var _heads := {}              # tag -> its icon
var _counts: Array = []       # what the table shows, by player number
var _marked: Array = []
var _room := 0.0

static func has(run: Dictionary) -> bool:
	return run.get("coop") != null and run.coop.get("counts", []).size() > 1

# room: the width there is. The two halves stand side by side where their columns stay wide enough to read, else one over the other
func setup(run: Dictionary, room: float) -> Control:
	name = "TeamCounts"
	add_to_group(GROUP)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_room = room
	var c: Dictionary = run.coop
	order = [c.me] + range(c.n).filter(func(p): return p != c.me)
	var f: Array = GD.FACTIONS; var e: Array = GD.ELEMENTS + ([GD.AETHER] if _aether(run) else [])
	var gap := 18.0
	_tall = HEAD + MINE + ROW * (order.size() - 1)
	var side := (room - FACE - 12 - gap) / (f.size() + e.size())
	if side >= 44.0:
		_cw = minf(side, 62.0)
		_blocks = [{"tags": f, "at": Vector2.ZERO}, {"tags": e, "at": Vector2(FACE + 12 + _cw * f.size() + gap, 0), "bare": true}]
		custom_minimum_size = Vector2(FACE + 12 + gap + _cw * (f.size() + e.size()), _tall)
	else:
		_cw = minf((room - FACE - 12) / f.size(), 62.0)
		_blocks = [{"tags": f, "at": Vector2.ZERO}, {"tags": e, "at": Vector2(0, _tall + 14)}]
		custom_minimum_size = Vector2(FACE + 12 + _cw * f.size(), _tall * 2 + 14)
	for b in _blocks:
		b.x = 0.0 if b.get("bare", false) else FACE + 12.0
		for i in b.tags.size(): _column(b.tags[i], b.at + Vector2(b.x + _cw * i, 0))
		if not b.get("bare", false):
			for k in order.size(): _face(c, order[k], b.at + Vector2(3, _y(k) + (_h(k) - FACE) / 2.0))
	refresh(run)
	return self

static func _aether(run: Dictionary) -> bool:
	return run.coop.counts.any(func(x): return int(x.get(GD.AETHER, 0)) > 0)

func _y(k: int) -> float: return HEAD if k == 0 else float(HEAD + MINE + ROW * (k - 1))
func _h(k: int) -> float: return MINE if k == 0 else ROW

func _put(c: Control, at: Vector2, sz: Vector2) -> void:
	c.position = at
	c.size = sz
	add_child(c)

func _column(tag: String, at: Vector2) -> void:
	var el: bool = not tag in GD.FACTIONS
	var ic: TextureRect = Kit.element(tag, FACE) if el else Kit.BonusTip.put(Kit.icon(Icons.faction(tag, 64), FACE), tag)
	ic.name = "Head" + tag
	_put(ic, at + Vector2((_cw - FACE) / 2.0, 0), Vector2(FACE, FACE))
	_heads[tag] = ic
	for k in order.size():
		var l := Kit.label("", "Sub", false, HORIZONTAL_ALIGNMENT_CENTER)
		l.name = "P%d%s" % [order[k], tag]
		l.mouse_filter = Control.MOUSE_FILTER_PASS
		l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		l.add_theme_font_override("font", Theme_.font("body_bold"))
		l.add_theme_font_size_override("font_size", Theme_.least(24 if k == 0 else 22))
		var h := 27.0 if k == 0 else ROW - 5.0
		var w := minf(_cw - 6, 34.0)
		_put(l, at + Vector2((_cw - w) / 2.0, _y(k) + 2.0), Vector2(w, h))
		l.pivot_offset = l.size / 2.0
		_cells["%d %s" % [order[k], tag]] = l

# whose row it is: the face in their colour, or a disc of it in a run without commanders
func _face(c: Dictionary, p: int, at: Vector2) -> void:
	var ring := Panel.new()
	ring.name = "Face%d" % p
	var led = GD.commander(c.leaders[p]) if p < c.get("leaders", []).size() and c.leaders[p] != null else null
	ring.add_theme_stylebox_override("panel", Theme_.flat(Color.TRANSPARENT if led != null else Coop.color(p), 6 if led != null else FACE / 2, Coop.color(p) if led != null else Color("#120d12"), 3, 0))
	ring.mouse_filter = Control.MOUSE_FILTER_PASS
	ring.tooltip_text = str(c.names[p]) + (" (you)" if p == c.me else "")
	if led != null:
		var pic: Control = CUI.face(led, FACE)
		pic.tooltip_text = ""; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_put(pic, at, Vector2(FACE, FACE))
	_put(ring, at, Vector2(FACE, FACE))

# the counts as the team has them now; a number that changed while the table was up gives a small start
func refresh(run: Dictionary) -> void:
	if not has(run) or run.coop.n != order.size(): return
	if _aether(run) and not _heads.has(GD.AETHER):   # the first one: the table grows a column
		for x in get_children(): remove_child(x); x.queue_free()
		_cells.clear(); _heads.clear(); _counts.clear()
		setup(run, _room)
		return
	var c: Dictionary = run.coop
	var fresh := _counts.is_empty()
	for p in order:
		for tag in _heads:
			var n := int(c.counts[p].get(tag, 0))
			if not fresh and n == int(_counts[p].get(tag, 0)): continue
			var l: Label = _cells["%d %s" % [p, tag]]
			_show(l, n, tag)
			l.tooltip_text = "" if n == 0 else "%s: %s %d" % ["You" if p == c.me else str(c.names[p]), tag, n] + ("\n" + _plain(TagCounts.bonus_now(tag, n)) if GD.reached(tag, n) else "")
			if not fresh and not Kit.calm():
				l.scale = Vector2.ONE * 1.5
				create_tween().tween_property(l, "scale", Vector2.ONE, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		var a := 0.5 if c.away[p] else 1.0   # a player who left: their base plays on, so their counts stay
		for tag in _heads: _cells["%d %s" % [p, tag]].self_modulate.a = a
		for f in find_children("Face%d" % p, "", false, false): f.modulate.a = a
	_counts = c.counts.duplicate(true)
	for tag in _heads: _heads[tag].modulate.a = 1.0 if _counts.any(func(x): return int(x.get(tag, 0)) > 0) else 0.35
	queue_redraw()

static func _plain(bb: String) -> String:
	return bb.replace("[b]", "").replace("[/b]", "")

func _show(l: Label, n: int, tag: String) -> void:
	l.text = str(n) if n > 0 else ""
	if GD.reached(tag, n):
		var s := Theme_.flat(Color("#c9932f"), 6, Color.TRANSPARENT, 0, 0)
		l.add_theme_stylebox_override("normal", s)
		l.add_theme_color_override("font_color", Color("#2a1a08"))
	else:
		l.remove_theme_stylebox_override("normal")
		l.add_theme_color_override("font_color", Color("#e9dcc0"))

# lights up the columns of the card a shelf shows; other: a building shown while none of its cards is
func follow(shelf: Node, other = null) -> void:
	var on := func(i: int):
		if i >= 0 and i < shelf.items.size(): mark(_of(shelf.items[i]))
		elif other != null: mark([other.faction, other.element])
	shelf.shown.connect(on)
	on.call(shelf.sel)
static func _of(it: Dictionary) -> Array:
	return it.brings.keys() if it.get("brings", {}).size() else [it.def.faction, it.def.element] if it.get("def") != null else []

# the columns of the card being looked at
func mark(tags: Array) -> void:
	if tags == _marked: return
	_marked = tags
	queue_redraw()

func _draw() -> void:
	if _counts.is_empty(): return
	for b in _blocks:
		var left: float = b.at.x
		var w: float = b.x + _cw * b.tags.size()
		draw_rect(Rect2(left, b.at.y + _y(0) - 1, w, MINE), Color(1, 0.92, 0.72, 0.09))
		for i in b.tags.size():
			var tag: String = b.tags[i]
			var x: float = left + b.x + _cw * i
			if tag in _marked:
				var r := Rect2(x + 1, b.at.y - 3, _cw - 2, _tall + 3)
				draw_rect(r, Color(1.0, 0.8, 0.35, 0.14))
				draw_rect(r, Color(1.0, 0.82, 0.42, 0.75), false, 2.0)
			for k in order.size():
				var n := int(_counts[order[k]].get(tag, 0))
				var mid := Vector2(x + _cw / 2.0, b.at.y + _y(k))
				if n == 0: draw_circle(mid + Vector2(0, 15 if k == 0 else ROW / 2.0 - 1), 2.5, Color(1, 1, 1, 0.16))
				if k == 0 and n > 0:
					for m in 3: draw_circle(mid + Vector2((m - 1) * 11, 34), 3.6, Color("#e8b84a") if n >= GD.steps(tag)[m] else Color(1, 1, 1, 0.2))
