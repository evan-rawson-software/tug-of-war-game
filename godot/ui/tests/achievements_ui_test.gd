# The achievements through the game: the notes when one is earned (not over the opening, at most three at a time, no click or focus taken, one note for many
# earned before, none where Steam shows its own), and their page in Run history, by mouse, keyboard and controller, which clearing the history leaves alone.
extends "res://godot/tests/test.gd"

const A := preload("res://godot/ui/core/achievements.gd")
const Fake := preload("res://godot/tests/fake_steam.gd")
const DIR := "user://achievements_ui_test"

var main: Node
var steam: Node

func _initialize() -> void:
	await process_frame      # nodes get ready once the tree runs
	super()

func frames(n: int) -> void:
	for i in n: await process_frame

func words(n: Node) -> Array: return n.find_children("*", "Label", true, false).filter(func(l): return l.is_visible_in_tree()).map(func(l): return l.text)
func notes() -> Array: return main.achievement_note.get_children().filter(func(c): return not c.is_queued_for_deletion())
func clear_notes() -> void:
	main.achievement_note._queue.clear()
	for c in main.achievement_note.get_children(): c.free()

func open_game() -> void:
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = DIR + "/chronicle.json"
	main.instant = true
	root.add_child(main)
	await frames(3)

func run() -> bool:
	steam = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"; steam.local_dir = DIR + "/steam"
	for s in ["run", "progress", "achievements"]: steam.delete_file(s)
	root.get_node("GameSettings").guide.done = true
	DirAccess.remove_absolute(DIR + "/chronicle.json")
	root.size = Vector2i(1920, 1080)
	await open_game()
	ok(main.achievements.got.is_empty() and notes().is_empty(), "a new player has none")
	await notes_come()
	await a_run()
	await the_page()
	await earned_before()
	await with_steam()
	main.queue_free(); await frames(2)
	return true

func notes_come() -> void:
	main.show_screen("muster", {}, true); await frames(2)
	main._earned(["FIRST_STEP"]); await frames(5)
	ok(notes().is_empty(), "not over the opening")
	main.show_screen("title", {}, true); await frames(3)
	ok(notes().size() == 1 and words(notes()[0]) == ["Achievement unlocked", "First Step", "Win a battle."], "then it comes: %s" % [notes().map(words)])
	var focus = root.gui_get_focus_owner()
	main._earned(["BEAT_ELITE", "BONUS_4", "BONUS_6", "WIN_RUN"]); await frames(5)
	ok(notes().size() == 3, "three at a time (%d)" % notes().size())
	ok(root.gui_get_focus_owner() == focus, "the focus stays")
	for c in main.achievement_note.find_children("*", "Control", true, false) + [main.achievement_note]: ok(c.mouse_filter == Control.MOUSE_FILTER_IGNORE, "a click goes through " + c.get_class())
	await create_timer(7.0).timeout
	ok(notes().size() == 2 and "Not Another Step" in words(notes()[1]), "the others after them: %s" % [notes().map(words)])
	await create_timer(7.0).timeout
	ok(notes().is_empty(), "and they go by themselves")
	main.achievements.got.clear()

# a run alone: a battle won in the stand-in, and the run
func a_run() -> void:
	main.force_standin = true
	main.new_run(0, "magra"); await frames(2)
	for i in main.run.shop.items.size(): if Run.buyBlock(main.run, i) == "": Run.shopBuy(main.run, i)
	Run.leave(main.run); main.go(); await frames(2)
	main.travel(Run.reachable(main.run)[0]); await frames(4)
	ok(main.screen_name == "standin", "a battle (%s)" % main.screen_name)
	main.finish_standin(true); await frames(4)
	ok(main.achievements.got.keys() == ["FIRST_STEP"] and notes().size() == 1, "winning it earns the first: %s" % [main.achievements.got.keys()])
	main.go(); await frames(2)
	ok(notes().size() == 1, "once")
	main.run.result = "won"; main.run.phase = "over"; main.run.lives = 2
	main.go(); await frames(4)
	ok(main.achievements.got.keys() == ["FIRST_STEP", "WIN_RUN"] and main.achievements.met.commanders == ["magra"], "and the run: %s" % [main.achievements.got.keys()])
	clear_notes()
	main.run = {}

func the_page() -> void:
	main.show_screen("history", {}, true); await frames(3)
	main.screen.on_tab(-1); await frames(3)
	ok(main.screen.tab == "achievements", "LB goes round to it")
	main.screen.on_tab(1); await frames(2)
	ok(main.screen.tab == "runs" and main.screen._right.visible, "and RB on to the runs, with the sheet beside them")
	main.screen.on_tab(1); main.screen.on_tab(1); await frames(3)
	var g: Node = main.screen.find_child("Achievements", true, false)
	ok(g != null and not main.screen._right.visible and g.get_child_count() == A.LIST().size(), "the whole list, over the whole width")
	ok(words(main.screen.find_child("Earned", true, false).get_parent())[0] == "2 / %d" % A.LIST().size(), "how many")
	for a in A.LIST():
		var row: Node = g.get_node(a.id)
		var has: bool = main.achievements.got.has(a.id)
		var pic: String = row.get_child(0).texture.resource_path.get_file()
		if a.get("hidden", false): ok(words(row) == ["Hidden"] and pic == "HIDDEN_locked.png", a.id + " says nothing: %s" % [words(row)])
		else: ok(words(row).slice(0, 2) == [a.name, a.text] and pic == a.id + ("" if has else "_locked") + ".png", "%s: %s %s" % [a.id, words(row), pic])
	ok(words(g.get_node("COMMANDERS_3"))[-1] == "1 / 3", "how far along: %s" % [words(g.get_node("COMMANDERS_3"))])
	main.achievements.got.GIANT_ALLY = 1
	main.show_screen("history", {"tab": "achievements"}, true); await frames(3)
	ok(words(main.screen.find_child("GIANT_ALLY", true, false))[0] == "Big Friend", "a hidden one says what it was once it is earned")
	var sc: ScrollContainer = main.screen._body.get_parent()
	main.screen.on_look(Vector2(0, 1), 0.2); await frames(2)
	ok(sc.scroll_vertical > 0, "the right stick scrolls it")
	main.chronicle.clear_all()
	main.achievements.load_from(steam, main.chronicle.store)
	ok(main.achievements.got.size() == 2, "the file holds them when the history is cleared: %s" % [main.achievements.got.keys()])
	main.show_screen("title", {}, true); await frames(2)

# the first start with achievements, after many runs: one note
func earned_before() -> void:
	main.chronicle.store.totals.merge({"battles_won": 30, "elites_won": 2, "runs_won": 3, "flawless_wins": 1, "top_tier_won": 1}, true); main.chronicle.save()
	main.queue_free(); await frames(3)
	steam.delete_file("achievements")
	await open_game()
	main.show_screen("title", {}, true); await frames(3)
	ok(notes().size() == 1 and words(notes()[0]) == ["Already earned", "5 achievements", "See them in Run history."], "one note: %s" % [notes().map(words)])
	clear_notes()

func with_steam() -> void:
	var evan = Fake.Cloud.new().client("Evan")
	evan.defined = A.LIST().map(func(a): return a.id)
	Fake.Cloud.sign_in(steam, evan)
	for overlay in [false, true]:
		evan.overlay = overlay
		main._earned(main.achievements._keep(main.achievements.earn(["ONLY_FLYERS" if overlay else "MINE_5"]), {})); await frames(3)
		ok(notes().size() == (0 if overlay else 1), "Steam's overlay %s: %s" % [overlay, notes().map(words)])
		clear_notes()
	ok("ONLY_FLYERS" in evan.earned and "MINE_5" in evan.earned and "WIN_RUN" in evan.earned, "Steam has them all: %s" % [evan.earned])
	steam._online = false; steam._steam = null
