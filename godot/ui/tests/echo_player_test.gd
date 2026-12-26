# Who an Echo belongs to, before the fight (Evan, 2026-12-26: "i want the player to see their steam name and which commander they are before the
# fight"): the map's pop-up, the enemy's plate in the battle, the report and the run history. Steam is a stand-in (fake_steam.gd) that has to ask
# for the name first. Long and odd names stay inside their boxes and are shown letter by letter.
#   godot --headless --path . -s godot/ui/tests/echo_player_test.gd -- --instant
extends "res://godot/tests/test.gd"

const Echo := preload("res://godot/steam/echo_store.gd")
const Fake := preload("res://godot/tests/fake_steam.gd")
const DIR := "user://echo_player_test"

var main: Node
var steam: Node
var api

func frames(n: int) -> void:
	for i in n: await process_frame

func text(root_: Node, name: String) -> String:
	var l = root_.find_child(name, true, false)
	return l.text if l != null else ""

func run() -> bool:
	await process_frame
	steam = root.get_node("SteamService")
	steam.save_dir = DIR + "/save"
	steam.local_dir = DIR + "/steam"
	root.get_node("GameSettings").guide.done = true
	Echo.on = true
	var cloud := Fake.Cloud.new()
	var sam = cloud.client("Sam_the_Great")
	api = cloud.client("Ash")
	Fake.Cloud.sign_in(steam, api)
	steam._filter = true
	api.persona_state_change.connect(steam._on_persona)
	api.unmet = [sam.id]
	main = load("res://godot/ui/main.tscn").instantiate()
	main.chronicle.path = DIR + "/chronicle.json"
	root.add_child(main)
	main.echo_store.own_dir = DIR
	main.echo_store._scouting = true   # the stand-in has no leaderboards
	await frames(4)
	var r := Run.newRun(424242)
	main.run = r
	for i in r.shop.items.size():
		if r.pool.size() < 3: Run.shopBuy(r, i)
	Run.leave(r)
	var to = null
	for row in r.map.floors:
		for n in row:
			n.echoTried = true
			for id in n.next:
				if to == null and Run.node(r, id).type == "battle":
					to = Run.node(r, id)
					r.at = int(n.id)
	var plain: Dictionary = Echo.for_node(Echo.training()[12])
	to.echo = plain.duplicate(true)
	main.go(); await frames(3)
	main.screen._scout(to.id); await frames(2)
	var card: Control = main.screen._sheet
	ok(text(card, "Player") == plain.name and card.find_child("Commander", true, false) == null and card.find_child("Portrait", true, false) == null, "a training Echo has a name and no commander")
	# another player's: Steam doesn't know the name yet, and it comes while the pop-up is open
	var theirs := plain.duplicate(true)
	theirs.merge({"owner": str(sam.id), "training": false, "name": main.echo_store.name_for(str(sam.id))}, true)
	theirs.rules.commander = "ilvane"
	to.echo = theirs
	main.screen._open_sheet(); await frames(2)
	card = main.screen._sheet
	ok(text(card, "Player") == Echo.NOBODY and api.asked == [sam.id], "until Steam has told us (%s, asked %s)" % [text(card, "Player"), api.asked])
	ok(text(card, "Commander") == "Ilvane Towersong" and card.find_child("Portrait", true, false) != null, "the commander, by name and face")
	api.answer_name(sam.id); await frames(3)
	ok(text(main.screen._sheet, "Player") == "Sam_the_Great", "the name takes its place as soon as it is there (%s)" % text(main.screen._sheet, "Player"))
	ok(api.asked.size() == 1, "Steam is asked once")
	# what the pop-up says of the tower is what the battle has
	var life: int = load("res://godot/ui/core/stop_card.gd").tower_life(to)
	# every kind of name fits, on the usual screen and on the Steam Deck's
	for px in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = px; await frames(3)
		var tall := 0.0
		for x in ["Sam", "W".repeat(32), "﷽".repeat(32), "山田太郎".repeat(8), "[b]Bold[/b] %s", "Z" + "\u0337\u0322\u0353".repeat(30), "darn"]:
			sam.name = x
			main.go(); await frames(2)
			main.screen._scout(to.id); await frames(3)
			card = main.screen._sheet
			var shown: String = "****" if x == "darn" else Echo.clean_name(x)
			ok(text(card, "Player") == shown, "%s is shown as %s" % [x, text(card, "Player")])
			ok(Rect2(Vector2.ZERO, main.screen.size).encloses(Rect2(card.position + main.screen._world.position, card.size)) and card.size.x < 1000, "%s: the pop-up fits (%s)" % [x, card.size])
			tall = maxf(tall, card.size.y)
			if x == "Sam": ok(card.find_child("Player", true, false).size.x >= 40, "a short name has its room")
		ok(tall < 330, "no name makes it tall (%s)" % tall)
	# in the battle, from its first moment
	sam.name = "Sam_the_Great"
	main.go(); await frames(2)
	Run.travel(r, to.id)
	main.go(); await frames(6)
	var hud = main.battle_node.hud
	var ctl = main.battle_node.ctl
	var plate: Control = hud.tower_foe
	ok(ctl.is_build() and text(plate, "Name") == "Sam_the_Great" and plate.find_child("Commander", true, false) != null, "the enemy's plate has the name and the face (%s)" % text(plate, "Name"))
	ok(roundi(ctl.st.sides[1].towerMaxHp) == life, "the pop-up said %d health, the battle has %d" % [life, ctl.st.sides[1].towerMaxHp])
	var wide: float = plate.size.x
	sam.name = "W".repeat(32)
	steam.player_named.emit(sam.id); await frames(3)
	ok(text(plate, "Name") == sam.name and absf(plate.size.x - wide) < 2.0, "a long name leaves the plate as wide as it was")
	ok(Rect2(Vector2.ZERO, hud.root.size).encloses(plate.get_global_rect()) and not plate.get_global_rect().intersects(hud.gold_panel.get_global_rect()), "and clear of the gold")
	Sim.startRound(ctl.st)
	ctl.st.sides[1].towerHp = 0.0; ctl.st.winner = 0; ctl.st.phase = "over"
	for i in 600:
		if main.battle_node.report != null: break
		await create_timer(0.05).timeout
	var rep = main.battle_node.report
	ok(text(rep, "Player") == sam.name, "the report says whose base it was")
	var name_l: Control = rep.find_child("Player", true, false)
	ok(root.get_visible_rect().encloses(name_l.get_global_rect()), "inside the report (%s)" % name_l.get_global_rect())
	rep.find_child("Continue", true, false).pressed.emit(); await frames(4)
	ok(main.chronicle.store.active.battles[-1].enemy == sam.name, "and so does the run history")
	# saved and gone on with, offline: the name is the one it had
	var again: Dictionary = JSON.parse_string(JSON.stringify(r))
	steam._online = false
	main.run = again
	main._name_echoes()
	ok(Run.node(again, to.id).echo.name == sam.name, "a saved run keeps the name without Steam")
	steam._online = true
	return true
