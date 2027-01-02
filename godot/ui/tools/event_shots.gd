# Screenshots of the dares met at events, on the map, in battle and in rewards (not a test).
# Needs a display:
#   xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --rendering-driver opengl3 --windowed --resolution 1920x1080 \
#     -s godot/ui/tools/event_shots.gd -- --instant --out /some/dir [--only name] [--part events, map, prizes, battle, relics, oath, proving, vat or screens [--team 4] [--cards 7]]
extends "res://godot/ui/tools/shot_tool.gd"

const Run := preload("res://godot/run/run.gd")
const Coop := preload("res://godot/run/coop.gd")

func bargain(id: String) -> void:
	var ev := {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}
	main.run.event = ev
	main.run.phase = "event"
	main.go()
	await settle()

func take() -> void:
	by_part = true; least = 20; rest = 0.9
	await open("user://shots")
	await wait(0.5)
	main.run = Run.newRun(424242)
	main.chronicle.start_run(main.run)
	var run: Dictionary = main.run
	run.pool = []
	run.slots = 4
	for id in ["u_shadow", "e_shadow", "o_shadow", "u_storm", "h_storm", "u_fire", "d_earth"]: Run.addToPool(run, id)
	Run.leave(run)
	run.relics = ["r_lone"]
	# at a stop of act two with a battle after it
	run.at = run.map.floors.slice(6, 11).map(func(row): return row[0]).filter(func(n): return not Run.isFight(n) and Run.isFight(Run.node(run, n.next[0])))[0].id
	run.visited = [run.at]
	run.phase = "map"
	main.go(); await settle()
	var part: String = opt("--part")
	for e in Run.GD.RUN.EVENTS if part in ["", "events"] else []:
		await bargain(e.id)
		if e.id == "oath":
			for k in 3: main.screen._shelf.select(k, true)
			await settle(0.3)
		await shot("event_" + e.id)
	# every kind of event once, with two rows of cards where there is a deck, and in a team of four
	if part == "screens":
		await screens()
		return
	# the Alchemist's Vat with a small, a full and a large deck: before, with two chosen, and what came out
	const DECK := ["u_shadow", "u_frost", "h_fire", "o_shadow", "u_storm", "h_storm", "b_frost", "d_earth", "e_fire", "de_frost", "a_storm", "o_fire", "d_fire", "e_storm"]
	for n in [3, 8, 12] if part in ["", "vat"] else []:
		main.run = Run.newRun(77)
		var v: Dictionary = main.run
		v.pool = []; v.slots = 8
		for id in DECK.slice(0, n + 1): Run.addToPool(v, id, Run.rollFor(v))   # one more, since the aura can't go in
		Run.leave(v)
		v.at = v.map.floors[7][0].id; v.visited = [v.at]
		v.phase = "event"
		v.event = Run.eventFor(v, {"kind": "vat", "title": Run.GD.RUN.VAT.name})
		main.go(); await settle(); await shot("vat_%d_open" % n)
		for k in 2: main.screen._shelf.select(k, true)
		await settle(); await shot("vat_%d_chosen" % n)
		main.screen._ok.pressed.emit(); await settle(); await shot("vat_%d_got" % n)
	# the Challenge on a fresh map, its pop-up from afar and from next to it
	if part in ["", "proving"]:
		for sd in [3, 11]:
			main.run = Run.newRun(sd)
			for id in ["u_shadow", "e_shadow", "o_shadow", "u_storm"]: Run.addToPool(main.run, id)
			Run.leave(main.run)
			main.go(); await settle()
			var at: Dictionary
			for row in main.run.map.floors:
				for n in row:
					if n.has("dare"): at = n
			main.screen._scout(at.id); await settle(1.2); await shot("proving_%d" % sd)
			var from: Dictionary = main.run.map.floors[at.floor - 1].filter(func(p): return p.next.has(at.id))[0]
			main.run.at = from.id; main.run.visited = [from.id]
			main.go(); await settle(); await shot("proving_near_%d" % sd)
			main.screen._scout(at.id); await settle(1.0); await shot("proving_near_pop_%d" % sd)
	# the dare on the map, and its stop's pop-up
	main.run = run
	var clean: Dictionary = main.run.duplicate(true)
	for id in ["duel", "hourglass"] if part in ["", "map"] else []:
		main.run = clean.duplicate(true)
		await bargain(id)
		main.run_act("eventChoose", [{"key": "yes"}]); await settle()
		main.screen._scout(main.run.dare.stops[0]); await settle(0.4)
		await shot("map_" + id)
	# the prizes
	for id in ["gauntlet", "oath", "duel", "headsman"] if part in ["", "prizes"] else []:
		main.run = clean.duplicate(true)
		run = main.run
		run.phase = "event"
		run.event = {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}
		Run.eventChoose(run, {"key": "yes", "keys": run.pool.slice(0, 3).map(func(p): return p.key)})
		Run.travel(run, run.dare.stops[0])
		Run.battleSetup(run, run.pool.map(func(p): return p.key))
		Run.finishBattle(run, true)
		if id != "gauntlet": run.offer.relics = null
		main.go(); await settle(); await shot("prize_" + id)
	# what a relic does for your bonuses: a reward, a market, the row under the bar, and a building's new faction or element
	if part in ["", "relics", "oath"]:
		main.run = clean.duplicate(true)
		run = main.run
		run.relics = ["r_lone", "r_fire"]
		if part != "oath": await relics(run)
		run.phase = "event"
		run.event = {"kind": "retag", "title": "The Turncoat's Oath", "keys": run.pool.map(func(p): return p.key), "tags": Run.GD.FACTIONS + Run.GD.ELEMENTS}
		main.go(); await settle()
		main.screen._set_pick({"key": run.pool[5].key, "axis": "element", "tag": "Shadow"}); await settle(0.4); await shot("relic_oath")
		main.screen._set_pick({"key": run.pool[5].key, "axis": "faction", "tag": "Tidefolk"}); await settle(0.4); await shot("relic_oath_longest")   # the longest line still fits
	# in battle: the Headsman on the lane, your own deck across it
	for id in ["headsman", "duel", "hourglass"] if part in ["", "battle"] else []:
		main.run = clean.duplicate(true)
		run = main.run
		run.phase = "event"
		run.event = {"kind": "bargain", "id": id, "title": Run.EVENT(id).name}
		Run.eventChoose(run, {"key": "yes"})
		Run.travel(run, run.dare.stops[0])
		await fight()
		await shot("battle_" + id)
		main.battle_node.queue_free(); main.battle_node = null; main._battle_layers(false)
		await settle(0.2)

const ALL := ["u_shadow", "u_frost", "h_fire", "o_shadow", "u_storm", "h_storm", "b_frost", "d_earth", "e_fire", "de_frost", "a_storm", "o_fire", "d_fire", "e_storm"]

static func kinds() -> Array:
	return Run.GD.RUN.EVENTS.map(func(e): return {"kind": "bargain", "id": e.id, "title": e.name}) + [{"kind": "retag", "title": "Banner of Many Colours"},
		{"kind": "upgrade", "title": "The Wandering Smith"}, {"kind": "star", "title": Run.GD.RUN.STAR.name}, {"kind": "vat", "title": Run.GD.RUN.VAT.name}]

# opens the game at this event with n players, each with the first `cards` of ALL and these relics (event_text_test.gd meets them so too)
static func meet(main: Node, ev: Dictionary, n := 1, cards := 14, relics := ["r_lone", "r_fire"]) -> void:
	var r: Dictionary
	var c := {}
	if n > 1:
		main.coop_open()
		c = Coop.newCoop(77, ["Evan", "Sam", "Robin the Unusually Long Name", "Kit"].slice(0, n), ["magra", "ilvane", "odrane", "hadrum"].slice(0, n))
		c.at = c.map.floors[0][0].id
		r = c.runs[0]
	else:
		main.run = Run.newRun(77)
		r = main.run
	r.pool = []; r.slots = 8
	for id in ALL.slice(0, cards): Run.addToPool(r, id, Run.rollFor(r))
	if n == 1:
		Run.leave(r)
		r.at = r.map.floors[7][0].id; r.visited = [r.at]
	else:
		for x in c.runs: x.phase = "map"
		Coop.link(c)
	r.relics = relics.duplicate()
	r.phase = "event"
	r.event = Run.eventFor(r, ev)
	if n > 1: main._coop_view(Coop.view(c, 0))
	else: main.go()

func screens() -> void:
	var n := int(opt("--team", "1"))
	var cards := int(opt("--cards", "14"))
	for ev in kinds():
		var what := "%s_%dp_%d" % [ev.get("id", ev.kind), n, cards]
		if not want(what) or n == 1 and ev.get("id") == "sundered": continue
		meet(main, ev, n, cards)
		await settle()
		await shot(what)
		if n > 1: main.coop_leave(); await process_frame

# plays the battle into its third round, with the Headsman well up the lane
func fight() -> void:
	main.go()
	await wait(2.5)
	var scr = main.battle_node
	scr.hud.hide_banner()
	for k in 3:
		for i in 2:
			if scr.ctl.loadout_ids().is_empty(): break
			scr.ctl.pick_card(scr.ctl.loadout_ids()[0])
			var cells: Array = scr.ctl.ok_cells().keys()
			if cells.size(): scr.ctl.cell_tap(cells[0].x, cells[0].y)
			scr.ctl.deselect()
		scr.ctl.start_round()
		var guard := 0
		while not scr.ctl.is_build() and scr.ctl.st.phase != "over" and guard < (200 if k < 2 else 3):
			guard += 1
			scr.ctl.advance(2.0 if k < 2 else 1.0)
			await process_frame
	await settle(1.0)
	scr.hud.hide_banner()

func relics(run: Dictionary) -> void:
	run.phase = "reward"
	run.offer = Run.makeOffer(run, "elite")
	run.offer.gained = {"crowns": 55, "relic": null}
	run.offer.relics = ["r_shadow", "r_storm", "r_pennant"]
	main.go(); await settle(); await shot("relic_reward")
	main.screen.shelf.select(1, true); await settle(0.3); await shot("relic_reward_no_step")
	run.offer = null
	run.phase = "shop"
	run.crowns = 500.0
	run.shop = Run.makeShop(run)
	for it in run.shop.items:
		if it.kind == "relic": it.id = "r_shadow"; it.sold = false
	main.go(); await settle()
	for i in run.shop.items.size():
		if run.shop.items[i].kind == "relic": main.screen._shelf.select(i, true); break
	await settle(0.3); await shot("relic_market")
	run.shop = null
	run.phase = "map"
	main.go(); await settle()
	main.hud._show_tip("r_fire", main.hud._row.get_child(1)); await settle(0.2); await shot("relic_row")
	main.hud._hide_tip()
