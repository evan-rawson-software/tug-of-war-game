# The co-op screen: host or join a room, then the room itself with its code, the players
# in their colours, Ready and Start. Two ways to meet:
#   Steam: a friends-only room (or a public one) that friends join from an invite, from this screen, which lists the
#          rooms their friends are in, or by typing its 4-letter room code; needs Steam running
#          (godot/net/steam_transport.gd), never its overlay (godot/net/steam_friends.gd).
#   Direct IP: the host's copy listens on this network; the others type its address (godot/net/enet_transport.gd).
# The host's copy runs the game for everyone; the run starts when the host presses Start with 2 to 4 players in and
# every guest ready.
# Saved runs (Evan, 2026-12-24: "Allow coop games to be saved and resumed at a later date with the same people"): the newest one stands on top with
# its Resume, the others behind "Saved runs". Resume opens a room as Host does, with the run's players in their seats: it starts when all are back, or when everyone who is there agrees to go on without the others.
# data: {error} after a failure, {steam_lobby} to join a Steam lobby (an invite).
extends "res://godot/ui/core/screen.gd"

const Room := preload("res://godot/net/net_room.gd")
const Enet := preload("res://godot/net/enet_transport.gd")
const SteamT := preload("res://godot/net/steam_transport.gd")
const Friends := preload("res://godot/net/steam_friends.gd")
const Coop := preload("res://godot/run/coop.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")
const Theme_ := preload("res://godot/ui/theme/ui_theme.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")
const HoldPanel := preload("res://godot/ui/core/hold_panel.gd")
const Saves := preload("res://godot/net/coop_saves.gd")
const NO_RESUME := {Saves.DAMAGED: "This save is damaged.", Saves.NEWER: "Saved by a newer version of the game. Update to resume it.",
	Saves.OLDER: "Saved by an older version of the game. It can't be resumed."}

const HoverCard := preload("res://godot/ui/core/hover_card.gd")
const WIDE := 1100   # the boxes of a room
const FACE := 88     # a commander's face to choose from

var _first: Control
var _name: LineEdit
var _code: LineEdit
var _addr: LineEdit
var _error := ""
var _box: Control
var _my_ready := false
var _bar: Control = null
var _tips: HoverCard                # what a commander or a starting building does, beside it
var _friends: Friends = null
var _rooms_box: HFlowContainer      # outside a room: the rooms friends are in
var _invites: VBoxContainer         # the open invite list
var _invited := {}                  # friends invited to this room

func music() -> String: return "title"

func enter(d := {}) -> void:
	guide_screen = ""
	main.stage.show_scene("title", {}, "title")
	_error = str(d.get("error", ""))
	var shade := ColorRect.new()
	shade.color = Kit.VEIL
	Kit.full(shade)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	_tips = HoverCard.new(); _tips.main = main
	add_child(_tips)
	if SteamT.available(SteamService):
		_friends = Friends.new(SteamService)
		_friends.changed.connect(func(): _fill_rooms(); _fill_invites())
	if d.get("steam_lobby") != null:
		var s = main.coop_open()
		s.join_steam_lobby(_player_name(), int(d.steam_lobby))
	_build()

func leave() -> void:
	if _friends != null: _friends.close()
	_friends = null

func _process(dt: float) -> void:
	if _friends != null: _friends.poll(dt)

func _session():
	return main.coop

func _player_name() -> String:
	var n := str(GameSettings.coop.get("name", "")).strip_edges()
	if n == "": n = SteamService.get_player_name()
	return Room.clean_name(n)

func _build() -> void:
	var held := get_viewport().gui_get_focus_owner() if is_inside_tree() else null   # someone else's news must not take a controller's focus
	var was: String = held.name if held != null and _box != null and is_ancestor_of(held) else ""
	_tips.hold()
	for old in [_box, _bar]:
		if old != null and is_instance_valid(old):
			remove_child(old)
			old.queue_free()
	_bar = null
	_first = null
	var s = _session()
	if s != null and not s.lobby_changed.is_connected(_build):
		s.lobby_changed.connect(_build)
	_box = Control.new()
	Kit.full(_box)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_box)
	var col := Kit.vbox(18)
	col.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	col.offset_left = 120; col.offset_right = -120; col.offset_top = 60; col.offset_bottom = -150
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.add_child(col)
	if s == null:
		_menu(col)
	else:
		_room(col, s)
	if was != "" and (GameSettings.pad_mode or main.kbd_mode):
		var f := find_child(was, true, false) as Control
		if f == null or f.focus_mode == Control.FOCUS_NONE or (f is BaseButton and f.disabled): f = _first
		if f: f.grab_focus()
	_tips.again(_box)

# ---------- not in a room: host or join ----------
func _menu(col: VBoxContainer) -> void:
	col.add_child(Kit.ribbon("Online Co-op", "", "red"))
	var nh := Kit.hbox(16)
	nh.alignment = BoxContainer.ALIGNMENT_CENTER
	nh.add_child(Kit.label("Name", "Subhead"))
	_name = _field(_player_name(), "Player", 16, 420)
	_name.name = "NameField"
	_name.text_changed.connect(func(t): GameSettings.coop.name = t.strip_edges().substr(0, 16))
	nh.add_child(_name)
	col.add_child(centered(Kit.panel("Shade", nh)))
	var saved := _saved_runs().list(SteamService.get_player_id())
	if not saved.is_empty():
		var top := Kit.panel("Parchment", _save_row(saved[0], saved.size()))
		top.name = "Saved"
		top.custom_minimum_size = Vector2(1436, 0)
		col.add_child(centered(top))
	if not GameSettings.coop.get("last", {}).is_empty():   # a run this copy lost or left; its host may still be playing
		var rj := Kit.btn("Rejoin %s" % GameSettings.coop.last.host, "gold", func(): _save_name(); main.rejoin())
		rj.name = "Rejoin"
		rj.custom_minimum_size = Vector2(420, 72)
		rj.disabled = GameSettings.coop.last.kind == "steam" and not SteamT.available(SteamService)
		col.add_child(centered(rj))
	var two := Kit.hbox(36)
	two.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(two)
	# Steam
	var steam_ok := SteamT.available(SteamService)
	var sv := Kit.vbox(14)
	sv.add_child(Kit.label("Steam", "InkHeading"))
	var hf := Kit.btn("Host for friends", "gold", func(): _host_steam(false), "main" if steam_ok else "")
	hf.name = "HostSteam"
	var hp := Kit.btn("Host a public room", "", func(): _host_steam(true))
	var jh := Kit.hbox(12)
	_code = _field("", "Room code", 4, 260)
	_code.name = "CodeField"
	_code.text_changed.connect(func(t):
		var c := Room.clean_code(t)
		if c != t:
			_code.text = c; _code.caret_column = c.length())
	_code.text_submitted.connect(func(_t): _join_steam())
	var jb := Kit.btn("Join", "", _join_steam)
	jb.name = "JoinSteam"
	jh.add_child(_code); jh.add_child(jb)
	for b in [hf, hp]:
		b.custom_minimum_size = Vector2(560, 72)
		sv.add_child(b)
	sv.add_child(Kit.spacer(0, 10))
	sv.add_child(jh)
	if not steam_ok:
		for b in [hf, hp, jb]: b.disabled = true
		_code.editable = false
		var why := Kit.label("Steam isn't running.", "InkSmall", true)
		why.add_theme_color_override("font_color", Pal.INK_RED)
		sv.add_child(why)
	else:
		_rooms_box = HFlowContainer.new()
		_rooms_box.add_theme_constant_override("h_separation", 12)
		_rooms_box.custom_minimum_size = Vector2(560, 72)
		sv.add_child(_rooms_box)
		_fill_rooms()
	var sp := Kit.panel("Parchment", sv)
	sp.custom_minimum_size = Vector2(700, 0)
	two.add_child(sp)
	# Direct IP
	var dv := Kit.vbox(14)
	dv.add_child(Kit.label("Local network", "InkHeading"))
	var hl := Kit.btn("Host", "gold" if not steam_ok else "", _host_ip, "" if steam_ok else "main")
	hl.name = "HostIp"
	hl.custom_minimum_size = Vector2(560, 72)
	dv.add_child(hl)
	dv.add_child(Kit.spacer(0, 10))
	var ah := Kit.hbox(12)
	_addr = _field(str(GameSettings.coop.get("address", "")), "Host's address", 40, 420)
	_addr.name = "AddressField"
	_addr.text_submitted.connect(func(_t): _join_ip())
	var ab := Kit.btn("Join", "", _join_ip)
	ab.name = "JoinIp"
	ah.add_child(_addr); ah.add_child(ab)
	dv.add_child(ah)
	var dp := Kit.panel("Parchment", dv)
	dp.custom_minimum_size = Vector2(700, 0)
	two.add_child(dp)
	if _error != "":
		col.add_child(_error_line(_error))
	_first = hf if steam_ok else hl
	_bar = action_bar([Kit.btn("Back", "", func(): main.show_screen("title"), "back")])

# ---------- saved runs ----------
func _saved_runs() -> Saves: return Saves.new(SteamService.save_dir.path_join("coop"))

# one saved run: your friends in it, how far it got, and what to do with it. of: how many there are, when this row stands for all of them
func _save_row(x: Dictionary, of := 1) -> Control:
	var h := Kit.hbox(22)
	var who := HFlowContainer.new()
	who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	who.add_theme_constant_override("h_separation", 22)
	h.add_child(who)
	if x.why == Saves.OK:
		for i in range(1, x.head.players.size()):
			who.add_child(Kit.hbox(8, [TeamStrip.Ring.new(Coop.color(i), 32), Kit.label(x.head.players[i].name, "InkHeading")]))
		h.add_child(_progress(x.head))
	else: who.add_child(Kit.label(NO_RESUME[x.why], "Ink"))
	var at := Time.get_date_dict_from_unix_time(int(x.when) + int(Time.get_time_zone_from_system().bias) * 60)
	h.add_child(Kit.label("%s %d" % [["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][at.month - 1], at.day], "Ink"))
	if x.why == Saves.OK:
		var r := Kit.btn("Resume", "gold", _resume.bind(x.id))
		r.name = "Resume"
		r.custom_minimum_size = Vector2(200, 64)
		h.add_child(r)
	if of > 1:
		var all := Kit.btn("Saved runs (%d)" % of, "", _show_saves)
		all.name = "AllSaves"
		h.add_child(all)
	else:
		var d := Kit.btn("Delete")
		d.name = "Delete"
		d.custom_minimum_size.x = 190
		d.pressed.connect(func(): main.ask(d, {"title": "Delete this run?", "text": _with(x), "yes": "Delete", "do": func():
			_saved_runs().remove(x.id)
			main.overlays_close_modals()
			_build()
			main.focus_default()}))
		h.add_child(d)
	for c in h.get_children(): c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return h

# which one it is: "With Sam and Ana, floor 3". Nothing for one that can't be read
func _with(x: Dictionary) -> String:
	if x.why != Saves.OK: return ""
	var who: Array = x.head.players.slice(1).map(func(p): return p.name)
	return "With %s, floor %d" % [who[0] if who.size() == 1 else ", ".join(who.slice(0, -1)) + " and " + who[-1], x.head.floor]

# how far a saved run got: its floor (an Endless run has no last one) and its lives, and whether it goes on with a battle
func _progress(head: Dictionary) -> Control:
	var h := Kit.hbox(18, [Kit.chip(Icons.loop(80), "Floor %d" % head.floor, "InkBold", 40, Run.ENDLESS().name) if head.get("endless", false) else Kit.label("Floor %d of %d" % [head.floor, head.floors], "InkBold")])
	var hearts := Kit.hbox(2)
	for i in int(Run.CFG().lives): hearts.add_child(Kit.icon(Icons.run_icon("heart" if i < head.lives else "heart_lost", 96), 34))
	h.add_child(hearts)
	if head.get("fight", false): h.add_child(Kit.label("Battle restarts", "Ink"))
	if head.get("won", false): h.add_child(Kit.label("Won", "InkBold"))
	return h

func _show_saves() -> void:
	var v := Kit.vbox(14)
	for x in _saved_runs().list(SteamService.get_player_id()): v.add_child(_save_row(x))
	main.modal("Saved runs", v, 1500, 560)

func _resume(id: String) -> void:
	_save_name()
	main.overlays_close_modals()
	var why: String = _saved_runs().open(id).why
	_error = NO_RESUME.get(why, "")
	if why == Saves.OK: main.coop_open().host_saved(_player_name(), id, main.coop_port)
	_build()

# a button for each room a friend is in
func _fill_rooms() -> void:
	if _friends == null or not is_instance_valid(_rooms_box): return
	_refill(_rooms_box, _friends.rooms.map(func(r):
		var b := Kit.btn("Join " + Room.clean_name(r.name), "gold", _join_friend.bind(r.lobby))
		b.name = "JoinFriend%d" % r.lobby
		return b))
	if _friends.rooms.is_empty():
		var l := Kit.label("Rooms your friends open show up here.", "InkSmall", true)
		l.custom_minimum_size.x = 560
		_rooms_box.add_child(l)

# new contents for a list that changes by itself: a controller's focus stays on the same button, or goes to the screen's own
func _refill(box: Container, kids: Array) -> void:
	var f := get_viewport().gui_get_focus_owner() if is_inside_tree() else null
	var was: String = f.name if f != null and box.is_ancestor_of(f) else ""
	for c in box.get_children():
		box.remove_child(c); c.queue_free()
	for k in kids: box.add_child(k)
	if was != "":
		var b := box.find_child(was, true, false) as Control
		if b != null: b.grab_focus()
		else: main.focus_default()

func _join_friend(lobby: int) -> void:
	_save_name()
	_error = ""
	main.coop_open().join_steam_lobby(_player_name(), lobby)
	_build()

func _field(text: String, hint: String, max_len: int, w: int) -> LineEdit:
	var e := LineEdit.new()
	e.text = text
	e.placeholder_text = hint
	e.max_length = max_len
	e.custom_minimum_size = Vector2(w, 64)
	e.select_all_on_focus = true
	return e

func _error_line(text: String) -> Control:
	var l := Kit.label(text, "Subhead", true, HORIZONTAL_ALIGNMENT_CENTER)
	l.add_theme_color_override("font_color", Pal.BAD)
	l.name = "Error"
	return centered(Kit.panel("Shade", l))

func _save_name() -> void:
	if _name: GameSettings.coop.name = Room.clean_name(_name.text)
	GameSettings.save()

func _host_steam(public: bool) -> void:
	_save_name()
	var s = main.coop_open()
	s.host_steam(_player_name(), public)
	_build()

func _join_steam() -> void:
	var c := Room.clean_code(_code.text)
	if c.length() != 4:
		_error = "Room codes have 4 letters."; _build(); return
	_save_name()
	var s = main.coop_open()
	s.join_steam_code(_player_name(), c)
	_build()

func _host_ip() -> void:
	_save_name()
	var s = main.coop_open()
	s.host_enet(_player_name(), main.coop_port)
	_build()

func _join_ip() -> void:
	var a := _addr.text.strip_edges()
	if Enet.parse_address(a).is_empty():
		_error = "That address doesn't work. It looks like 192.168.1.20."; _build(); return
	GameSettings.coop.address = a
	_save_name()
	var s = main.coop_open()
	s.join_enet(_player_name(), a)
	_build()

# ---------- in a room ----------
func _room(col: VBoxContainer, s) -> void:
	var host: bool = s.is_host
	var steam: bool = s.kind == "steam"
	var names: Array = s.names
	var opening: bool = host and s.code == "" or (not host and names.is_empty())
	var saved: Dictionary = s.room.saved   # the run this room goes on with; empty for a new one
	var away: Array = range(names.size()).filter(func(i): return not saved.is_empty() and not s.room.here[i])   # who isn't back yet
	col.add_child(Kit.ribbon("Online Co-op" if saved.is_empty() else "Resume run", "", "red"))
	# the code to share, or what is awaited: one height for both, so nothing moves when it changes
	var cv := Kit.vbox(4)
	cv.alignment = BoxContainer.ALIGNMENT_CENTER
	cv.custom_minimum_size.y = 150
	if opening:
		cv.add_child(Kit.label("Opening a room…" if host else "Joining…", "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER))
	elif host:
		cv.add_child(Kit.label("Room code" if steam else "Your address", "Sub", false, HORIZONTAL_ALIGNMENT_CENTER))
		var code := Kit.label(s.code, "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
		code.add_theme_font_size_override("font_size", 92 if steam else 64)
		code.name = "RoomCode"
		cv.add_child(code)
	else:
		cv.add_child(Kit.label("Waiting for %s to start" % str(names[0]), "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER))
	cv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var cp := Kit.panel("Shade", Kit.hbox(24, [cv, _mode(s, opening)] if saved.is_empty() else [cv]))
	cp.custom_minimum_size = Vector2(WIDE, 0)
	col.add_child(centered(cp))
	# the players, in their colours
	var pv := Kit.vbox(10)
	for i in Room.MAX:
		var row := Kit.hbox(16)
		if i < names.size():
			row.add_child(TeamStrip.Ring.new(Coop.color(i), 40))
			var nm := Kit.label(str(names[i]), "InkHeading")
			row.add_child(nm)
			var tags := []
			if i == s.me: tags.append("you")
			if i == 0: tags.append("host")
			if not tags.is_empty(): row.add_child(Kit.label("(" + ", ".join(tags) + ")", "InkSmall"))
			row.add_child(Kit.spacer(0, 0, true))
			row.add_child(_who(i, CUI.of(s.leader_id(s.lobby_leaders[i] if i < s.lobby_leaders.size() else ""))))
			if i in away:
				nm.modulate.a = 0.6
				var wl := Kit.label("Waiting", "InkSmall", false, HORIZONTAL_ALIGNMENT_RIGHT)
				wl.custom_minimum_size.x = 150
				row.add_child(wl)
				pv.add_child(row)
				continue
			var ready: bool = i < s.lobby_ready.size() and s.lobby_ready[i] and not (i == 0 and i < s.room.back.size() and not s.room.back[i])   # after a run the host may still be on its end screen
			var rl := Kit.label("Ready" if ready else "Not ready", "InkBold")
			rl.add_theme_color_override("font_color", Color("#2f6b2a") if ready else Pal.INK_RED)
			rl.custom_minimum_size.x = 150
			rl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			row.add_child(rl)
		elif not saved.is_empty(): break
		else:
			row.add_child(TeamStrip.Ring.new(Color(0.55, 0.5, 0.45, 0.6), 40))
			row.add_child(Kit.label("Open", "InkSmall"))
		pv.add_child(row)
	var pp := Kit.panel("Parchment", pv)
	pp.custom_minimum_size = Vector2(WIDE, 0)
	pp.name = "Players"
	col.add_child(centered(pp))
	if not saved.is_empty():
		var line := _progress(saved)
		if away.size() and not opening: line = Kit.hbox(44, [line, Kit.label(HoldPanel.ai_line(away.map(func(i): return names[i])), "Ink")])
		var far := Kit.panel("Parchment", centered(line))
		far.name = "Progress"
		far.custom_minimum_size = Vector2(WIDE, 0)
		col.add_child(centered(far))
	elif not opening: col.add_child(centered(_leaders(s)))
	if _error != "":
		col.add_child(_error_line(_error))
	var buttons := []
	var leave := Kit.btn("Close the room" if host else "Leave", "", _leave, "back")
	buttons.append(leave)
	if away.size() and not opening:   # somebody isn't back: everyone who is here has to agree to go on without them
		if host and steam: buttons.append(Kit.btn("Invite friends", "", _invite, "alt"))
		var mine: bool = s.me >= 0 and s.me < s.room.agreed.size() and s.room.agreed[s.me]
		var on := Kit.btn("Wait" if mine else HoldPanel.go_text(names.size() - away.size(), s.room.agreed.count(true), away.map(func(i): return names[i])), "", func(): s.agree_start(not mine), "main")
		on.name = "ContinueWithout"
		on.custom_minimum_size = Vector2(520, 76)
		buttons.append(on)
		_first = leave
		_bar = action_bar(buttons)
	elif host:
		if steam and not opening:
			var inv := Kit.btn("Invite friends", "", _invite, "alt")
			buttons.append(inv)
		var n := names.size()
		var all_ready: bool = n >= 2 and s.can_start()
		var go := Kit.btn(("Start run" if saved.is_empty() else "Resume run") if all_ready else ("Waiting for players" if n < 2 else "Waiting for ready"), "gold", _start, "main")
		go.name = "StartRun"
		go.disabled = not all_ready
		go.custom_minimum_size = Vector2(520, 76)
		buttons.append(go)
		_first = go if all_ready else leave
		_bar = action_bar(buttons)
	else:
		if not opening:
			_my_ready = s.me > 0 and s.me < s.lobby_ready.size() and bool(s.lobby_ready[s.me])
			var rb := Kit.btn("Not ready" if _my_ready else "I'm ready", "" if _my_ready else "gold", _toggle_ready, "main")
			rb.name = "ReadyButton"
			rb.custom_minimum_size = Vector2(360, 76)
			buttons.append(rb)
			_first = rb
		else:
			_first = leave
		_bar = action_bar(buttons)

# a normal run or an Endless one: the host picks, everyone else sees which
func _mode(s, opening: bool) -> Control:
	var v := Kit.vbox(10)
	v.name = "Mode"
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.custom_minimum_size.x = 240
	if not s.is_host:
		if not opening:
			var c := Kit.chip(Icons.loop(96) if s.room.endless else Icons.tier("normal", 96), Run.ENDLESS().name if s.room.endless else "Normal", "Subhead", 48, Run.ENDLESS().text if s.room.endless else "")
			c.alignment = BoxContainer.ALIGNMENT_CENTER
			v.add_child(c)
		return v
	var g := ButtonGroup.new()
	for on in [false, true]:
		var b := Kit.btn(Run.ENDLESS().name if on else "Normal", "tab", s.set_endless.bind(on))
		b.name = "ModeEndless" if on else "ModeNormal"
		b.toggle_mode = true; b.button_group = g; b.button_pressed = s.room.endless == on
		b.custom_minimum_size.y = 62
		if on: b.tooltip_text = Run.ENDLESS().text
		v.add_child(b)
	return v

# a commander's card beside something (beside: next to the whole of this)
func _tell(b: Control, c: Dictionary, beside: Control = null) -> void:
	var pic: Texture2D = null if CUI.is_random(c) else main.pictures.picture(CUI.building(c))
	_tips.give(b, c.id, CUI.whole.bind(c, pic), beside)

# whom player i leads with: a face and a name, and what that commander does on hover
func _who(i: int, c: Dictionary) -> Control:
	var h := Kit.hbox(16, [CUI.face(c, 44), Kit.label(CUI.short(c), "Ink")])
	for n in h.find_children("*", "Control", true, false): n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := Kit.btn("", "clear")
	b.name = "Mate%d" % i
	b.custom_minimum_size = Vector2(200, 44)
	b.add_child(Kit.full(h))
	_tell(b, c)
	return b

# your own commander: the faces in two rows, and what the chosen one changes (the shared tower stays the usual one).
# Pointing at a face tells all about that commander without picking them (Evan, 2027-01-01: "need a way to see what each person does without having to select them")
func _leaders(s) -> Control:
	if s.my_leader == "": s.lead.call_deferred(main.progress.leader)
	var mine: String = s.leader_id(s.my_leader if s.my_leader != "" else main.progress.leader)
	var row := GridContainer.new()
	row.columns = ceili((Run.COMMANDERS().size() + 1) / 2.0)
	for k in ["h_separation", "v_separation"]: row.add_theme_constant_override(k, 12)
	for c in Run.COMMANDERS() + [CUI.RANDOM]:
		var b := Kit.btn("", "clear", s.lead.bind(c.id), "", "page")
		b.name = "Lead" + c.id.capitalize()
		b.custom_minimum_size = Vector2(FACE, FACE)
		_tell(b, c, row)
		if c.id == mine:
			var glow := NinePatchRect.new()
			glow.texture = Theme_.tex("select.png")
			for m in ["left", "right", "top", "bottom"]: glow.set("patch_margin_" + m, 30)
			glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
			b.add_child(Kit.full(glow))
			glow.offset_left = -14; glow.offset_top = -14; glow.offset_right = 14; glow.offset_bottom = 14
		var pic := CUI.portrait(c, Vector2(FACE, FACE), true)
		if c.id != mine: pic.modulate = Color(0.66, 0.64, 0.68)
		b.add_child(Kit.full(pic))
		row.add_child(b)
	# the stick's way over them, whatever is a little larger for being pointed at
	var all := row.get_children()
	for i in all.size():
		for x in [["left", i - 1, i % row.columns > 0], ["right", i + 1, i % row.columns < row.columns - 1], ["top", i - row.columns, true], ["bottom", i + row.columns, true]]:
			if x[2] and x[1] >= 0 and x[1] < all.size(): all[i].set("focus_neighbor_" + x[0], all[i].get_path_to(all[x[1]]))
	var c: Dictionary = CUI.of(mine)
	var v := Kit.vbox(4, [Kit.label(c.name, "InkHeading", true), Kit.label(c.text, "Ink", true)])
	if not CUI.is_random(c): v.add_child(_starter(CUI.building(c)))
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.custom_minimum_size.y = _tallest(WIDE - 56 - 28 - row.columns * (FACE + 12) + 12)
	var p := Kit.panel("Parchment", Kit.hbox(28, [row, v]))
	row.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	p.custom_minimum_size = Vector2(WIDE, 0)
	p.name = "Leaders"
	return p

# room for any of them, so that the box stays as it is when you pick another
func _tallest(w: float) -> float:
	var t: Theme = main.root.theme
	var high := func(text: String, kind: String) -> float:
		var f := t.get_font("font", kind)
		var px := t.get_font_size("font_size", kind)
		var y := f.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, w, px).y
		return y + roundf(y / f.get_height(px)) * maxi(0, t.get_constant("line_spacing", "Label"))
	return Run.COMMANDERS().map(func(c): return high.call(c.name, "InkHeading") + high.call(c.text, "Ink")).max() + 8 + 52

# the building you start with: its whole sheet on hover, and in a window when pressed
func _starter(d: Dictionary) -> Control:
	var pic: Texture2D = main.pictures.picture(d)
	var h := Kit.hbox(10, [Kit.icon(pic, 52), Kit.label(d.name, "InkBold")])
	for n in h.get_children(): n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := Kit.btn("", "clear", func(): main.modal("", CUI.sheet(d, pic), 760, 640), "info", "page")
	b.name = "Starter"
	b.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	b.custom_minimum_size = h.get_combined_minimum_size()
	b.add_child(Kit.full(h))
	h.minimum_size_changed.connect(func(): b.custom_minimum_size = h.get_combined_minimum_size())
	_tips.give(b, d.id, CUI.sheet_card.bind(d, pic))
	return b

# the friends who have the game open, each with an Invite button. Steam would start its own test game for the others
func _invite() -> void:
	if _friends == null: return
	_friends.look()
	_invites = Kit.vbox(12)
	main.modal("Invite friends", _invites, 900, 420)
	_fill_invites()

func _fill_invites() -> void:
	var s = _session()
	if s == null or not is_instance_valid(_invites) or not _invites.is_inside_tree(): return
	var there: Array = _friends.playing.filter(func(f): return f.lobby == 0 or f.lobby != s.steam_lobby())
	# a saved run's friends first
	var team: Array = s.room.saved.get("players", []).map(func(x): return x.steam)
	there = there.filter(func(f): return f.id in team) + there.filter(func(f): return not f.id in team)
	_refill(_invites, there.map(func(f):
		var row := Kit.hbox(16)
		var n := Kit.label(f.name, "InkHeading")
		n.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		n.clip_text = true
		row.add_child(n)
		var b := Kit.btn("Invite again" if _invited.has(f.id) else "Invite", "" if _invited.has(f.id) else "gold")
		b.name = "Invite%d" % f.id
		b.custom_minimum_size = Vector2(260, 64)
		b.pressed.connect(_send_invite.bind(f, b))
		row.add_child(b)
		return row))
	if there.is_empty():
		_invites.add_child(Kit.label("No friends have the game open. Share the room code: %s" % s.code, "Ink", true))

func _send_invite(f: Dictionary, b: Button) -> void:
	var s = _session()
	if s == null: return
	if not s.steam_invite(f.id):
		main.toast("Steam couldn't send it. Share the room code instead.", "bad"); return
	_invited[f.id] = true
	b.text = "Invite again"

func _toggle_ready() -> void:
	var s = _session()
	if s == null: return
	_my_ready = not _my_ready
	s.set_lobby_ready(_my_ready)

func _start() -> void:
	var s = _session()
	if s != null and s.can_start():
		_error = ""
		if not s.start_run():
			GameAudio.ui("deny")

func _leave() -> void:
	_error = ""
	if main.coop != null:
		main.coop_leave()   # main shows this screen again, out of the room
	else:
		_build()

func default_focus() -> Control:
	return _first

func on_back() -> bool:
	if main.coop != null:
		_leave()
	else:
		main.show_screen("title")
	return true
