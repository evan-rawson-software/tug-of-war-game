# Picking a commander: Random (Evan, 2027-01-01: "Random starting class option"), alone and in co-op, and the cards that say what each one does
# before anyone is picked ("In coop lobby, need a way to see what each person does without having to select them. Also the starter building needs
# a hover tooltip"). This copy is the whole game and the host, its teammates bare sessions over localhost.
# Run: godot --headless --path . -s godot/ui/tests/commander_pick_test.gd -- --instant
extends SceneTree

const CoopSession := preload("res://godot/net/coop_session.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Progress := preload("res://godot/ui/core/progress.gd")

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
	if not cond: fails += 1; print("FAIL ", what)

func frames(n := 4) -> void:
	for i in n: await process_frame

func until(cond: Callable, sec := 15.0) -> bool:
	var to := Time.get_ticks_msec() + int(sec * 1000)
	while not cond.call():
		if Time.get_ticks_msec() > to: return false
		await process_frame
	return true

func _init() -> void:
	OS.add_logger(catch)
	_go.call_deferred()

func find(named: String) -> Control: return main.screen.find_child(named, true, false)
func tips() -> Control: return main.screen._tips
func said() -> String: return "" if tips().card == null else " | ".join(tips().card.find_children("*", "Label", true, false).map(func(l): return l.text))

func move_to(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = root.get_final_transform() * at
	e.global_position = e.position
	root.push_input(e)
	await frames(5)
func point(named: String) -> void: await move_to(find(named).get_global_rect().get_center())

func press(action: String) -> void:
	for down in [true, false]:
		var e := InputEventAction.new()
		e.action = action; e.pressed = down
		Input.parse_input_event(e)
		await frames(3)

func _go() -> void:
	gs = root.get_node("GameSettings")
	var steam: Node = root.get_node("SteamService")
	steam.save_dir = "user://commander_pick_test/save"; steam.local_dir = "user://commander_pick_test/steam"
	steam.delete_file("run"); steam.delete_file("progress")
	gs.guide.done = true
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = "user://commander_pick_test/chronicle.json"
	root.add_child(main)
	main.chronicle.clear_all()
	main.progress.load_from(steam, main.chronicle.store)
	await frames()
	_draws()
	await _solo(steam)
	await _room()
	await frames()
	ok(catch.errors.is_empty(), "no script errors: %s" % [catch.errors.slice(0, 4)])
	print("commander pick test: %d checks, %d failures" % [checks, fails])
	quit(1 if fails else 0)

# ---------- who Random becomes ----------
func _draws() -> void:
	var n := {}
	for i in 4000: var who := Run.drawn(Run.RANDOM); n[who] = n.get(who, 0) + 1
	ok(n.size() == Run.COMMANDERS().size() and n.values().min() > 280 and n.values().max() < 540, "all of them come up, as often as each other (%s)" % n)
	ok(range(50).all(func(_i): return Run.drawn(Run.RANDOM, ["oren", "pell"]) in ["oren", "pell"]), "only from the ones it may be")
	ok(Run.drawn("pell") == "pell", "a picked one stays")
	ok(GD.commander(Run.RANDOM) == null, "no commander has its name")

func _solo(steam: Node) -> void:
	var P = main.progress
	for id in P.by: P.by[id] = {"open": {"magra": 2, "odrane": 1}.get(id, 0), "last": 0, "endless": false}
	ok(P.can_lead(0).size() == 10 and P.can_lead(1) == ["magra", "odrane"] and P.can_lead(2) == ["magra"] and P.open_for(Run.RANDOM) == 2, "it offers the tiers somebody has open")
	main.show_screen("commander"); await frames()
	var d = main.screen
	ok(d._cards.keys()[-1] == Run.RANDOM and d.id == "magra", "Random is the last card")
	d._cards.random[0].pressed.emit(); await frames()
	ok(d.id == Run.RANDOM and find("Brings") == null and find("Pool").get_child_count() == 10, "picked, it shows everybody")
	d.choose(1); await frames()
	ok(d.tier == 1 and find("Pool").get_children().map(func(f): return f.tooltip_text).size() == 2, "on tier I the two who have it")
	d.choose(3)
	ok(d.tier == 1 and d._said.find_children("*", "Label", true, false).any(func(l): return l.text == "To unlock: win on tier II with any commander."), "a tier nobody has is locked")
	var seen := {}
	find("Begin").pressed.emit(); await frames(1)
	for i in 30:
		main.show_screen("commander"); await frames(1)
		ok(main.screen.id == Run.RANDOM and main.screen.tier == 1, "it is still picked next time, with its tier")
		find("Begin").pressed.emit(); await frames(1)
		seen[main.run.commander] = true
		ok(main.run.commander in ["magra", "odrane"] and Run.tierOf(main.run) == 1, "the run is led by one who has the tier (%s)" % main.run.commander)
	ok(seen.size() == 2, "sometimes the one, sometimes the other")
	var who: String = main.run.commander
	ok(main.run.pool.size() == 1 and GD.DEF[main.run.pool[0].id].commander == who and main.hud._lead_id == who, "with their building, and their face in the top bar")
	main.to_title(); main.continue_run()
	ok(main.run.commander == who, "Continue knows who it is")
	ok(not steam.load_file("run").contains("random\""), "nothing in the save is random")
	main.run.result = "won"; main.run.phase = "over"; main.go()
	ok(P.by[who].open == 2 and P.leader == Run.RANDOM and P.last_for(Run.RANDOM) == 1, "the win counts for that commander")
	ok(main.chronicle.store.runs[0].get("commander") == who, "and Run history has the name")
	var again := Progress.new(); again.load_from(steam, main.chronicle.store)
	ok(again.leader == Run.RANDOM and again.last_for(Run.RANDOM) == 1 and not again.endless_for(Run.RANDOM), "the pick is kept")
	main.begin(Run.RANDOM, 0, true)
	ok(Run.endless(main.run) and GD.commander(main.run.commander) != null and P.endless_for(Run.RANDOM) and P.last_for(Run.RANDOM) == 1, "an Endless run too")
	# the reveal: with the game's fades on it shows once
	main.instant = false
	main.begin(Run.RANDOM, 0)
	ok(await until(func(): return main.overlays.has_node("CommanderReveal")), "who it became is shown")
	var said_: Array = main.overlays.get_node("CommanderReveal").find_children("*", "Label", true, false).map(func(l): return l.text)
	ok(Run.commander(main.run).name in said_, "by name")
	main.top_overlay().close(); await frames()
	main.show_screen("start_shop", {}, true); await frames()
	ok(main.top_overlay() == null, "and only once")
	main.instant = true
	main.begin("pell", 0); await frames()
	ok(main.top_overlay() == null, "never for a commander who was picked")
	# the starting building's sheet beside it
	main.show_screen("commander"); main.screen.lead("odrane"); await frames(6)
	await point("Brings")
	ok(said().contains("Champion's Dais"), "its building's sheet shows on hover (%s)" % said().left(60))
	ok(Rect2(Vector2.ZERO, main.screen.size).encloses(tips().card.get_global_rect()) and not tips().card.get_global_rect().intersects(find("Brings").get_global_rect()), "beside it")
	await move_to(Vector2(30, 1000))
	ok(tips().card == null, "and goes with the pointer")
	main.to_title(); await frames()

# ---------- the co-op room ----------
var mates := []
func _room() -> void:
	var port := 21000 + OS.get_process_id() % 900
	main.coop_port = port
	gs.coop.name = "Ash"
	main.progress.leader = "hadrum"
	main.show_screen("coop"); await frames()
	find("HostIp").pressed.emit(); await frames()
	for g in [["Bryn", "odrane"], ["Cato", Run.RANDOM], ["Dara", "fenja"]]:
		var s := CoopSession.new()
		root.add_child(s)
		s.lead(g[1]); s.join_enet(g[0], "127.0.0.1:%d" % port)
		mates.append(s)
		ok(await until(func(): return main.coop.names.size() == mates.size() + 1 and main.coop.lobby_leaders[-1] == g[1]), "%s gets in with %s" % g)
	var all := func() -> Array: return main.coop.lobby_leaders.duplicate()
	var want := ["hadrum", "odrane", Run.RANDOM, "fenja"]
	ok(all.call() == want and await until(func(): return mates[2].lobby_leaders == want), "every copy sees the same picks (%s)" % [all.call()])
	# every face tells what that commander does, and nobody is picked by looking
	var was: Vector2i = root.size
	for size_ in ["normal", "xlarge"]:
		gs.access.text = size_; main.apply_theme()
		for sz in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
			root.size = sz; await frames(6)
			main.screen._build(); await frames(6)
			var at := "at %s, %s text" % [sz, size_]
			var view := Rect2(Vector2.ZERO, main.screen.size)
			for c in Run.COMMANDERS():
				await point("Lead" + c.id.capitalize())
				var b := GD.DEF[c.building] as Dictionary
				ok(said().contains(c.name) and said().contains(c.text) and said().contains(c.baseText) and said().contains(b.name), "%s's card says what they do %s (%s)" % [c.id, at, said().left(80)])
				if tips().card == null: continue
				var box: Rect2 = tips().card.get_global_rect()
				ok(view.encloses(box) and not box.intersects(find("Lead" + c.id.capitalize()).get_global_rect()), "%s's card stands beside the face, on the screen %s (%s in %s)" % [c.id, at, box, view])
			await point("LeadRandom")
			ok(said().contains(CUI.RANDOM.text), "and Random's %s" % at)
			for n in ["Players", "Leaders", "StartRun", "Mate0"]: ok(view.encloses(find(n).get_global_rect()), "%s stays on the screen %s" % [n, at])
			await point("Starter")
			ok(said().contains("Titan's Cradle") and said().contains("Stone Titan") and view.encloses(tips().card.get_global_rect()), "the starting building's sheet fits %s (%s)" % [at, tips().card.get_global_rect() if tips().card != null else null])
			var tall := {}
			for c in Run.COMMANDERS() + [CUI.RANDOM]:
				main.coop.lead(c.id); await frames(4)
				tall[find("Leaders").size.y] = c.id
			ok(tall.size() == 1, "the box keeps its height whoever is picked %s (%s)" % [at, tall])
			main.coop.lead("hadrum"); await frames(4)
	root.size = was; gs.access.text = "normal"; main.apply_theme(); await frames(6)
	main.screen._build(); await frames(6)
	ok(all.call() == want and main.coop.my_leader == "hadrum" and mates[2].lobby_leaders == want, "looking picked nobody")
	# a teammate's commander, also while they change their mind, and the card stays through their news
	await point("Mate1")
	ok(said().contains("Ser Odrane"), "a teammate's commander says what they do")
	mates[0].lead("veyra")
	ok(await until(func(): return all.call()[1] == "veyra"), "they pick another"); await frames(6)
	ok(said().contains("Veyra"), "and the card follows (%s)" % said().left(40))
	await point("LeadMagra")
	var card: Control = tips().card
	mates[0].set_lobby_ready(true)
	ok(await until(func(): return main.coop.lobby_ready[1]), "a teammate gets ready"); await frames(6)
	ok(tips().card == card and is_instance_valid(card), "the card you read stays")
	await move_to(Vector2(20, 20))
	ok(tips().card == null, "and goes with the pointer")
	# pressed: picked, the sheet in a window
	await point("LeadMagra"); find("LeadMagra").pressed.emit(); await frames(6)
	ok(main.coop.my_leader == "magra" and all.call()[0] == "magra" and said().contains("Magra"), "a press picks")
	find("Starter").pressed.emit(); await frames()
	ok(main.top_overlay() != null and tips().card == null, "the building's sheet opens in a window")
	main.overlays_close_all(); await frames()
	# a controller: the card comes with the focus, A picks
	await move_to(Vector2(20, 20))
	gs.pad_mode = true
	find("LeadOdrane").grab_focus(); await frames()
	ok(said().contains("Ser Odrane") and main.coop.my_leader == "magra", "pad: the focused one's card, without picking")
	await press("ui_right")
	ok(said().contains("Ilvane") and main.coop.my_leader == "magra", "pad: the stick steps to the next")
	mates[1].set_lobby_ready(true); await until(func(): return main.coop.lobby_ready[2]); await frames(6)
	ok(root.gui_get_focus_owner() == find("LeadIlvane") and said().contains("Ilvane"), "pad: both stay through a teammate's news")
	await press("ui_accept"); await frames(4)
	ok(main.coop.my_leader == "ilvane", "pad: A picks")
	var reached := {}
	for way in ["ui_right", "ui_right", "ui_right", "ui_right", "ui_up", "ui_up", "ui_up", "ui_up", "ui_down", "ui_down", "ui_down", "ui_down", "ui_down", "ui_down"]:
		await press(way)
		var f := root.gui_get_focus_owner()
		if f != null: reached[f.name] = true
	ok(reached.has("Starter") and reached.keys().any(func(n): return n.begins_with("Mate")), "pad: the stick gets to the building and to the teammates (%s)" % [reached.keys()])
	gs.pad_mode = false
	# the run: whoever stayed Random is somebody, the same on every copy
	main.coop.lead(Run.RANDOM)
	mates[2].set_lobby_ready(true)
	ok(await until(func(): return main.coop.can_start() and all.call()[0] == Run.RANDOM), "everyone is ready")
	main.coop.start_run()
	ok(await until(func(): return main.screen_name == "start_shop" and mates.all(func(m): return not m.view.is_empty())), "the run starts")
	var got: Array = main.run.coop.leaders
	ok(got.all(func(x): return GD.commander(x) != null) and got[1] == "veyra" and got[3] == "fenja", "everybody is a real commander (%s)" % [got])
	ok(mates.all(func(m): return m.view.coop.leaders == got), "the same on every copy")
	ok(main.run.commander == got[0] and mates[1].view.commander == got[2], "and each one's own")
	ok(main.coop.my_leader == Run.RANDOM, "Random stays picked for the next run")
	main.coop_leave(); await frames()
	for m in mates: m.leave()
