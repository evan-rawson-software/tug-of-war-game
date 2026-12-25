# The shelf (docs/cards.md): cards in a grid, and an inspector (a parchment panel the screen places, usually on the
# right) that shows the chosen card's full stat sheet and its action buttons (Take, Buy, Add). Choosing a card with
# mouse, touch, keyboard or controller is the same press. Hovering a card with a mouse shows it in the inspector too,
# without choosing it; leaving puts the chosen one back.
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

# items: [{def | name + icon + line, width, height, foot, poor, sold, badge, detail: Callable -> Control, actions: Callable -> Array}]
# o: {columns, width, sel, inspector, empty, quiet (true: the inspector stays as it is until a card is chosen)}
func setup(list: Array, o := {}) -> GridContainer:
	items = list
	columns = int(o.get("columns", maxi(1, list.size())))
	add_theme_constant_override("h_separation", int(o.get("gap", 22)))
	add_theme_constant_override("v_separation", int(o.get("gap", 22)))
	inspector = o.get("inspector")
	empty_text = str(o.get("empty", ""))
	for i in list.size():
		var it: Dictionary = list[i]
		var t := Tile.new()
		var to := it.duplicate()
		to.width = it.get("width", o.get("width", 196))
		t.setup(to)
		add_child(t)
		tiles.append(t)
		t.pressed.connect(func():
			var main: Node = Engine.get_main_loop().root.get_node_or_null("Main")
			var keys: bool = Engine.get_main_loop().root.get_node("GameSettings").pad_mode or (main != null and bool(main.get("kbd_mode")))
			if keys and sel == i:
				activated.emit(i)
			else:
				select(i, true))
		t.mouse_entered.connect(func(): _show(i))
		t.mouse_exited.connect(func(): _show(sel))
		# with a controller each card shows as it is reached, where the shelf shows them; where the screen itself acts on the chosen
		# card (`chosen`), only A chooses one
		if inspector != null: t.focus_entered.connect(func(): if Engine.get_main_loop().root.get_node("GameSettings").pad_mode: select(i, false))
	if not o.get("quiet", false): select(int(o.get("sel", -1)), false)
	return self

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

func tile(i: int) -> Control:
	return tiles[i] if i >= 0 and i < tiles.size() else null
