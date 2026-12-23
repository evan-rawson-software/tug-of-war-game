# The inventory on screen (rules: godot/run/bag.gd): the grid with every building you own in its real shape, and beside
# it a shelf where pieces can wait while you move others about. Used by the inventory itself (inventory.gd), the market
# and the starting shop.
#   Mouse:      drag a piece; the right button, the wheel or R turns it. A click chooses it.
#   Touch:      drag; a second finger's tap, or the sheet's Turn button, turns it.
#   Controller: the D-pad moves over the tiles, A lifts a piece and puts it down, Y turns it, B puts it back.
# Dropping a piece on others moves those to the shelf. Nothing is saved until every piece has a place; then the whole
# layout goes to the rules at once (main.bag_arrange). A building being taken (`hold`) waits on the shelf the same way
# and is only taken with the screen's own Buy or Take button, once everything fits (`ready_changed`).
extends Control

const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Bag := preload("res://godot/run/bag.gd")
const Piece := preload("res://godot/ui/core/bag_piece.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")

signal chosen(key: String)          # a piece was chosen ("" when none is)
signal ready_changed(ok: bool)      # everything has a place (or no longer has)
signal sold(key: String)            # dropped on the stall
signal tray_changed(on: bool)       # pieces wait on the shelf (or none do any more)

const RIM := 14.0
const COUNTS := 146.0

var main: Node
var cell := 92.0
var layout := {}                    # pool key (and "new") -> [x, y, r], or null while it waits on the shelf
var sel := ""
var new_id := ""                    # the building being taken, "" when none is
var new_roll = null                 # and its stat roll
var can_sell := false
var _side := false                  # the shelf stands right of the grid, not under it
var _shelf_px := 170.0
var _more := 0.0                    # how far a side column runs on under the grid (stretch)
var _top := COUNTS + 4              # where a side shelf begins (under the counts)
var _always := false                # the shelf and the stall show the whole time (a building waits for room); else only when used
var _tray := false
var _carry := true                   # the shelf also shows while a piece is carried
var _open := {}
var _heap: Array = []               # the tiles under rubble
var _pieces := {}                   # key -> Piece
var _aside: Array = []              # keys on the shelf, in the order they came
var _over: Control                  # drawn over the pieces: where the held one would land, and the controller's cursor
var _stall: Control
var _stall_l: Label
var _counts: Control                # the faction and element counts, over a side shelf
var _held := {}                     # {key, grip (the tile of the piece it is held by), was, keys (lifted with keys)}
var _press := {}                    # a mouse press that may become a drag
var _at := Vector2.ZERO             # the pointer
var _cur := Vector2i.ZERO           # the controller's tile; y == grid height: on the shelf, x = its place there
var _ok := true

# o: {cell, side (the shelf is right of the grid), shelf (its height, or width with side), tray (a side shelf's height at the
# foot, with the space over it left to the screen; without it the faction and element counts stand there), always, sell}
func setup(m: Node, o := {}) -> Control:
	main = m
	cell = float(o.get("cell", 92))
	_side = bool(o.get("side", false))
	_shelf_px = float(o.get("shelf", 170))
	can_sell = bool(o.get("sell", false))
	_always = bool(o.get("always", false))
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP
	var g := grid_px()
	custom_minimum_size = Vector2(g.x + 14 + _shelf_px, g.y) if _side else Vector2(g.x, g.y + 14 + _shelf_px)
	size = custom_minimum_size
	_carry = not o.has("tray")
	if o.has("tray"): _top = g.y - float(o.tray) + 8
	_over = Control.new(); _over.mouse_filter = Control.MOUSE_FILTER_IGNORE; _over.z_index = 2
	_over.size = size
	_over.draw.connect(_draw_over)
	add_child(_over)
	if _side and not o.has("tray"):
		_counts = Kit.panel("DarkCard", TagCounts.new().setup(main.run))
		_counts.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_counts.position = Vector2(g.x + 22, -8)
		_counts.size = Vector2(_shelf_px - 8, COUNTS)
		_counts.minimum_size_changed.connect(_fit_counts, CONNECT_DEFERRED)
		add_child(_counts)
	if can_sell: _make_stall()
	mouse_exited.connect(func(): if _held.is_empty(): mouse_default_cursor_shape = Control.CURSOR_ARROW)
	focus_entered.connect(func():
		if _keyed() and _cursor_key() != "": choose(_cursor_key())   # the sheet shows the piece under the cursor, not the ware left behind
		_over.queue_redraw())
	focus_exited.connect(func(): _put_back(); _over.queue_redraw())
	refresh()
	return self

# a side shelf begins under the counts, which take a row more with every few factions and elements
func _fit_counts() -> void:
	_counts.size = Vector2(_shelf_px - 8, COUNTS)   # grows to what it holds
	var top := _counts.size.y + 4
	if is_equal_approx(top, _top): return
	_top = top
	if _stall:
		_stall.position = _stall_rect().position
		_stall.size = _stall_rect().size
	_lay_shelf()
	queue_redraw()
	_over.queue_redraw()

# lets the side column run on past the grid, for a screen that puts something of its own under the grid
func stretch(more: float) -> void:
	if is_equal_approx(more, _more): return
	_top += more - _more
	_more = more
	custom_minimum_size.y = grid_px().y + more
	size = custom_minimum_size
	_over.size = size
	if _stall:
		_stall.position = _stall_rect().position
		_stall.size = _stall_rect().size
	_lay_shelf()
	queue_redraw()
	_over.queue_redraw()

func grid_px() -> Vector2:
	var C := Bag.cfg()
	return Vector2(int(C.w), int(C.h)) * cell + Vector2(RIM, RIM) * 2
func _org() -> Vector2: return Vector2(RIM, RIM)
func shelf_rect() -> Rect2:
	var g := grid_px()
	return Rect2(g.x + 22, _top, _shelf_px - 8, g.y + _more - _top + 8) if _side else Rect2(0, g.y + 14, g.x, _shelf_px)

# reads the run again (a building bought, sold, or the first look); pieces that were moved about but not settled stay moved
func refresh() -> void:
	var run: Dictionary = main.run
	_open = Bag.open_tiles(run)
	_heap = Bag.rubble(run)
	var now := Bag.layout_of(run)
	# a screen drawn again after a buy or a sale finds the pieces that were still being moved about
	var keep: Dictionary = main.bag_loose.layout if main.bag_loose.has("layout") else layout
	var unsettled: bool = main.bag_loose.has("layout") or not _aside.is_empty()
	if main.bag_loose.has("layout"): 
		new_id = main.bag_loose.new
		new_roll = main.bag_loose.get("roll")
	layout = {}
	for k in now: layout[k] = keep[k] if unsettled and keep.has(k) else now[k]
	if new_id != "": layout[Bag.NEW] = keep.get(Bag.NEW)
	_held = {}
	for k in _pieces.keys():
		if not layout.has(k):
			_pieces[k].queue_free(); _pieces.erase(k)
	for k in layout:
		if not _pieces.has(k): _add_piece(k)
		_pieces[k].rest(k != Bag.NEW and Run.resting(run) == k)
	_aside = _aside.filter(func(k): return layout.has(k) and layout[k] == null)
	for k in layout:
		if layout[k] == null and not (k in _aside): _aside.append(k)
	if sel != "" and not layout.has(sel): choose("")
	# what each building sells for, wherever selling is open
	var selling: bool = can_sell and Run.canSell(run)
	for k in _pieces: _pieces[k].set_tag(int(Run.sellValue(run, k)) if selling and k != Bag.NEW and Run.canSell(run, k) else 0)
	if _counts: _counts.get_child(0).refresh(run, waiting_def())
	_settle(false)

func _add_piece(k: String) -> void:
	var p := Piece.new()
	var e = Run.entry(main.run, k)
	p.setup(def_of(k), cell, int(layout[k][2]) if layout[k] != null else 0, main.starts_at(e))
	_pieces[k] = p
	add_child(p)
	move_child(_over, -1)

func def_of(k: String) -> Dictionary:
	if k != Bag.NEW: return Run.defFor(Run.entry(main.run, k))
	return Run.offerDef(new_id, new_roll)

# the building that isn't yours until it has a place, or null
func waiting_def(): return def_of(Bag.NEW) if new_id != "" else null

# a building waits on the shelf until it has a place ("" lets it go)
func hold(id: String, roll = null) -> void:
	if id == new_id: return
	if new_id != "":
		if sel == Bag.NEW: sel = ""
		layout.erase(Bag.NEW)
		_aside.erase(Bag.NEW)
		new_id = ""
		main.bag_loose = {} if _aside.is_empty() else {"layout": layout.duplicate(), "new": ""}
		refresh()
	if id != "":
		new_id = id
		new_roll = roll
		main.bag_loose = {"layout": layout.duplicate(), "new": id, "roll": roll}
		main.bag_loose.layout[Bag.NEW] = null
		refresh()
	if id != "":
		var at = Bag._snug(_open, Bag.taken(main.run, layout), Bag.shape(GD.DEF[id])) if _aside == [Bag.NEW] else null
		if at != null:
			layout[Bag.NEW] = at
			_aside.erase(Bag.NEW)
			_pieces[Bag.NEW].set_turn(at[2])
			_settle(false)

# closing without settling: every piece goes back to where the rules have it
func let_go() -> void:
	_held = {}
	main.bag_loose = {}

func has_stall() -> bool: return _stall != null

# pieces on the shelf, the carried one aside
func waiting() -> bool: return _aside.any(func(k): return _held.is_empty() or _held.key != k)
# an empty shelf doesn't show (Evan's pictures, 2026-12-22: empty trays took a lot of space): only while something waits or is carried
func _tray_on() -> bool: return _always or waiting() or (_carry and not _held.is_empty() and not _held.keys)

# the chosen building's sheet with its Turn and Sell buttons, for the screen's parchment
func fill_sheet(box: Container, k: String) -> void:
	if k == "" or not layout.has(k):
		box.add_child(Kit.spacer(0, 0, true))
		return
	var d := def_of(k)
	var e = Run.entry(main.run, k)
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var body := Kit.sheet(d, {"picture": main.pictures.picture(d), "title": main.pool_title(e), "level": main.starts_at(e),
		"brings": TagCounts.brings(main.run, d) if k == Bag.NEW else {}, "gold": k == Bag.NEW})
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	box.add_child(sc)
	var h := Kit.hbox(12)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	if Bag.turns(Bag.shape(d)).size() > 1:
		var t := Kit.btn("Turn", "", func(): turn_piece(k), "alt")
		t.icon = Icons.glyph("reroll", Color("#f4e4c1"), 40)
		t.name = "Turn"
		t.custom_minimum_size = Vector2(200, 64)
		h.add_child(t)
	if e != null and has_stall() and Run.canSell(main.run, k):
		var s := Kit.btn("Sell  +%d" % int(Run.sellValue(main.run, k)), "", null, "", "coin")
		s.icon = Icons.run_icon("crown", 64)
		s.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		s.custom_minimum_size = Vector2(200, 64)
		Kit.two_tap(s, "Sell?", func(): sell(k))
		h.add_child(s)
	box.add_child(h)

func all_placed() -> bool: return _aside.is_empty() and _held.is_empty()

# ---------- laying out ----------
func _settle(save := true) -> void:
	for k in layout:
		var p: Control = _pieces[k]
		if layout[k] == null or (not _held.is_empty() and _held.key == k): continue
		p.set_cell(cell)
		p.set_turn(int(layout[k][2]))
		p.position = _org() + Vector2(int(layout[k][0]), int(layout[k][1])) * cell
		p.z_index = 0
	_lay_shelf()
	# lower pieces stand in front of the ones behind them
	var ks: Array = layout.keys().filter(func(k): return layout[k] != null)
	ks.sort_custom(func(a, b): return _foot(a) < _foot(b))
	for k in ks: move_child(_pieces[k], -1)
	move_child(_over, -1)
	for k in _pieces: _pieces[k].lift(k == sel)
	var ok := all_placed()
	if ok and save and new_id == "": main.bag_arrange(layout.duplicate())
	if _held.is_empty(): main.bag_loose = {} if ok and new_id == "" else {"layout": layout.duplicate(), "new": new_id, "roll": new_roll}
	if ok != _ok or save:
		_ok = ok
		ready_changed.emit(ok)
	_show_stall()
	if waiting() != _tray:
		_tray = waiting()
		tray_changed.emit(_tray)
	queue_redraw()
	_over.queue_redraw()

func _foot(k: String) -> int:
	return (int(layout[k][1]) + _pieces[k].span().y) * 100 + int(layout[k][0])

# pieces waiting on the shelf, side by side and small enough to fit
func _lay_shelf() -> void:
	var r := _shelf_room()
	var ks: Array = _aside.filter(func(k): return _held.is_empty() or _held.key != k)
	if ks.is_empty(): return
	var px := cell
	for tries in 12:
		var x := 0.0
		var y := 0.0
		var row := 0.0
		var fit := true
		for k in ks:
			var p: Control = _pieces[k]
			p.set_cell(px)
			if x > 0 and x + p.size.x > r.size.x:
				x = 0; y += row + 10; row = 0
			if x + p.size.x > r.size.x or y + p.size.y > r.size.y: fit = false
			p.position = r.position + Vector2(x, y)
			p.z_index = 0
			x += p.size.x + 14
			row = maxf(row, p.size.y)
		if fit: break
		px *= 0.86

func _shelf_room() -> Rect2:
	var r := shelf_rect().grow_individual(-16, -14, -16, -14)
	if can_sell: r.size.x -= 190
	return r

# ---------- the stall: it shows while a piece is carried, and dropping the piece there sells it ----------
func _stall_rect() -> Rect2:
	var r := shelf_rect().grow(-12)
	return Rect2(r.end.x - 176, r.position.y, 176, r.size.y)

func _make_stall() -> void:
	var h := Kit.hbox(10)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	_stall_l = Kit.label("", "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER)
	h.add_child(_stall_l)
	h.add_child(Kit.icon(Icons.run_icon("crown", 96), 40))
	_stall = Kit.panel("StoneHi", h)
	_stall.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var r := _stall_rect()
	_stall.position = r.position
	_stall.size = r.size
	add_child(_stall)
	move_child(_stall, 0)

func _show_stall() -> void:
	if _stall == null: return
	var k: String = _held.key if not _held.is_empty() else sel
	var good: bool = k != "" and k != Bag.NEW and Run.entry(main.run, k) != null and Run.canSell(main.run, k)
	_stall.visible = (good and not _held.is_empty() and not _held.keys and _tray_on()) or ((_always or new_id != "") and Run.canSell(main.run))
	if not good or _armed != k: _stall_armed = false
	_stall_l.text = "Sell" if not good else ("Sell?" if _stall_armed else "Sell\n+%d" % int(Run.sellValue(main.run, k)))
	_stall.modulate = Color(1.4, 1.3, 1.05) if good and _stall_rect().has_point(_at) else (Color.WHITE if good else Color(1, 1, 1, 0.6))

# a click on the stall sells the chosen building; it asks once first
var _stall_armed := false
func _press_stall() -> void:
	if sel == "" or sel == Bag.NEW or not Run.canSell(main.run, sel):
		GameAudio.ui("deny")
		return
	if _stall_armed and _armed == sel: sell(sel); return
	_armed = sel
	_stall_armed = true
	Kit.sfx("click")
	_show_stall()

func sell(k: String) -> void:
	if k == "" or k == Bag.NEW or not Run.canSell(main.run, k):
		GameAudio.ui("deny")
		return
	_held = {}
	_aside.erase(k)
	if sel == k: sel = ""
	Kit.sfx("coin")
	sold.emit(k)

# ---------- choosing, lifting, turning, dropping ----------
func choose(k: String) -> void:
	sel = k
	for x in _pieces: _pieces[x].lift(x == sel)
	_show_stall()
	_over.queue_redraw()
	chosen.emit(k)

func _tile_at(p: Vector2) -> Vector2i:
	return Vector2i(((p - _org()) / cell).floor())

func _key_on(t: Vector2i) -> String:
	return Bag.taken(main.run, layout).get(t, Bag.NEW if _new_on(t) else "")
func _new_on(t: Vector2i) -> bool:
	return new_id != "" and layout.get(Bag.NEW) != null and t in Bag.tiles_at(GD.DEF[new_id], layout[Bag.NEW])

func _key_at(p: Vector2) -> String:
	var k := _key_on(_tile_at(p))
	if k != "": return k
	for a in _aside:
		var pc: Control = _pieces[a]
		var q := Vector2i(((p - pc.position) / pc.cell).floor())
		if q in pc.tiles: return a
	return ""

func _lift(k: String, grip: Vector2i, keys: bool) -> void:
	_held = {"key": k, "grip": grip, "was": layout[k], "keys": keys, "turn": _pieces[k].turn}
	layout[k] = null
	if not (k in _aside): _aside.append(k)
	if sel != k: choose(k)
	var p: Control = _pieces[k]
	p.set_cell(cell)
	p.z_index = 3
	Kit.sfx("page")
	queue_redraw()
	_track()

# the held piece follows the pointer (or the controller's tile), and the board shows where it would land
func _track() -> void:
	if _held.is_empty(): return
	var p: Control = _pieces[_held.key]
	var hand: Vector2 = _at
	if _held.keys:
		hand = _org() + (Vector2(_cur) + Vector2(0.5, 0.5)) * cell
		if _on_shelf(): hand = _shelf_room().position + Vector2(cell, cell) * 0.6
	p.position = hand - (Vector2(_held.grip) + Vector2(0.5, 0.5)) * cell + Vector2(0, -6)
	_show_stall()
	_over.queue_redraw()

func _on_shelf() -> bool:
	return _cur.y >= int(Bag.cfg().h) if not _side else _cur.x >= int(Bag.cfg().w)

# where the held piece would go: {at, tiles, ok, bump (the keys it would move to the shelf)}
func _landing() -> Dictionary:
	if _held.is_empty(): return {}
	var p: Control = _pieces[_held.key]
	if _held.keys and _on_shelf(): return {}
	var t: Vector2i = (_cur if _held.keys else _tile_at(_at)) - _held.grip
	var tiles: Array = p.tiles.map(func(c): return c + t)
	var C := Bag.cfg()
	if not tiles.any(func(c): return c.x >= 0 and c.y >= 0 and c.x < int(C.w) and c.y < int(C.h)): return {}
	var bump := []
	for c in tiles:
		var k := _key_on(c)
		if k != "" and not (k in bump): bump.append(k)
	return {"at": [t.x, t.y, p.turn], "tiles": tiles, "ok": tiles.all(func(c): return _open.has(c)), "bump": bump}

func turn_piece(k: String, by := 1) -> void:
	if k == "" or not _pieces.has(k): return
	var p: Control = _pieces[k]
	var ways := Bag.turns(Bag.shape(p.def))
	if ways.size() < 2: return
	if not _held.is_empty() and _held.key == k:
		# it turns about the tile it is held by
		for i in posmod(by, 4):
			var before: Array = p.tiles
			var lo := Vector2i(999, 999)
			for c in before: lo = Vector2i(mini(lo.x, -c.y), mini(lo.y, c.x))
			_held.grip = Vector2i(-_held.grip.y, _held.grip.x) - lo
			p.set_turn(p.turn + 1)
		Kit.sfx("click")
		_track()
		return
	if layout[k] == null:
		p.set_turn(p.turn + by)
		Kit.sfx("click")
		_settle(false)
		return
	# in place: about its middle, or a tile or two aside; with no room it goes to the shelf, turned
	var at: Array = layout[k]
	var used := Bag.taken(main.run, layout, k)
	if new_id != "" and k != Bag.NEW and layout.get(Bag.NEW) != null:
		for t in Bag.tiles_at(GD.DEF[new_id], layout[Bag.NEW]): used[t] = Bag.NEW
	var r := posmod(int(at[2]) + by, 4)
	var sh := Bag.turned(Bag.shape(p.def), r)
	var was: Vector2i = p.span()
	var mid := Vector2i(int(at[0]), int(at[1])) + Vector2i(floori((was.x - was.y) / 2.0), floori((was.y - was.x) / 2.0))
	var near := []
	for y in range(-2, 3):
		for x in range(-2, 3): near.append(Vector2i(x, y))
	near.sort_custom(func(a, b): return a.length_squared() < b.length_squared())
	for o in near:
		var q: Vector2i = mid + o
		if Bag.fits(_open, used, sh.map(func(c): return c + q)):
			layout[k] = [q.x, q.y, r]
			Kit.sfx("click")
			_settle()
			return
	GameAudio.ui("deny")
	_shake(p)

func _shake(p: Control) -> void:
	if Kit.calm(): return
	var x := p.position.x
	var tw := create_tween()
	for d in [6.0, -5.0, 3.0, 0.0]: tw.tween_property(p, "position:x", x + d, 0.04)

func _drop() -> void:
	if _held.is_empty(): return
	var k: String = _held.key
	if _stall != null and _stall.visible and not _held.keys and _stall_rect().has_point(_at) and k != Bag.NEW and Run.canSell(main.run, k):
		sell(k)
		return
	var l := _landing()
	if not l.is_empty() and l.ok:
		for b in l.bump:
			layout[b] = null
			if not (b in _aside): _aside.append(b)
		layout[k] = l.at
		_aside.erase(k)
		_held = {}
		Kit.sfx("page")
		_settle()
	elif l.is_empty() and (_held.keys or shelf_rect().has_point(_at)):
		_held = {}      # set down on the shelf
		_settle()
	elif _held.keys:
		GameAudio.ui("deny")
		_shake(_pieces[k])
	else:
		_put_back()

func _put_back() -> void:
	if _held.is_empty(): return
	var k: String = _held.key
	var was = _held.was
	_pieces[k].set_turn(_held.turn)
	_held = {}
	if was != null:
		layout[k] = was
		_aside.erase(k)
	_settle(false)

# what the element icon on a piece means (element_tip.gd). The pieces leave the mouse to the grid, so the grid answers for them
func _get_tooltip(at: Vector2) -> String:
	var k := _key_at(at) if _held.is_empty() else ""
	if k == "" or not _pieces[k].on_element(get_global_transform() * at): return ""
	return Kit.ElementTip.line(_pieces[k].def.element, Kit.counted(TagCounts.brings(main.run, _pieces[k].def)) if k == Bag.NEW else null)
func _make_custom_tooltip(text: String) -> Object:
	return Kit.ElementTip.view(text)

# ---------- input ----------
func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		_at = e.position
		if not _held.is_empty() and not _held.keys: _track()
		elif not _press.is_empty() and _at.distance_to(_press.at) > 7: _begin_drag()
		else: mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if _key_at(_at) != "" else Control.CURSOR_ARROW
	elif e is InputEventMouseButton:
		_at = e.position
		if e.button_index == MOUSE_BUTTON_LEFT:
			if e.pressed:
				if not _held.is_empty(): _put_back()
				var k := _key_at(_at)
				if k != "": _press = {"key": k, "at": _at}
				elif _stall != null and _stall.visible and _stall_rect().has_point(_at): _press_stall()
			else:
				if not _held.is_empty(): _drop()
				elif not _press.is_empty(): choose(_press.key)
				_press = {}
			accept_event()
		elif e.pressed and e.button_index in [MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			var by := 3 if e.button_index == MOUSE_BUTTON_WHEEL_UP else 1
			if not _held.is_empty(): turn_piece(_held.key, by)
			elif e.button_index == MOUSE_BUTTON_RIGHT and _key_at(_at) != "":
				choose(_key_at(_at)); turn_piece(sel, by)
			else: return
			accept_event()
	elif e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_R:
		if turn_now(): accept_event()
	elif has_focus():
		_keys(e)

func _begin_drag() -> void:
	var k: String = _press.key
	var p: Control = _pieces[k]
	var grip := Vector2i(((_press.at - p.position) / p.cell).floor())
	_press = {}
	_lift(k, grip, false)

# a second finger's tap turns the piece the first one holds
func _input(e: InputEvent) -> void:
	if e is InputEventScreenTouch and e.pressed and e.index == 1 and not _held.is_empty() and is_visible_in_tree():
		turn_piece(_held.key)
		get_viewport().set_input_as_handled()
	elif e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_R and not _held.is_empty():
		turn_piece(_held.key)
		get_viewport().set_input_as_handled()

# the screens' Turn shortcut: the held piece, the one under the controller's tile, or the chosen one
func turn_now() -> bool:
	if not turns_now(): return false
	turn_piece(_to_turn())
	return true

func turns_now() -> bool: return _to_turn() != ""

func _to_turn() -> String:
	return _held.key if not _held.is_empty() else (_cursor_key() if has_focus() and _keyed() and _cursor_key() != "" else sel)

func _keyed() -> bool:
	return GameSettings.pad_mode or (main.get("kbd_mode") == true)

func _cursor_key() -> String:
	if not _on_shelf(): return _key_on(_cur)
	var i := _cur.y if _side else _cur.x
	return _aside[clampi(i, 0, _aside.size() - 1)] if not _aside.is_empty() else ""

func _keys(e: InputEvent) -> void:
	var d := Vector2i.ZERO
	for a in [["ui_left", Vector2i(-1, 0)], ["ui_right", Vector2i(1, 0)], ["ui_up", Vector2i(0, -1)], ["ui_down", Vector2i(0, 1)]]:
		if e.is_action_pressed(a[0], true): d = a[1]
	if d != Vector2i.ZERO:
		if _step(d): accept_event()
	elif e.is_action_pressed("ui_accept"):
		if not _held.is_empty(): _drop()
		elif _cursor_key() != "":
			var k := _cursor_key()
			_lift(k, _cur - Vector2i(int(layout[k][0]), int(layout[k][1])) if layout[k] != null else _pieces[k].tiles[0], true)
		accept_event()
	elif e.is_action_pressed("tow_alt"):
		if turn_now(): accept_event()
	elif e.is_action_pressed("ui_cancel") and not _held.is_empty():
		_put_back()
		accept_event()
	elif e.is_action_pressed("tow_inspect") and can_sell and _held.is_empty() and _cursor_key() != "":
		if _armed == _cursor_key(): sell(_armed)
		else:
			_armed = _cursor_key()
			main.toast("Press again to sell for %d" % int(Run.sellValue(main.run, _armed)))
		accept_event()

var _armed := ""

# one tile that way; false at the edge with empty hands, so the focus can move on to the rest of the screen
func _step(d: Vector2i) -> bool:
	var C := Bag.cfg()
	var w := int(C.w)
	var h := int(C.h)
	_armed = ""
	var to := _cur + d
	# the shelf is one step past the grid; along it each step is the next piece
	if _on_shelf():
		var along := d.y if _side else d.x
		if along != 0:
			var i := (_cur.y if _side else _cur.x) + along
			if not _held.is_empty(): return true
			if i < 0 or i >= _aside.size(): return false
			_cur = Vector2i(w, i) if _side else Vector2i(i, h)
		elif (d.x < 0 if _side else d.y < 0): _cur = Vector2i(w - 1, mini(_cur.y, h - 1)) if _side else Vector2i(mini(_cur.x, w - 1), h - 1)
		else: return not _held.is_empty()
	elif to.x < 0 or to.y < 0 or (to.x >= w and not _side) or (to.y >= h and _side): return not _held.is_empty()
	elif to.x >= w or to.y >= h:
		if _held.is_empty() and _aside.is_empty(): return false
		_cur = Vector2i(w, 0) if _side else Vector2i(0, h)
	else: _cur = to
	if not _held.is_empty(): _track()
	else:
		var k := _cursor_key()
		if k != sel: choose(k)
	_over.queue_redraw()
	return true

# ---------- drawing ----------
# kept here: a texture only lives as long as something holds it, and a drawing doesn't
var _art := {"frame": Theme_.sbt("frame_dark.png", 34), "plank": Theme_.sbt("card_dark.png", 20), "focus": Theme_.sbt("focus.png", 30, Vector4.ZERO, 6.0),
	"open": Theme_.tex("bag_open.png"), "shut": Theme_.tex("bag_locked.png")}

func _draw() -> void:
	var g := grid_px()
	draw_style_box(_art.frame, Rect2(Vector2(-8, -8), g + Vector2(16, 16)))
	var C := Bag.cfg()
	for y in int(C.h):
		for x in int(C.w):
			draw_texture_rect(_art.open if _open.has(Vector2i(x, y)) else _art.shut, Rect2(_org() + Vector2(x, y) * cell, Vector2(cell, cell)), false)
	for t in _heap: _rubble(Rect2(_org() + Vector2(t) * cell, Vector2(cell, cell)), t)
	if _tray_on(): draw_style_box(_art.plank, shelf_rect())

# a tile of rubble (difficulty tier Dead Weight): a heap of cut stones, a little different on each tile
func _rubble(r: Rect2, t: Vector2i) -> void:
	draw_texture_rect(_art.open, r, false)
	var g := RandomNumberGenerator.new()
	g.seed = t.x * 31 + t.y * 7 + 5
	for s in [[0.30, 0.34, 0.25], [0.70, 0.30, 0.23], [0.52, 0.52, 0.24], [0.27, 0.70, 0.23], [0.73, 0.70, 0.26]]:
		var c := r.position + Vector2(s[0] + g.randf_range(-0.03, 0.03), s[1] + g.randf_range(-0.03, 0.03)) * cell
		var pts := PackedVector2Array()
		for i in 7: pts.append(c + Vector2.from_angle(TAU * i / 7.0 + g.randf_range(-0.25, 0.25)) * s[2] * cell * g.randf_range(0.82, 1.08))
		var col := Color("#8d8378").darkened(g.randf_range(0.0, 0.25))
		draw_colored_polygon(PackedVector2Array(Array(pts).map(func(p): return p + Vector2(0, cell * 0.045))), Color("#241a14"))
		draw_colored_polygon(pts, col)
		draw_colored_polygon(PackedVector2Array(Array(pts).map(func(p): return c + (p - c) * 0.66 - Vector2(cell, cell) * 0.025)), col.lightened(0.16))
		draw_polyline(pts + PackedVector2Array([pts[0]]), Color("#3a2f28"), 2.0, true)

func _draw_over() -> void:
	var l := _landing()
	if not l.is_empty():
		var col := Color("#8fe06a") if l.ok and l.bump.is_empty() else (Color("#f2c14e") if l.ok else Color("#e2483a"))
		for c in l.tiles:
			if not (c.x >= 0 and c.y >= 0 and c.x < int(Bag.cfg().w) and c.y < int(Bag.cfg().h)): continue
			var bad: bool = not l.ok and not _open.has(c)
			var r := Rect2(_org() + Vector2(c) * cell, Vector2(cell, cell)).grow(-3)
			var cc := col if l.ok or bad else Color("#f2c14e")
			_over.draw_rect(r, Color(cc, 0.42))
			_over.draw_rect(r, cc, false, 3.0)
	# the chosen piece's glow
	if sel != "" and _held.is_empty() and _pieces.has(sel):
		var p: Control = _pieces[sel]
		var next := {}
		for c in p.tiles:
			for s in [[Vector2i(0, -1), Vector2(0, 0), Vector2(1, 0)], [Vector2i(1, 0), Vector2(1, 0), Vector2(1, 1)], [Vector2i(0, 1), Vector2(1, 1), Vector2(0, 1)], [Vector2i(-1, 0), Vector2(0, 1), Vector2(0, 0)]]:
				if not (c + s[0] in p.tiles): next[[Vector2(c) + s[1], Vector2(c) + s[2]]] = true
		for w in [[9.0, 0.22], [5.0, 0.5], [2.5, 1.0]]:
			for seg in next:
				_over.draw_line(p.position + seg[0] * p.cell, p.position + seg[1] * p.cell, Color(Color("#ffe08a"), w[1]), w[0])
				_over.draw_circle(p.position + seg[0] * p.cell, w[0] / 2, Color(Color("#ffe08a"), w[1]))
	if has_focus() and _keyed():
		var box := Rect2(_org() + Vector2(_cur) * cell, Vector2(cell, cell))
		if _on_shelf():
			var k := _cursor_key()
			box = Rect2(_pieces[k].position, _pieces[k].size) if k != "" and _held.is_empty() else shelf_rect().grow(-6)
		_over.draw_style_box(_art.focus, box)
