# The table of everyone's faction and element counts in co-op (godot/ui/core/team_counts.gd), for teams of two, three and four, on
# the starting shop, a market, the rewards, an elite's relics, a dare's prizes and the deck window: the numbers are each player's
# own, it stays clear of everything round it at three window sizes and two text sizes, its writing can be read on a Steam Deck, it
# follows the chosen card, changes in place when a partner buys or sells, and dims a player who left. A solo run has none.
# Run: godot --headless --path . -s godot/ui/tests/team_counts_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Shots := preload("res://godot/ui/tools/team_shots.gd")
const StopCard := preload("res://godot/ui/core/stop_card.gd")
const TagCounts := preload("res://godot/ui/core/tag_counts.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const Codec := preload("res://godot/net/net_codec.gd")

var main: Node
var fails := 0
var checks := 0
var catch := Catch.new()

class Catch extends Logger:
	var errors := []
	func _log_error(_f: String, file: String, line: int, code: String, why: String, _n: bool, type: int, _bt: Array[ScriptBacktrace]) -> void:
		if type == ERROR_TYPE_SCRIPT: errors.append("%s:%d %s %s" % [file, line, code, why])

func ok(cond: bool, what: String) -> void:
	checks += 1
	if cond: return
	fails += 1; print("FAIL ", what)

func frames(n := 3) -> void:
	for i in n: await process_frame

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func table(under: Node = null) -> Control:
	var all: Array = (under if under != null else main.screen).find_children("TeamCounts", "", true, false).filter(func(x): return x.is_visible_in_tree() and not x.is_queued_for_deletion())
	return all[0] if all.size() == 1 else null

func cell(t: Control, p: int, tag: String) -> Label: return t.find_child("P%d%s" % [p, tag], false, false)

func see(c: Dictionary, me := 0) -> void:
	main._coop_view(Codec.decode(Codec.encode(Coop.view(c, me))))   # as it comes over the wire
	await frames()

# every number is that player's own, as their own screens count it
func right(t: Control, c: Dictionary, at: String) -> void:
	for p in c.n:
		var own := TagCounts.count(c.runs[p])
		for tag in GD.FACTIONS + GD.ELEMENTS:
			var n := int(own.get(("f" if tag in GD.FACTIONS else "e") + tag, 0))
			var l := cell(t, p, tag)
			ok(l != null and l.text == (str(n) if n else ""), "%s: player %d's %s is %d (%s)" % [at, p + 1, tag, n, l.text if l else null])
			ok(l != null and l.has_theme_stylebox_override("normal") == (n >= 2), "%s: %s %d is on gold only with a bonus" % [at, tag, n])

func clear(t: Control, at: String, others: Array) -> void:
	var r := t.get_global_rect()
	ok(Rect2(Vector2.ZERO, main.root.size).encloses(r), "%s: on the screen (%s in %s)" % [at, r, main.root.size])
	for o in others:
		if o != null: ok(not r.grow(-1).intersects(o.get_global_rect().grow(-1)), "%s: clear of %s (%s, %s)" % [at, o.name, r, o.get_global_rect()])
	for l in t.get_children(): ok(r.grow(2).encloses(l.get_global_rect()), "%s: %s is inside the table" % [at, l.name])
	var bar = t.get_parent()
	while bar != null and not bar is PanelContainer: bar = bar.get_parent()
	ok(bar.get_global_rect().grow(1).encloses(r), "%s: its panel holds it" % at)
	for x in Small.walk(t): ok(UITheme.shrink == 0.0 or x.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [at, x.text, x.caps])

func screen_ok(c: Dictionary, me: int, at: String) -> void:
	var t := table()
	ok(t != null, at + ": the table is there")
	if t == null: return
	right(t, c, at)
	var insp = main.screen.find_child("Inspector", false, false)
	var acts: Array = main.screen.find_children("*", "Button", true, false).filter(func(b): return b.is_visible_in_tree() and not t.is_ancestor_of(b))
	clear(t, at, [insp, main.hud.get_child(0), main.team_strip] + acts)
	var first: Control = t.find_child("Face%d" % me, false, false)
	ok(range(c.n).all(func(p): return p == me or t.find_child("Face%d" % p, false, false).position.y > first.position.y), at + ": your row comes first")
	var col: Control = main.screen.get_children().filter(func(x): return x is VBoxContainer)[0]
	ok(col.get_combined_minimum_size().y <= col.size.y + 1, "%s: the column holds it (%d of %d)" % [at, col.get_combined_minimum_size().y, col.size.y])

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://team_counts/save"; steam.local_dir = "user://team_counts/steam"
	steam.delete_file("run")
	var gs: Node = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://team_counts/chronicle.json"
	root.add_child(main)
	await frames()
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		for text in ["normal", "xlarge"]:
			root.size = size; await frames(2)
			gs.access.text = text; main.apply_theme()
			for n in [2, 4]: await _team(n, "%dx%d, %s text, %d players" % [size.x, size.y, text, n])
	gs.access.text = "normal"; main.apply_theme()
	await _change()
	for n in [2, 3, 4]: await _foes(n)
	# a run of your own has none
	main.run = Run.newRun(424242); main.go(); await frames()
	ok(main.screen_name == "start_shop" and table() == null and main.screen.find_children("*", "HFlowContainer", true, false).size() > 0, "a solo run keeps its own counts alone")
	Run.addToPool(main.run, "h_fire"); main.run.offer = Run.makeOffer(main.run, "battle"); main.run.phase = "reward"; main.go(); await frames()
	ok(main.screen_name == "offer" and table() == null, "and its rewards none")
	for e in catch.errors: ok(false, e)
	print("team_counts_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func room(n: int, much := false) -> Dictionary:
	main.coop_open()
	var c: Dictionary = Shots.team(n, much)
	c.at = c.map.floors[0][0].id; Coop.link(c)
	for r in c.runs: r.phase = "map"
	return c

func _team(n: int, at: String) -> void:
	var c := room(n, true)
	var me := n - 1   # the last seat
	var r: Dictionary = c.runs[me]
	r.phase = "start-shop"; await see(c, me); await screen_ok(c, me, at + ", starting shop")
	r.shop = Run.makeShop(r); r.phase = "shop"; await see(c, me); await screen_ok(c, me, at + ", market")
	r.relics = ["r_lone", "r_humans"]   # the row of relics takes some of the column
	r.phase = "upgrade"; await see(c, me)
	r.phase = "shop"; await see(c, me); await screen_ok(c, me, at + ", market with relics")
	main.show_pool(); await frames()
	var t := table(main.deck_window())
	ok(t != null, at + ": the deck window has it")
	if t: right(t, c, at + ", deck window"); clear(t, at + ", deck window", [main.deck_window().deck, main.deck_window()._side])
	ok(Rect2(Vector2.ZERO, main.root.size).encloses(main.deck_window().get_child(1).get_child(0).get_global_rect()), at + ": the deck window is on the screen (%s)" % main.deck_window().get_child(1).get_child(0).get_global_rect())
	main.overlays_close_all()
	r.offer = Run.makeOffer(r, "battle"); r.offer.gained = {"crowns": 55, "relic": null}
	r.phase = "reward"; await see(c, me); await screen_ok(c, me, at + ", reward")
	main.screen._take_index(0); await frames()   # a full deck: one of yours goes for it
	if main.deck_window() != null:
		t = table(main.deck_window())
		ok(t != null, at + ": the swap window has it")
		if t:
			clear(t, at + ", swap window", [main.deck_window().deck, main.deck_window()._side, main.deck_window()._swap])
			var d: Dictionary = main.deck_window().take.def
			ok(t._marked == [d.faction, d.element], at + ": the building on offer is lit")
		var f: Rect2 = main.deck_window().get_child(1).get_child(0).get_global_rect()
		ok(Rect2(Vector2.ZERO, main.root.size).encloses(f), at + ": the swap window is on the screen (%s)" % f)
	else: ok(not Run.deckFull(r), at + ": a full deck swaps")
	main.overlays_close_all()
	r.offer = Run.makeOffer(r, "elite"); r.offer.relics = ["r_humans", "r_lattice", "r_dwarves"]; r.offer.gained = {"crowns": 55, "relic": null}
	await see(c, me); await screen_ok(c, me, at + ", relics")
	r.offer = {"kind": "win", "dare": "duel", "prize": r.pool.slice(0, 7).map(func(e): return e.duplicate(true)), "relics": null, "gained": {"crowns": 55, "relic": null}, "buildings": [], "rolls": []}
	await see(c, me); await screen_ok(c, me, at + ", prizes")
	main.coop_leave(); await frames()

# the map's pop-up says how many bases the enemy has and how much tougher he is for this team, before, at and past the mid-run boss
func _foes(n: int) -> void:
	var c := room(n)
	var mid := Run.planOf(c.runs[0]).find("midboss")
	for row in c.map.floors:
		var nd: Dictionary = row[0]
		if not Run.isFight(nd): continue
		await see(c)
		var P := StopCard.build(main, nd, false, func(): pass)
		var said := " ".join(P.find_children("*", "RichTextLabel", true, false).map(func(l): return l.get_parsed_text()))
		var late: bool = int(nd.floor) > mid
		var more := roundi(100 * float((GD.COOP_CFG.bossStats if nd.type == "boss" else GD.COOP_CFG.foeLate if late else GD.COOP_CFG.foeStats)[n - 1]))
		ok("%d enemy bases" % n in said and ("units +%d%% health and damage" % more in said) == (more > 0), "%d players, floor %d: %s" % [n, int(nd.floor), said])
		ok(("Every %s round, enemy buildings spawn +1\u00a0unit" % ["5th", "4th", "3rd"][n - 2] in said) == late, "%d players, floor %d: its big rounds (%s)" % [n, int(nd.floor), said])
		P.free()
	main.coop_leave(); await frames()

# a partner buys, sells and leaves while you look at your market; and the lit columns follow the card
func _change() -> void:
	root.size = Vector2i(1920, 1080); await frames(2)
	var c := room(3)
	var me: Dictionary = c.runs[0]
	me.shop = Run.makeShop(me); me.phase = "shop"
	await see(c)
	var scr = main.screen
	var t := table()
	right(t, c, "before")
	var was: String = cell(t, 1, "Humans").text
	Run.addToPool(c.runs[1], "h_light")
	await see(c)
	ok(main.screen == scr and is_instance_valid(t) and table() == t, "a partner's purchase redraws nothing else")
	ok(cell(t, 1, "Humans").text == str(int(was) + 1), "their count goes up where it stands (%s, %s)" % [was, cell(t, 1, "Humans").text])
	right(t, c, "after they buy")
	c.runs[1].pool.pop_back(); c.runs[1].pool.pop_back()
	await see(c); right(t, c, "after they sell")
	main.show_pool(); await frames()
	var w := table(main.deck_window())
	Run.addToPool(c.runs[2], "d_fire"); await see(c)
	right(w, c, "in the deck window"); right(t, c, "and under it")
	main.overlays_close_all()
	c.away[1] = true; await see(c)
	ok(cell(t, 1, "Fire").self_modulate.a < 0.6 and cell(t, 2, "Fire").self_modulate.a == 1.0 and t.find_child("Face1", false, false).modulate.a < 0.6, "a player who left is dim")
	right(t, c, "and their counts stay")
	# your own purchase draws the screen again, with the new counts
	me.crowns = 500.0
	for i in me.shop.items.size():
		if me.shop.items[i].kind == "building" and Run.shopBuy(me, i): break
	await see(c)
	ok(main.screen != scr and table() != null, "your own purchase redraws it")
	right(table(), c, "after you buy")
	# the columns of the card in the sheet
	var sh = main.screen._shelf
	for j in sh.items.size():
		sh.select(j, false)
		var it: Dictionary = sh.items[j]
		ok(table()._marked == (it.brings.keys() if it.get("brings", {}).size() else [it.def.faction, it.def.element] if it.get("def") != null else []), "%s lights its own columns" % (it.def.name if it.get("def") else it.name))
	main.screen.deck.select(0, true)
	var d: Dictionary = main.screen.deck.items[0].def
	ok(table()._marked == [d.faction, d.element], "and so does a building of yours")
	# nothing on the table is a button
	ok(table().find_children("*", "BaseButton", true, false).is_empty(), "there is nothing to press on it")
	main.coop_leave(); await frames()
