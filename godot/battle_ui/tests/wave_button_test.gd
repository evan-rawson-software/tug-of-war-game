# Oren's Wave button, headless, with real mouse, touch, key and controller events through the whole battle screen: there only for who leads
# with him and only in a fight; gold and big until the wave is sent, dim until the next round; by click, touch, V and Menu, once however often
# it is pressed; at every speed and while the fight stands still; in co-op asked of the room once, and a partner's wave isn't yours.
# Run: godot --headless --path . -s res://godot/battle_ui/tests/wave_button_test.gd
extends "res://godot/battle_ui/tests/tower_target_test.gd"

const DECK := ["c_pier", "h_fire", "d_frost", "e_earth"]

func _run() -> void:
	var catch := Catch.new(); OS.add_logger(catch)
	Ctl = load("res://godot/battle_ui/battle_controller.gd"); Sim = load("res://godot/sim/sim.gd"); Coop = load("res://godot/run/coop.gd")
	load("res://godot/sim/game_data.gd").ensure()
	s = load("res://godot/battle_ui/battle_screen.tscn").instantiate(); root.add_child(s)
	ctl = s.ctl; hud = s.hud; cam = s.view.camera
	for size in [Vector2i(1920, 1080), Vector2i(1280, 800)]:
		root.size = size
		for text in [1.0, 1.3]:
			s.set_access({"text": text})
			await _looks("%s, text x%s" % [size, text])
		s.set_access({})
		await _ways("%s" % size)
		await _with_mates("%s" % size)
	await _speeds()
	await _others()
	for e in catch.errors: ok(false, e)
	print("wave button test: %s" % ("OK" if fails == 0 else "%d failures" % fails))
	quit(1 if fails else 0)

func led(who = "oren") -> Dictionary:
	var x: Dictionary = Ctl.sample_setup(5)
	x.playerIds = DECK.duplicate()
	x.opts.player.rules = {"commander": who} if who != null else {}
	return x

# a fight that stands still, as in tower_target_test.gd, a second after its start
func fight_on() -> void:
	ctl.net = null; ctl.me = 0; ctl.coop_names = []
	s.start(led(), {"record": {}}); await frames()
	put(0, ctl.side().loadout[0]); ctl.deselect(); await frames()
	ok(hud.command("Wave") == null, "none while building")
	ctl.start_round(); await line_up()
	s._fight_from -= s.ONE_PRESS + 1

func button() -> Button: return hud.command("Wave")
func entry() -> Dictionary: return hud._cmds.filter(func(e): return e != null and e.btn == button())[0]

func ready_(at: String) -> void:
	ok(button() != null and button().is_visible_in_tree() and not button().disabled and entry().kind == "gold" and ctl.can_wave(), at + ": ready, in gold")

func used(at: String) -> void:
	ok(button() != null and button().is_visible_in_tree() and button().disabled and entry().kind == "cmd" and not ctl.can_wave(), at + ": used, dim")

func pos() -> Array: return foes.map(func(u): return u.pos)
var L: float:
	get: return ctl.st.laneLen

func _looks(at: String) -> void:
	await fight_on(); ready_(at)
	var r: Rect2 = button().get_global_rect()
	var target: Rect2 = hud.command("Target").get_global_rect()
	ok(r.size.x >= 100 and r.size.y >= 100 and r.size.x > 2 * target.size.x, "%s: big enough for a thumb: %s" % [at, r.size])
	ok(hud.cmd_panel.get_global_rect().encloses(r) and not r.intersects(target), at + ": on the card, off the others")
	await key(KEY_X); ok(hud.command("CloseUnit") != null and not r.intersects(hud.command("CloseUnit").get_global_rect()), at + ": and off Close"); ctl.deselect(); await frames()
	var cap: RichTextLabel = button().get_node("Cap")
	ok(cap.text == "Wave" and cap.get_content_width() <= r.size.x and cap.get_content_height() <= cap.size.y + 1, "%s: one word, that fits: %s in %s" % [at, cap.get_content_height(), cap.size])
	ok((button().get_node("Key") as Label).text == "V" and button().get_node("Glyph").kind == "wave", at + ": with its key and picture")
	_mouse_to(mid(button())); await frames(); await frames()
	var says: String = hud.tip_txt.get_parsed_text()
	ok(hud.tip.visible and says.contains("(V)") and says.contains("Pushes every enemy back, stuns them for 1s and heals your units for 20% health. Once per combat."), "%s: its tooltip: %s" % [at, says])
	ok(root.get_visible_rect().encloses(hud.tip.get_global_rect()) and not hud.tip.get_global_rect().intersects(r), at + ": beside it on the screen")
	hud.pad_mode = true; hud.refresh(); await frames()
	ok(hud.prompt_lbl.text.contains("☰") and hud.prompt_lbl.get_global_rect().size.x < root.size.x and (button().get_node("Key") as Label).text == "", "%s: a controller's prompt names Menu and fits: %s" % [at, hud.prompt_lbl.size.x])
	await key(KEY_V); hud.refresh(); await frames(); used(at)
	ok(not hud.prompt_lbl.text.contains("☰"), at + ": and no longer once it is used")
	hud.pad_mode = false; hud.refresh(); await frames()

# each way of pressing it, while the fight stands still: it counts there and then, as a target for the tower does
func _ways(size: String) -> void:
	for how in ["click", "key", "menu", "touch"]:
		var at := "%s, %s" % [size, how]
		await fight_on()
		var press := func() -> void:
			match how:
				"click": await click(mid(button()))
				"key": await key(KEY_V)
				"menu": await act("tow_main")
				"touch":
					for down in [true, false]:
						var t := InputEventScreenTouch.new(); t.index = 0; t.position = mid(button()); t.pressed = down
						root.push_input(t, true)
						var e := InputEventMouseButton.new(); e.device = InputEvent.DEVICE_ID_EMULATION; e.button_index = MOUSE_BUTTON_LEFT; e.position = mid(button()); e.global_position = e.position; e.pressed = down
						root.push_input(e, true)
					await frames()
		var was := pos(); var n: int = ctl.st.tickN
		var told := []
		var tell := func(what, _uid): told.append(what)
		ctl.acted.connect(tell)
		await press.call()
		ok(pos() == was.map(func(p): return minf(L, p + 8.0)) and ctl.st.tickN == n, "%s: the enemies are thrown back: %s from %s" % [at, pos(), was])
		used(at)
		await press.call()
		ok(pos() == was.map(func(p): return minf(L, p + 8.0)) and told == ["wave"], "%s: only once: %s" % [at, told])
		ctl.acted.disconnect(tell)
		ctl.deselect()
		# the next round has another
		ctl.paused = false
		while ctl.st.phase == "combat": ctl.advance(0.5)
		await frames(); ok(button() == null, at + ": gone while building")
		if ctl.st.phase == "build": ctl.start_round(); await frames(); ready_(at + ", the next round")
	_mouse_to(Vector2(900, 400)); _mouse_to(Vector2(940, 400)); await frames()
	# Menu starts the round: a second press in a row doesn't send the wave
	s.start(led(), {"record": {}}); await frames(); put(0, ctl.side().loadout[0]); ctl.deselect(); await frames()
	await act("tow_main"); ok(ctl.st.phase == "combat", size + ": Menu starts the round")
	await act("tow_main"); ready_(size + ", Menu twice")
	s._fight_from -= s.ONE_PRESS + 1
	await act("tow_main"); used(size + ", Menu a second later")

# while it runs, at every speed: one wave, recorded once
func _speeds() -> void:
	for v in [1, 2, 4]:
		await fight_on(); ctl.paused = false; ctl.set_speed(v); await frames()
		await key(KEY_V); await key(KEY_V)
		for i in 20: ctl.advance(0.1)
		ok(ctl.st.sides[0].waveRound == 1 and ctl.record.acts.filter(func(a): return a[1] == "wave").size() == 1, "x%d: one wave" % v)
	ctl.set_speed(1)

# nobody else has the button
func _others() -> void:
	for who in [null, "magra", "fenja"]:
		ctl.net = null; ctl.me = 0
		s.start(led(who), {"record": {}}); await frames(); ctl.start_round(); await frames()
		s._fight_from -= s.ONE_PRESS + 1
		ok(button() == null, "%s: no button" % who)
		await key(KEY_V); await act("tow_main")
		ok(ctl.st.sides[0].waveRound == 0 and ctl.record.acts.all(func(a): return a[1] != "wave") and hud.dialog == null, "%s: nor by key" % who)

func lead(si: int, who: String) -> void:
	ctl.st.sides[si].cmd = Sim.GD.commander(who) if who != "" else null

func _with_mates(size: String) -> void:
	# you and a partner both lead with him
	var net: Room = await room(3, 1)
	lead(0, "oren"); lead(2, "oren"); lead(4, "")
	ctl.apply_round([]); await line_up(); hud.refresh(); await frames()
	ready_(size + ", co-op")
	net.asked.clear()
	var was := pos()
	await key(KEY_V); await key(KEY_V); await click(mid(button())); await frames()
	ok(net.asked == [["wave", []]] and pos() == was, "%s, co-op: asked of the room, once: %s" % [size, net.asked])
	used(size + ", co-op, on its way")
	ctl.net_refused("wave"); await frames(); ready_(size + ", co-op, refused"); ok(ctl.hint == "", size + ", co-op: without a word")
	ok(ctl.apply_net(0, "wave", []) and pos() == was.map(func(p): return minf(L, p + 8.0)), size + ", co-op: the partner's"); await frames()
	ready_(size + ", co-op, after the partner's")
	ok(not ctl.apply_net(0, "wave", []) and not ctl.apply_net(4, "wave", []) and not ctl.apply_net(2, "wave", [1]), size + ", co-op: not twice, not without him, not with anything more")
	ctl.read(0, ctl.st.sides[0].placed[0].uid); await frames()
	ok(ctl.looking(), size + ", co-op: reading a partner's building"); ready_(size + ", co-op, it is still yours")
	net.asked.clear(); await key(KEY_V)
	ok(net.asked == [["wave", []]] and ctl.apply_net(2, "wave", []) and not ctl._wave_sent, size + ", co-op: the host's word"); await frames()
	used(size + ", co-op")
	# only the partner has him
	await room(2, 1); lead(0, "oren"); lead(2, "")
	ctl.apply_round([]); await line_up(); hud.refresh(); await frames()
	s._fight_from -= s.ONE_PRESS + 1
	ok(button() == null and not ctl.has_wave(), size + ", co-op: a partner's button isn't yours")
	ctl.net.asked.clear(); await key(KEY_V); await act("tow_main")
	ctl.read(0, ctl.st.sides[0].placed[0].uid); await frames()
	ok(ctl.net.asked.is_empty() and button() == null, size + ", co-op: nor with their base in view")
	ctl.net = null; ctl.me = 0
