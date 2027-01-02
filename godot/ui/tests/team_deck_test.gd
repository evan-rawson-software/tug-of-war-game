# A teammate's deck and relics in co-op (godot/ui/core/team_deck.gd), for teams of two, three and four: the window shows that player's own
# buildings, relics, colour and numbers and has no button that changes anything; it opens from their name on the team strip, with a mouse and
# by a controller's way, and in a battle from the button beside theirs, I, and X at their base; it stays on the screen at two
# window sizes and two text sizes; it changes in place as they buy, sell, upgrade and win relics, keeps what was chosen, dims a player who
# left, and steps from one teammate to the next. What goes over the wire holds no more than it needs. Your own Deck window shows your
# relics the same way, alone, in co-op and in a battle, and still sells.
# Run: godot --headless --path . -s godot/ui/tests/team_deck_test.gd -- --instant
extends SceneTree

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Shots := preload("res://godot/ui/tools/team_shots.gd")
const Small := preload("res://godot/ui/tools/small_text.gd")
const UITheme := preload("res://godot/ui/theme/ui_theme.gd")
const Codec := preload("res://godot/net/net_codec.gd")
const Tile := preload("res://godot/ui/core/tile.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const UpgradeView := preload("res://godot/ui/core/upgrade_view.gd")
const Players := preload("res://godot/run/player_colors.gd")

var main: Node
var gs: Node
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

func press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new(); e.action = action; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func key(k: int) -> void:
	for down in [true, false]:
		var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = down
		Input.parse_input_event(e); await frames(2)

func see(c: Dictionary, me := 0) -> void:
	main._coop_view(Codec.decode(Codec.encode(Coop.view(c, me))))   # as it comes over the wire
	await frames()

func win() -> Control:
	var w: Control = main.deck_window()
	return w if w != null and w.name == "TeamDeck" else null

func mate(p: int) -> Button: return main.team_strip.find_child("Mate%d" % p, true, false)

func cards(w: Control) -> Array: return w.deck.tiles.map(func(t): return t.find_children("*", "Label", true, false).filter(func(l): return l.theme_type_variation == "CardName")[0].text)
func relics(w: Control) -> Array: return w._relics.get_children().filter(func(b): return b is BaseButton).map(func(b): return str(b.name))
func words(n: Node) -> String: return "\n".join(n.find_children("*", "", true, false).filter(func(x): return (x is Label or x is RichTextLabel or x is Button) and not x.is_queued_for_deletion()).map(func(x): return x.get_parsed_text() if x is RichTextLabel else x.text))

# the window shows player p as their own run has them
func right(c: Dictionary, p: int, at: String) -> void:
	var w := win()
	ok(w != null and w.who == p, at + ": the window is theirs")
	if w == null: return
	var r: Dictionary = c.runs[p]
	ok(w._title.text == "%s's deck" % c.names[p] and w._title.get_theme_color("font_color") == Coop.text(p), at + ": it says whose, in their colour (%s)" % w._title.text)
	ok(cards(w) == r.pool.map(func(e): return Run.defFor(e).name), at + ": their buildings, and only those: %s" % [cards(w)])
	ok(w.deck.tiles.size() + w.deck.places.size() == Run.deckSize(r), at + ": and the places they have left")
	ok(relics(w).filter(func(x): return not x.begins_with("boon")) == r.relics, at + ": their relics: %s" % [relics(w)])
	ok((w._relics.find_child("None", false, false) != null) == relics(w).is_empty(), at + ": an empty place without any")
	ok(w.deck.whose == Players.of(p, c.n), at + ": the cards have their colour")
	# nothing to change: every button is a card, a relic, a teammate or Close
	for b in w.find_children("*", "BaseButton", true, false):
		ok(b.name == "Close" or b is Tile or b.get_parent().name in ["Faces", "Relics"], "%s: no button for %s" % [at, b.name])
	ok(not ("Sell" in words(w) or "Swap" in words(w)), at + ": nothing to sell")

func fits(at: String, w := win()) -> void:
	var screen := Rect2(Vector2.ZERO, main.root.size)
	var f: Rect2 = w.get_child(1).get_child(0).get_global_rect()
	ok(screen.encloses(f), "%s: on the screen (%s in %s)" % [at, f, screen])
	for x in [w.get("_title"), w._relics, w.deck, w._counts, w._side]: if x != null: ok(f.encloses(x.get_global_rect()), "%s: the frame holds %s (%s, %s)" % [at, x.name, x.get_global_rect(), f])
	var rows := [w._relics, w.deck, w._counts].filter(func(x): return x != null)
	for i in rows.size() - 1: ok(rows[i].get_global_rect().end.y <= rows[i + 1].get_global_rect().position.y + 1, "%s: %s stays over %s" % [at, rows[i].name, rows[i + 1].name])
	for x in Small.walk(w): ok(UITheme.shrink == 0.0 or x.caps >= UITheme.LEAST - 0.01, "%s: \"%s\" is %.1f pixels tall" % [at, x.text, x.caps])

func _go() -> void:
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://team_deck/save"; steam.local_dir = "user://team_deck/steam"
	steam.delete_file("run")
	gs = root.get_node("GameSettings")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://team_deck/chronicle.json"
	root.add_child(main)
	await frames()
	_wire()
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		for text in ["normal", "xlarge"]:
			root.size = size; await frames(2)
			gs.access.text = text; main.apply_theme()
			await _mine("%dx%d, %s text" % [size.x, size.y, text])
			for n in [2, 3, 4]: await _team(n, "%dx%d, %s text, %d players" % [size.x, size.y, text, n])
	gs.access.text = "normal"; main.apply_theme()
	root.size = Vector2i(1920, 1080); await frames(2)
	await _change()
	await _pad()
	await _mine_pad()
	await _battle()
	for e in catch.errors: ok(false, e)
	print("team_deck_test: %d checks, %d failed" % [checks, fails])
	quit(1 if fails else 0)

func room(n: int, much := false) -> Dictionary:
	main.coop_open()
	var c: Dictionary = Shots.team(n, much)
	c.at = c.map.floors[0][0].id; Coop.link(c)
	for k in c.n:
		c.runs[k].phase = "map"
		c.runs[k].relics = Shots.RELICS[k].filter(func(id): return Run.RELIC(id) != null)
	c.phase = "vote"
	return c

# what every copy is told: each player's deck and relics, and nothing they are only being offered
func _wire() -> void:
	var c := Shots.team(4, true)
	for r in c.runs: r.shop = Run.makeShop(r); r.relics = ["r_lone", "r_fire"]
	var v: Dictionary = Codec.decode(Codec.encode(Coop.view(c, 1)))
	ok(v.coop.decks.size() == 4, "a deck for every player")
	for p in 4:
		var d: Dictionary = v.coop.decks[p]
		ok(d.pool == c.runs[p].pool and d.relics == c.runs[p].relics and d.commander == c.runs[p].commander, "player %d's, as they have it" % p)
		ok(d.keys().all(func(k): return k in Coop.SEEN), "and no more: %s" % [d.keys()])
	var bare := Coop.view(c, 1); bare.coop.erase("decks")
	var more := Codec.encode(Coop.view(c, 1)).size() - Codec.encode(bare).size()
	ok(more < 4000, "it adds little to what goes out (%d bytes)" % more)
	print("  four decks of ten and their relics add %d bytes to a view of %d" % [more, Codec.encode(bare).size()])

func _team(n: int, at: String) -> void:
	var c := room(n, n != 2)
	var me := n - 1   # the last seat
	c.runs[0].relics = GD.RUN.RELICS.map(func(r): return r.id).slice(0, 5 if n < 4 else 30)   # a long Endless run
	if n == 4: c.runs[0].boons = {"vigor": 3, "haste": 12}; c.runs[0].slots = 4
	await see(c, me)
	ok(mate(me) == null and range(n).all(func(p): return p == me or mate(p) != null), at + ": every teammate's name opens, yours doesn't")
	ok(Rect2(Vector2.ZERO, main.root.size).encloses(main.team_strip.get_global_rect()), at + ": the strip is on the screen")
	for p in n:
		if p == me: continue
		var b := mate(p)
		for l in b.find_children("*", "Control", true, false): ok(b.get_global_rect().grow(3).encloses(l.get_global_rect()), "%s: %s's button holds its %s" % [at, c.names[p], l.get_class()])
		b.pressed.emit(); await frames(4)
		right(c, p, "%s, %s" % [at, c.names[p]])
		fits("%s, %s" % [at, c.names[p]])
		var w := win()
		ok(w._faces.size() == (0 if n == 2 else n - 1), at + ": a face for each teammate, when there is more than one")
		# each relic says what it does, and what its bonus does for them
		for id in c.runs[p].relics.slice(0, 7):
			w._relics.find_child(id, false, false).pressed.emit(); await frames(2)
			var said := words(w._side)
			ok(Run.RELIC(id).name in said and w.deck.sel == -1 and w._on == id, "%s: %s shows its rule (%s)" % [at, id, said.left(60)])
		# a building's numbers are theirs: their relics and boons count
		for i in w.deck.items.size():
			w.deck.select(i, true); await frames(1)
			var d: Dictionary = w.deck.items[i].def
			ok(w._on == "", at + ": a building lets go of the relic")
			if d.get("unit") == null: continue
			var hp := CT.hp(UpgradeView.sent(c.runs[p], d, 1 + Run.arriveUp(c.runs[p])).hp)
			ok(hp in words(w._side).split("\n"), "%s: %s has their health, %s" % [at, d.name, hp])
			if i > 2: break
		w.close(); await frames(2)
		ok(win() == null and main.top_overlay() == null, at + ": and it closes")
	main.coop_leave(); await frames()

# they buy, win a relic, upgrade, sell and leave while you look
func _change() -> void:
	var c := room(3)
	await see(c)
	mate(1).pressed.emit(); await frames()
	var w := win()
	w.deck.select(2, true); await frames()
	var kept: String = w.deck.key()
	var grid: Node = w.deck
	await see(c)
	ok(w.deck == grid, "a view that changes nothing of theirs redraws nothing")
	Run.addToPool(c.runs[0], "h_fire"); Run.addToPool(c.runs[2], "h_fire"); await see(c)
	ok(w.deck == grid, "nor does someone else's purchase")
	Run.addToPool(c.runs[1], "u_frost"); await see(c)
	right(c, 1, "they bought one"); ok(w.deck.key() == kept, "the building you were reading is still the one")
	c.runs[1].relics = c.runs[1].relics + ["r_horn"]; await see(c)
	right(c, 1, "they won a relic")
	w._choose("r_horn"); await frames()
	c.runs[1].pool.remove_at(0); await see(c)
	right(c, 1, "they sold one"); ok(w._on == "r_horn" and w.deck.sel == -1, "the relic you were reading is still the one")
	w.deck.select(0, true); await frames()
	var e: Dictionary = c.runs[1].pool[0]
	var was := words(w._side)
	c.runs[1].pool[0] = Run.upgraded(c.runs[1], e); await see(c)
	right(c, 1, "they upgraded one"); ok(words(w._side) != was, "its new numbers show")
	c.runs[1].pool.remove_at(0); await see(c)
	right(c, 1, "they sold the one you were reading"); ok(w.deck.sel == 0, "and the first one shows")
	c.runs[1].pool.clear(); c.runs[1].relics = []; await see(c)
	right(c, 1, "they have nothing left")
	Run.addToPool(c.runs[1], "e_storm")
	# the AI plays for them, and then they are back
	c.away[1] = true; await see(c)
	right(c, 1, "they left"); ok(w._face.modulate.a < 0.6 and mate(1).get_child(0).modulate.a < 0.6, "a player who left is dim, in the window and on the strip")
	c.away[1] = false; await see(c)
	ok(w._face.modulate.a == 1.0, "and back again")
	# to the next teammate and round again
	w._faces[2].pressed.emit(); await frames(); right(c, 2, "a click on a face")
	await press("tow_tab_next"); right(c, 1, "RB")
	await press("tow_tab_prev"); right(c, 2, "LB")
	await press("ui_cancel"); ok(win() == null, "Esc and B close it")
	# your own deck is the Deck button's, as before
	main.show_pool(); await frames()
	ok(win() == null and main.deck_window() != null and main.deck_window().find_child("Sell", true, false) != null, "the Deck button still opens yours")
	main.show_team(1); await frames(); ok(win() == null, "and nothing opens over it")
	main.deck_window().close(); await frames()
	main.show_team(0); await frames(); ok(main.deck_window() == null, "you aren't your own teammate")
	# the team moves on: the window of the last screen closes with it
	main.show_team(1); await frames()
	c.runs[0].shop = Run.makeShop(c.runs[0]); c.runs[0].phase = "shop"; c.phase = "prep"; await see(c); await frames(4)
	ok(main.screen_name == "shop" and win() == null, "the next screen comes without it")
	# at the market, while the others buy, the strip keeps the button that is being pressed
	var b := mate(1); await see(c); ok(mate(1) == b, "a view that says nothing new leaves the strip alone")
	mate(1).pressed.emit(); await frames(); right(c, 1, "over the market")
	main.coop_leave(); await frames()
	ok(main.deck_window() == null, "leaving the run closes it")
	main.run = Run.newRun(424242); main.run.phase = "map"; main.go(); await frames()
	main.show_team(1); await frames()
	ok(main.deck_window() == null and not main.team_strip.visible, "alone there is nobody to look at")

# a controller gets to every teammate's name from where its focus starts, by the D-pad alone
func _pad() -> void:
	gs.pad_mode = true; gs.input_mode_changed.emit(true)
	var c := room(4)
	for what in ["map", "shop", "reward"]:
		var me: Dictionary = c.runs[0]
		c.phase = "vote" if what == "map" else "prep"
		if what == "shop": me.shop = Run.makeShop(me)
		if what == "reward": me.offer = Run.makeOffer(me, "battle"); me.offer.gained = {"crowns": 55, "relic": null}
		me.phase = what; await see(c); await frames(4)
		main.focus_default(); await frames(2)
		var from := root.gui_get_focus_owner()
		ok(from != null, what + ": the focus starts somewhere")
		if from == null: continue
		var steps := {from: 0}; var todo := [from]
		while todo.size():
			var x: Control = todo.pop_front()
			for side in 4:
				var y := x.find_valid_focus_neighbor(side)
				if y != null and not steps.has(y): steps[y] = steps[x] + 1; todo.append(y)
		for p in [1, 2, 3]: ok(steps.has(mate(p)), "%s: the D-pad gets to %s's name" % [what, c.names[p]])
		print("  %s: %s steps of the D-pad to the teammates' names" % [what, [1, 2, 3].map(func(p): return steps.get(mate(p), -1))])
		mate(2).grab_focus(); await press("ui_accept")
		right(c, 2, what + ", with A")
		var w := win()
		ok(root.gui_get_focus_owner() == w.deck.tile(0), what + ": the focus is on their first building")
		await press("ui_right"); ok(w.deck.sel == 1, what + ": the next one shows as it is reached")
		for i in 3: if not w._relics.is_ancestor_of(root.gui_get_focus_owner()): await press("ui_up")
		ok(w._relics.is_ancestor_of(root.gui_get_focus_owner()) and w._on != "" and w.deck.sel == -1, what + ": up to their relics, which show too")
		# a purchase of theirs keeps the focus where it is
		var on: String = w._on
		c.runs[2].pool = c.runs[2].pool.duplicate(); Run.addToPool(c.runs[2], "h_fire"); await see(c)
		ok(w._on == on and root.gui_get_focus_owner() != null and str(root.gui_get_focus_owner().name) == on, what + ": and the focus stays there as they buy")
		await press("ui_cancel"); await frames()
		ok(win() == null and root.gui_get_focus_owner() == mate(2), what + ": B goes back to their name")
		# the strip is drawn again under the focus
		c.done = null; c.away[3] = not c.away[3]; await see(c)
		ok(root.gui_get_focus_owner() == mate(2), what + ": where the focus stays as the team's news comes in")
	main.coop_leave(); await frames()
	gs.pad_mode = false; gs.input_mode_changed.emit(false)

# your own Deck window has your relics too (Evan, 2027-01-02: "Yes, show mine too"), alone and in co-op, in a battle as well
func own_run(relics_: Array, more := 0) -> Dictionary:
	var r := Run.newRun(424242)
	for id in ["h_storm", "d_frost", "e_shadow", "u_fire"]: Run.addToPool(r, id)
	r.slots = more
	while more and Run.addToPool(r, "o_fire") != null: pass
	r.relics = relics_; r.phase = "map"; r.shop = null
	return r

func yours(r: Dictionary, at: String) -> Control:
	var w: Control = main.deck_window()
	ok(w != null and win() == null, at + ": your window")
	if w == null: return null
	ok((w._relics == null) if r.relics.is_empty() and r.get("boons", {}).is_empty() else relics(w).filter(func(x): return not x.begins_with("boon")) == r.relics, at + ": your relics, and no row without any")
	ok(cards(w) == r.pool.map(func(e): return Run.defFor(e).name) and w.deck.whose == -1, at + ": your buildings")
	return w

func _mine(at: String) -> void:
	var all: Array = GD.RUN.RELICS.map(func(r): return r.id)
	for many in [0, 1, 5, 30]:
		main.run = own_run(all.slice(0, many), 0 if many < 5 else 4)
		if many == 30: main.run.boons = {"vigor": 3, "haste": 12}
		main.go(); await frames(4)
		main.show_pool(); await frames(4)
		var here := "%s, %d of yours" % [at, many]
		var w := yours(main.run, here)
		fits(here, w)
		ok(w._on == "" and w.deck.sel == 0 and w.find_child("Sell", true, false) != null, here + ": it opens on your first building, which can be sold")
		for id in main.run.relics.slice(0, 7):
			w._relics.find_child(id, false, false).pressed.emit(); await frames(2)
			ok(Run.RELIC(id).name in words(w._side) and not "Sell" in words(w._side) and w._on == id, "%s: %s shows its rule" % [here, id])
		if many:   # another is read under the mouse, and the chosen one comes back
			var on: String = w._on
			w._relics.get_child(0).mouse_entered.emit(); await frames(2)
			w._relics.get_child(0).mouse_exited.emit(); await frames(2)
			ok(Run.RELIC(on).name in words(w._side), here + ": the chosen relic again once the mouse has left")
		w.deck.select(1, true); await frames(2)
		ok(w._on == "" and w.find_child("Sell", true, false) != null, here + ": a building again")
		# selling keeps the window and the relics
		main.instant = true
		main.run_act("shopSell", [w.deck.key()]); await frames(4)
		yours(main.run, here + ", sold one")
		main.deck_window().close(); await frames(2)
	# the swap window is the offer's: no relics there
	main.run = own_run(["r_lone"], 2)
	main.run.offer = Run.makeOffer(main.run, "battle"); main.run.offer.gained = {"crowns": 5, "relic": null}; main.run.phase = "reward"
	main.go(); await frames(4)
	main.screen._take_building(1); await frames(4)
	ok(main.deck_window() != null and not main.deck_window().take.is_empty() and main.deck_window()._relics == null, at + ": no relics beside an offer to swap")
	main.deck_window().close(); await frames(2)

func _mine_pad() -> void:
	gs.pad_mode = true; gs.input_mode_changed.emit(true)
	main.run = own_run(["r_lone", "r_fire"]); main.go(); await frames(4)
	main.show_pool(); await frames(4)
	var w := yours(main.run, "a controller")
	ok(root.gui_get_focus_owner() == w.deck.tile(0), "a controller starts on your first building")
	for i in 3: if not w._relics.is_ancestor_of(root.gui_get_focus_owner()): await press("ui_up")
	ok(w._relics.is_ancestor_of(root.gui_get_focus_owner()) and w._on != "", "the D-pad gets up to your relics, which show as they are reached")
	for i in 3: if w._relics.is_ancestor_of(root.gui_get_focus_owner()): await press("ui_down")
	ok(root.gui_get_focus_owner() in w.deck.tiles and w._on == "", "and down to your buildings")
	await press("ui_cancel"); ok(main.deck_window() == null, "B closes it")
	gs.pad_mode = false; gs.input_mode_changed.emit(false)

# in a battle, from the button beside theirs under your gold
func _battle() -> void:
	for n in [2, 4]:
		var c := room(n)
		await see(c)
		await Shots.fight(main, c); await frames(6)
		var scr = main.battle_node
		scr.hud.hide_banner()
		var P = scr.hud.partners
		for phase in ["build", "combat"]:
			var at := "%d players, %s" % [n, phase]
			if phase == "combat": scr.ctl.apply_round(c.away); await frames(4)
			ok(range(1, n).all(func(p): return P.find_child("Deck%d" % p, true, false) != null), at + ": a button for each teammate's deck")
			for p in range(1, n):
				var b: Control = P.find_child("Deck%d" % p, true, false)
				ok(not b.get_global_rect().intersects(P.find_child("Partner%d" % p, true, false).get_global_rect()) and Rect2(Vector2.ZERO, main.root.size).encloses(b.get_global_rect()), at + ": beside their button")
				var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = true; e.position = b.size / 2
				b.gui_input.emit(e); await frames()
				right(c, p, at); ok(scr.ctl.at == -1, at + ": the view stays where it was")
				ok(not main.holds_battle(), at + ": and the battle goes on")
				main.deck_window().close(); await frames()
			await key(KEY_I); right(c, 1, at + ", I"); await key(KEY_I); ok(win() == null, at + ": I closes it too")
			scr.visit(n - 1); await frames()
			await key(KEY_I); right(c, n - 1, at + ", I at their base"); await key(KEY_I)
			await press("tow_inspect"); right(c, n - 1, at + ", X at their base"); await press("ui_cancel")
			ok(win() == null and scr.ctl.at == n - 1, at + ": back at their base")
			scr.visit(-1); await frames()
			await press("tow_inspect"); ok(win() == null, at + ": X elsewhere does what it did")
			main.show_pool(); await frames()   # the menu's Deck button
			yours(c.runs[0], at + ", your own"); fits(at + ", your own", main.deck_window())
			main.deck_window().close(); await frames()
		scr.show_deck(1); await frames()
		main._shut_battle(); await frames()
		ok(main.deck_window() == null, "the battle's end closes it")
		main.coop_leave(); await frames()
