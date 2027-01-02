# A market's land (run.gd shopLand): three pieces of four tiles, your base from above, and the piece you pick put where you want it. It stays
# for the rest of the run. The board shows the tiles and nothing of the buildings (Evan, 2026-12-30, on showing your base in the shops: "No because
# players will reshape their base depending on the match up"). A click or A puts the piece down to look at; Buy is what pays. data: {ware}
extends "res://godot/ui/core/screen.gd"

const Sim := preload("res://godot/sim/sim.gd")
const Land := preload("res://godot/sim/land.gd")
const Keys := preload("res://godot/battle_ui/keys.gd")

var board: Control
var _ware := -1
var _k := -1               # which of the pieces
var _at := Vector2i.ZERO   # its top left tile
var _rot := 0
var _ok: Button
var _turn: Button
var _cards := []

func enter(d := {}) -> void:
	_ware = int(d.get("ware", _ware))
	var col := make_column(10)
	col.add_child(Kit.ribbon("Land", "", "teal"))
	col.add_child(Kit.spacer(0, 0, true))
	board = Board.new()
	board.screen = self
	board.name = "Board"
	col.add_child(centered(Kit.panel("DarkFrame", board)))
	col.add_child(Kit.spacer(0, 0, true))
	var side := make_inspector()
	side.add_child(Kit.spacer(0, 0, true))
	var it: Dictionary = item()
	for i in it.pieces.size():
		var b := Kit.btn("", "", take.bind(i))
		b.name = "Piece%d" % i
		b.custom_minimum_size = Vector2(300, 150)
		b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		b.add_theme_constant_override("icon_max_width", 400)
		b.disabled = int(it.pieces[i]) < 0
		_cards.append(b)
		side.add_child(b)
	side.add_child(Kit.spacer(0, 0, true))
	_ok = Kit.btn("Buy  %d" % int(it.price), "gold", buy, "main", "coin")
	_ok.name = "BuyLand"
	_ok.icon = Icons.run_icon("crown", 64)
	_ok.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_ok.custom_minimum_size = Vector2(260, 76)
	_turn = Kit.btn("Turn", "", turn, "alt")
	_turn.name = "TurnLand"
	action_bar([Kit.btn("Back", "", func(): main.show_screen("shop"), "back"), _turn, _ok])
	for i in it.pieces.size():
		if _k < 0 and int(it.pieces[i]) >= 0: take(i)
	_fill()

func item() -> Dictionary: return main.run.shop.items[_ware]
func piece() -> Dictionary: return Land.defs()[int(item().pieces[_k])]
func cells() -> Array: return Sim.tilesAt(piece(), _at.x, _at.y, _rot)
func base() -> Array: return Run.baseOf(main.run)
func fits(at := _at, rot := _rot) -> bool: return Land.joins(Land.mask(base()), piece(), at.x, at.y, rot)

# another piece: it starts at the nearest place to the last one that takes it
func take(i: int) -> void:
	if i == _k or int(item().pieces[i]) < 0: return
	var first := _k < 0
	_k = i
	_rot = 0
	_nearest(Vector2(3.5, 0) if first else Vector2(_at))
	_fill()

func _nearest(to: Vector2) -> void:
	var best := INF
	for s in Land.spots(Land.mask(base()), piece()):
		var d: float = Vector2(s[1], s[2]).distance_squared_to(to) + (0.0 if s[3] == _rot else 40.0)
		if d < best:
			best = d; _at = Vector2i(s[1], s[2]); _rot = s[3]

func turn() -> void:
	var mid := Vector2(_at) + Vector2(Sim.foot(piece(), _rot)) / 2.0
	_rot = (_rot + 1) % Sim.turns(piece())
	_put(Vector2i((mid - Vector2(Sim.foot(piece(), _rot)) / 2.0).round()))

func move(by: Vector2i) -> bool:
	var was := _at
	_put(_at + by)
	return _at != was

# with its middle on this tile, or at the nearest place beside that where it fits
func point(t: Vector2i) -> void:
	var f := Sim.foot(piece(), _rot)
	var want := t - Vector2i((f.x - 1) / 2, (f.y - 1) / 2)
	var best := INF
	var to := want
	for s in Land.spots(Land.mask(base()), piece()):
		if s[3] != _rot or not Sim.tilesAt(piece(), s[1], s[2], _rot).has(t): continue
		var d := Vector2(s[1], s[2]).distance_squared_to(Vector2(want))
		if d < best: best = d; to = Vector2i(s[1], s[2])
	_put(to)

func _put(at: Vector2i) -> void:
	var f := Sim.foot(piece(), _rot)
	_at = Vector2i(clampi(at.x, 0, int(GD.CFG.gridW) - f.x), clampi(at.y, 0, int(GD.CFG.gridH) - f.y))
	_fill()

func buy() -> void:
	if fits(): main.run_act("shopLand", [_ware, _k, _at.x, _at.y, _rot])
	else: main.act(false)

func _fill() -> void:
	if _k < 0: return
	for i in _cards.size():
		var p := int(item().pieces[i])
		_cards[i].icon = Icons.plot(Sim.tilesAt(Land.defs()[p], 0, 0, _rot if i == _k else 0), 20) if p >= 0 else null
		_cards[i].text = "" if p >= 0 else "Sold"
		_cards[i].icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_cards[i].modulate = Color.WHITE if i == _k else Color(1, 1, 1, 0.55)
	_ok.disabled = float(main.run.crowns) < float(item().price) or not fits()
	_turn.disabled = Sim.turns(piece()) < 2
	board.queue_redraw()

func default_focus() -> Control: return board
func on_back() -> bool:
	main.show_screen("shop")
	return true
func on_tab(dir: int) -> bool:
	for n in range(1, _cards.size() + 1):
		var i := posmod(_k + dir * n, _cards.size())
		if int(item().pieces[i]) >= 0:
			take(i); return true
	return false
func shows_hud() -> bool: return true

func _unhandled_key_input(e: InputEvent) -> void:
	if e.is_pressed() and not e.is_echo() and Keys.of(e) == KEY_R:
		turn(); accept_event()

# your base from above, as the plan at the start of a run shows it, and the piece in hand on it
class Board extends Control:
	const CELL := 74.0
	const DIR := {"ui_left": Vector2i.LEFT, "ui_right": Vector2i.RIGHT, "ui_up": Vector2i.UP, "ui_down": Vector2i.DOWN}
	var screen: Control
	func _init() -> void:
		custom_minimum_size = Vector2(8, 8) * CELL
		focus_mode = Control.FOCUS_ALL
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	# the arrows and the D-pad move the piece; at the edge of the board they go on to what stands beside it
	func _gui_input(e: InputEvent) -> void:
		for a in DIR:
			if e.is_action_pressed(a, true):
				if screen.move(DIR[a]): accept_event()
				return
		if e is InputEventMouseButton and e.pressed:
			if e.button_index == MOUSE_BUTTON_LEFT: screen.point(Vector2i(e.position / CELL).clamp(Vector2i.ZERO, Vector2i(7, 7)))
			elif e.button_index == MOUSE_BUTTON_RIGHT: screen.turn()
			else: return
			accept_event()
		elif e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
			screen.point(Vector2i(e.position / CELL).clamp(Vector2i.ZERO, Vector2i(7, 7)))
	func _tile(c: Vector2i, face: Color, top: Color) -> void:
		var r := Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)).grow(-3)
		draw_rect(r, face)
		draw_rect(Rect2(r.position, Vector2(r.size.x, 5)), top)
	func _draw() -> void:
		for y in 8:
			for x in 8: draw_rect(Rect2(Vector2(x, y) * CELL, Vector2(CELL, CELL)).grow(-3), Color(1, 0.9, 0.7, 0.07))
		var own: Array = screen.base()
		for c in own: draw_rect(Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)).grow(2), Color("#1a0f04"))
		for c in own: _tile(c, Color("#dcab4d"), Color("#fff0c0"))
		if screen._k < 0: return
		var ok: bool = screen.fits()
		for c in screen.cells(): draw_rect(Rect2(Vector2(c) * CELL, Vector2(CELL, CELL)).grow(3), Color.WHITE)
		for c in screen.cells(): _tile(c, Color("#7fb04c") if ok else Color("#b8402c"), Color("#d3ee9a") if ok else Color("#f0a08c"))
