# Your deck on screen (rules: run.gd deckSize): a card for every building you own and an empty place for each one you could still
# take. Used by the deck window (deck_window.gd), the market and the starting shop. It is a shelf (shelf.gd), so mouse, touch, keyboard
# and controller choose a card the same way; choosing one shows its sheet, with Sell under it where selling is open.
extends "res://godot/ui/core/shelf.gd"

const Run := preload("res://godot/run/run.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")

var main: Node
var keys: Array = []        # the pool key of each card
var places: Array = []      # the empty places, and the ones the tier Dead Weight fills

# the deck it shows: yours, or a teammate's (coop.gd seen), which is only to look at
var run: Dictionary
var whose := -1

# o: {run and whose (a teammate's, and their number in player_colors.gd), inspector, width (the widest a card gets), room (the width there is), sell (selling is open), sel (a pool key), quiet (shelf.gd)}
func build(m: Node, o := {}) -> GridContainer:
	main = m
	run = o.get("run", main.run)
	whose = int(o.get("whose", -1))
	var heavy = Run.tierRule(run, "weight")
	var stones := int(heavy.slots) if heavy != null else 0
	var n := maxi(Run.deckSize(run), run.pool.size()) + stones
	var cols := maxi(4, ceili(n / 2.0))   # always two rows
	var gap := 12
	keys = run.pool.map(func(e): return e.key)
	var w := minf(float(o.get("width", 190)), floorf((float(o.get("room", 1040)) - gap * (cols - 1)) / cols))
	setup(run.pool.map(func(e): return _card(e, bool(o.get("sell", false)))), {"columns": cols, "width": w, "gap": gap, "inspector": o.get("inspector"), "sel": keys.find(o.get("sel", "")), "quiet": o.get("quiet", false)})
	for i in n - run.pool.size(): _place(w, i >= n - run.pool.size() - stones)
	tree_entered.connect(_even, CONNECT_ONE_SHOT | CONNECT_DEFERRED)   # the writing has its size once it is on the screen
	# with a controller, A on the chosen card goes on to its Sell button
	activated.connect(func(_i):
		var b := inspector.find_child("Sell", true, false) if inspector != null else null
		if b != null: b.grab_focus())
	return self

# the more buildings, the smaller their cards: a name of two lines needs more height on those than the picture's shape gives, so all get it
func _even() -> void:
	var h: float = tiles.reduce(func(m, t): return maxf(m, t._face.get_combined_minimum_size().y), 0.0)
	for c in tiles + places: c.custom_minimum_size.y = maxf(c.custom_minimum_size.y, h)

func _card(e: Dictionary, sell: bool) -> Dictionary:
	var d: Dictionary = Run.defFor(e)
	var lv: int = main.starts_at(e, run)
	var it := {"def": d, "whose": whose, "foot": "Lv %d" % lv if lv > 1 else "",
		"detail": func(): return Kit.sheet(d, {"picture": main.pictures.picture(d, false, whose), "title": main.pool_title(e, run), "level": lv, "mine": run})}
	if sell and Run.canSell(main.run, e.key): it.actions = func(): return [_sell_btn(e.key)]
	return it

func _sell_btn(k: String) -> Button:
	var s := Kit.btn("Sell  +%d" % int(Run.sellValue(main.run, k)), "", null, "", "coin")
	s.name = "Sell"
	s.icon = Icons.run_icon("crown", 64)
	s.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	s.custom_minimum_size = Vector2(240, 70)
	s.pressed.connect(func(): main.ask(s, {"title": "Sell %s?" % Run.defFor(Run.entry(main.run, k)).name, "yes": s.text, "crowns": true, "do": main.run_act.bind("shopSell", [k])}))
	return s

# a place with nothing in it; the tier Dead Weight's hold its stones
func _place(w: float, stones: bool) -> void:
	var p := Panel.new()
	p.custom_minimum_size = Vector2(w, w * 1.52)
	p.mouse_filter = Control.MOUSE_FILTER_PASS if stones else Control.MOUSE_FILTER_IGNORE
	var s := StyleBoxFlat.new()
	s.bg_color = Color(0.05, 0.03, 0.03, 0.45)
	s.border_color = Color(0.72, 0.57, 0.25, 0.45)
	s.set_border_width_all(2)
	s.set_corner_radius_all(12)
	p.add_theme_stylebox_override("panel", s)
	if stones:
		var ic := Kit.icon(Icons.tier("weight", 192), int(w * 0.62))
		ic.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		ic.grow_horizontal = Control.GROW_DIRECTION_BOTH; ic.grow_vertical = Control.GROW_DIRECTION_BOTH
		ic.modulate = Color(1, 1, 1, 0.75)
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.add_child(ic)
		p.tooltip_text = Run.tierRule(run, "weight").name
	add_child(p)
	places.append(p)

# the chosen building's pool key, "" when none is
func key() -> String: return keys[sel] if sel >= 0 else ""
