# The shelf (docs/cards.md): cards in a grid, and an inspector (a parchment panel the screen places, usually on the
# right) that shows the chosen card's full stat sheet and its action buttons (Take, Buy, Add). Choosing a card with
# mouse, touch, keyboard or controller is the same press. Hovering a card with a mouse shows it in the inspector too,
# without choosing it; leaving puts the chosen one back. Where relics, boons and wares are picked (`hover`) the card under the
# mouse is the chosen one, so the inspector's button is always the button of the card it shows.
extends GridContainer

const Kit := preload("res://godot/ui/core/kit.gd")
const Tile := preload("res://godot/ui/core/tile.gd")

signal chosen(i: int)
signal shown(i: int)       # the inspector was filled again
signal activated(i: int)   # pressed again while chosen, with a controller or keyboard: take it

var items: Array = []
var tiles: Array = []
var sel := -1
var inspector: Container = null      # filled with the chosen card's sheet and actions
var empty_text := ""
var other := Callable()              # fills the inspector while no card is chosen (another shelf's card, see fill)
var hover := false                   # see setup
var rested := false                  # hover: the chosen card is one the player stopped on or pressed, not one the mouse only crossed
var _from := -1                      # the last such card, while the mouse crosses others
var _moved_at := 0                   # when the mouse last moved over a card
var still := 150                     # it has stopped there once it lies still this long (ms)

# items: [{def | name + icon, height, foot, poor, sold, badge, detail: Callable -> Control, actions: Callable -> Array}]
# o: {columns, width, sel, inspector, empty, quiet (true: the inspector stays as it is until a card is chosen),
#   hover (true: the card under the mouse is chosen), keys (true: so is the one the arrow keys reach, as with a controller; hover has it too)}
func setup(list: Array, o := {}) -> GridContainer:
	items = list
	columns = int(o.get("columns", maxi(1, list.size())))
	add_theme_constant_override("h_separation", int(o.get("gap", 22)))
	add_theme_constant_override("v_separation", int(o.get("gap", 22)))
	inspector = o.get("inspector")
	empty_text = str(o.get("empty", ""))
	hover = o.get("hover", false)
	var arrows: bool = hover or o.get("keys", false)
	for i in list.size():
		var it: Dictionary = list[i]
		var t := Tile.new()
		var to := it.duplicate()
		to.width = o.get("width", 196)
		t.setup(to)
		add_child(t)
		tiles.append(t)
		t.pressed.connect(func():
			rested = true
			if _keys() and sel == i:
				activated.emit(i)
			else:
				select(i, true))
		if hover:
			t.gui_input.connect(func(e): if e is InputEventMouseMotion: _over(i))   # not mouse_entered: a card that comes to lie under a mouse nobody moves stays as it is
			t.mouse_exited.connect(func():
				_stopped()
				_moved_at = 0)
		else:
			t.mouse_entered.connect(func(): _show(i))
			t.mouse_exited.connect(func(): _show(sel))
		# with a controller each card shows as it is reached, where the shelf shows them; where the screen itself acts on the chosen
		# card (`chosen`), only A chooses one
		if inspector != null: t.focus_entered.connect(func():
			if not (_keys() if arrows else _pad()): return
			rested = true
			select(i, false))
	if not o.get("quiet", false): select(int(o.get("sel", -1)), false)
	return self

static func _pad() -> bool: return Engine.get_main_loop().root.get_node("GameSettings").pad_mode
static func _keys() -> bool:
	var main: Node = Engine.get_main_loop().root.get_node_or_null("Main")
	return _pad() or main != null and bool(main.get("kbd_mode"))

# ---------- hover: the card under the mouse is the chosen one, and stays it once the mouse goes on to the inspector ----------
func _over(i: int) -> void:
	if _pad(): return
	if i == sel: _stopped()
	else:
		if rested: _from = sel
		if _keys() and tiles.has(get_viewport().gui_get_focus_owner()): tiles[i].grab_focus()
		select(i, false)
		rested = false
	_moved_at = Time.get_ticks_msec()

func _stopped() -> void:
	if _moved_at > 0 and Time.get_ticks_msec() - _moved_at >= still: rested = true

# The inspector's button is level with the cards, so the way to it leads over other cards: once the mouse is there, the card it came from
# is back, if it didn't stop on any of those.
func _input(e: InputEvent) -> void:
	if rested or _from < 0 or not hover or not e is InputEventMouse: return
	var p: Control = inspector
	while p != null and p.name != "Inspector": p = p.get_parent_control()
	if p == null or not p.get_global_rect().has_point(e.position): return
	rested = true
	if _from < items.size(): select(_from, false)

func select(i: int, user: bool) -> void:
	sel = i if i >= 0 and i < items.size() else -1
	for k in tiles.size():
		tiles[k].selected = k == sel
	_show(sel)
	if user and sel >= 0:
		chosen.emit(sel)

func _show(i: int) -> void:
	if inspector == null:
		return
	for c in inspector.get_children():
		c.queue_free()
	shown.emit(i)
	if i >= 0 and i < items.size(): fill(inspector, i)
	elif other.is_valid(): other.call(inspector)
	elif empty_text != "": inspector.add_child(Kit.label(empty_text, "Ink", true))

# two shelves that share an inspector (the wares and the deck under them): a card chosen on one lets go of the other's
func share(b: Node) -> void:
	for p in [[self, b], [b, self]]:
		p[0].other = func(box: Container): if p[1].sel >= 0: p[1].fill(box, p[1].sel)
		p[0].shown.connect(func(i): if i >= 0 and i == p[0].sel: p[1].drop())
func drop() -> void:
	sel = -1
	rested = false; _from = -1
	for t in tiles: t.selected = false

func fill(box: Container, i: int) -> void:
	var it: Dictionary = items[i]
	var v := Kit.vbox(10)
	v.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var sc := ScrollContainer.new()
	sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var body: Control = it.detail.call() if it.has("detail") else Kit.label("", "Ink")
	body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sc.add_child(body)
	v.add_child(sc)
	if it.has("actions") and i == sel:
		var acts: Array = it.actions.call()
		if not acts.is_empty():
			var h := Kit.hbox(12)
			h.alignment = BoxContainer.ALIGNMENT_CENTER
			for b in acts: h.add_child(b)
			v.add_child(h)
	elif it.has("actions"):
		v.add_child(Kit.spacer(0, 72))   # the room the chosen card's button takes, so the sheet doesn't jump
	box.add_child(v)
	if body is VBoxContainer: _squeeze(sc, body)

# a sheet still taller than its place is drawn closer, a step at a time, rather than losing its last lines (the Lv 4 paths) under the scroll bar
func _squeeze(sc: ScrollContainer, body: VBoxContainer) -> void:
	for step in 3:
		for i in 2: await Engine.get_main_loop().process_frame
		if not is_instance_valid(sc) or not sc.is_inside_tree(): return
		var over := body.get_combined_minimum_size().y - sc.size.y
		if over <= 0.0: return
		Kit.closer(body, step, over)

func tile(i: int) -> Control:
	return tiles[i] if i >= 0 and i < tiles.size() else null
