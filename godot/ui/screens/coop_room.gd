# The co-op screen (src/run-ui.js coopScreen): host or join a room, then the room itself with its code, the players
# in their colours, Ready and Start. Two ways to meet:
#   Steam: a friends-only room (or a public one) that friends join from an invite, their Steam friends list, or by
#          typing its 4-letter room code; needs Steam running (godot/net/steam_transport.gd).
#   Direct IP: the host's copy listens on this network; the others type its address (godot/net/enet_transport.gd).
# The host's copy runs the game for everyone; the run starts when the host presses Start with 2 to 4 players in and
# every guest ready. data: {error} after a failure, {steam_lobby} to join a Steam lobby (an invite).
extends "res://godot/ui/core/screen.gd"

const Room := preload("res://godot/net/net_room.gd")
const Enet := preload("res://godot/net/enet_transport.gd")
const SteamT := preload("res://godot/net/steam_transport.gd")
const Coop := preload("res://godot/run/coop.gd")
const TeamStrip := preload("res://godot/ui/core/team_strip.gd")

var _first: Control
var _name: LineEdit
var _code: LineEdit
var _addr: LineEdit
var _error := ""
var _box: Control
var _my_ready := false
var _bar: Control = null

func music() -> String: return "title"

func enter(d := {}) -> void:
	guide_screen = ""
	main.stage.show_scene("title", {}, "title")
	_error = str(d.get("error", ""))
	var shade := ColorRect.new()
	shade.color = Color(0.04, 0.03, 0.02, 0.55)
	Kit.full(shade)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	if d.get("steam_lobby") != null:
		var s = main.coop_open()
		s.join_steam_lobby(_player_name(), int(d.steam_lobby))
	_build()

func _session():
	return main.coop

func _player_name() -> String:
	var n := str(GameSettings.coop.get("name", "")).strip_edges()
	if n == "": n = SteamService.get_player_name()
	return Room.clean_name(n)

func _build() -> void:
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

# ---------- not in a room: host or join ----------
func _menu(col: VBoxContainer) -> void:
	col.add_child(Kit.ribbon("Co-op", "One run together, 2 to 4 players, each on their own copy of the game. Everyone builds on their own grid and fights in one wider lane, with a shared map, lives and tower.", "red"))
	var nh := Kit.hbox(16)
	nh.alignment = BoxContainer.ALIGNMENT_CENTER
	nh.add_child(Kit.label("Your name", "Subhead"))
	_name = _field(_player_name(), "Player", 16, 420)
	_name.name = "NameField"
	_name.text_changed.connect(func(t): GameSettings.coop.name = t.strip_edges().substr(0, 16))
	nh.add_child(_name)
	col.add_child(nh)
	var two := Kit.hbox(36)
	two.alignment = BoxContainer.ALIGNMENT_CENTER
	col.add_child(two)
	# Steam
	var steam_ok := SteamT.available(SteamService)
	var sv := Kit.vbox(14)
	sv.add_child(Kit.label("Steam", "InkHeading"))
	sv.add_child(Kit.label("Play with Steam friends anywhere. They join from your invite, their friends list, or the room code.", "Ink", true))
	var hf := Kit.btn("Host with friends", "gold", func(): _host_steam(false), "main" if steam_ok else "")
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
	sv.add_child(Kit.label("or join a friend's room by its code", "InkSmall"))
	sv.add_child(jh)
	if not steam_ok:
		for b in [hf, hp, jb]: b.disabled = true
		_code.editable = false
		var why := Kit.label("Steam isn't running, so these are off. Start the game from Steam, or use Direct IP.", "InkSmall", true)
		why.add_theme_color_override("font_color", Pal.INK_RED)
		sv.add_child(why)
	var sp := Kit.panel("Parchment", sv)
	sp.custom_minimum_size = Vector2(700, 0)
	two.add_child(sp)
	# Direct IP
	var dv := Kit.vbox(14)
	dv.add_child(Kit.label("Direct IP", "InkHeading"))
	dv.add_child(Kit.label("For players on the same network, or when Steam is off. The host shares their address.", "Ink", true))
	var hl := Kit.btn("Host on this network", "gold" if not steam_ok else "", _host_ip, "" if steam_ok else "main")
	hl.name = "HostIp"
	hl.custom_minimum_size = Vector2(560, 72)
	dv.add_child(hl)
	dv.add_child(Kit.label("or join by the host's address", "InkSmall"))
	var ah := Kit.hbox(12)
	_addr = _field(str(GameSettings.coop.get("address", "")), "192.168.1.20", 40, 420)
	_addr.name = "AddressField"
	_addr.text_submitted.connect(func(_t): _join_ip())
	var ab := Kit.btn("Join", "", _join_ip)
	ab.name = "JoinIp"
	ah.add_child(_addr); ah.add_child(ab)
	dv.add_child(ah)
	dv.add_child(Kit.label("Port %d (UDP). Add :port to the address if the host changed it." % Enet.DEFAULT_PORT, "InkSmall", true))
	var dp := Kit.panel("Parchment", dv)
	dp.custom_minimum_size = Vector2(700, 0)
	two.add_child(dp)
	if _error != "":
		col.add_child(_error_line(_error))
	_first = hf if steam_ok else hl
	_bar = action_bar([Kit.btn("Back", "", func(): main.show_screen("title"), "back")])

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
		_error = "Type the host's address, like 192.168.1.20 or 192.168.1.20:%d." % Enet.DEFAULT_PORT; _build(); return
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
	col.add_child(Kit.ribbon("Co-op room", ("Steam room" if steam else "Direct IP room") + (" · you are the host" if host else ""), "red"))
	var cv := Kit.vbox(8)
	if opening:
		cv.add_child(Kit.label("Opening a room…" if host else ("Joining room %s…" % s.code if s.code != "" else "Joining the room…"), "Subhead", false, HORIZONTAL_ALIGNMENT_CENTER))
	elif host:
		cv.add_child(Kit.label("Share this room code. Friends choose Co-op, then join with it." if steam else "Share this address. Friends on your network choose Co-op, then Join by address.", "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
		var code := Kit.label(s.code, "Title", false, HORIZONTAL_ALIGNMENT_CENTER)
		code.add_theme_font_size_override("font_size", 92 if steam else 64)
		code.name = "RoomCode"
		cv.add_child(code)
	else:
		cv.add_child(Kit.label("You're in the room%s. The host starts the run." % ((" " + s.code) if s.code != "" else ""), "Sub", true, HORIZONTAL_ALIGNMENT_CENTER))
	var cp := Kit.panel("Shade", cv)
	cp.custom_minimum_size = Vector2(1100, 0)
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
			row.add_child(Kit.label(Coop.colourName(i), "InkSmall"))
			var ready: bool = i == 0 or (i < s.lobby_ready.size() and bool(s.lobby_ready[i]))
			var rl := Kit.label("Ready" if ready else "Not ready", "InkBold")
			rl.add_theme_color_override("font_color", Color("#2f6b2a") if ready else Pal.INK_RED)
			rl.custom_minimum_size.x = 150
			rl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			row.add_child(rl)
		else:
			row.add_child(TeamStrip.Ring.new(Color(0.55, 0.5, 0.45, 0.6), 40))
			row.add_child(Kit.label("Open seat", "InkSmall"))
		pv.add_child(row)
	var pp := Kit.panel("Parchment", pv)
	pp.custom_minimum_size = Vector2(1100, 0)
	pp.name = "Players"
	col.add_child(centered(pp))
	if _error != "":
		col.add_child(_error_line(_error))
	var buttons := []
	var leave := Kit.btn("Close the room" if host else "Leave", "", _leave, "back")
	buttons.append(leave)
	if host:
		if steam and not opening:
			var inv := Kit.btn("Invite friends", "", _invite, "alt")
			buttons.append(inv)
		var n := names.size()
		var all_ready: bool = n >= 2 and s.can_start()
		var go := Kit.btn("Start the run (%d players)" % n if all_ready else ("Waiting for players to join" if n < 2 else "Waiting for everyone to be ready"), "gold", _start, "main")
		go.name = "StartRun"
		go.disabled = not all_ready
		go.custom_minimum_size = Vector2(520, 76)
		buttons.append(go)
		_first = go if all_ready else leave
		_bar = action_bar(buttons, "Keep the game open while you play: your copy runs the game for everyone.")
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

func _invite() -> void:
	var s = _session()
	if s == null or not s.steam_invite():
		main.toast("The Steam overlay isn't available. Friends can still join with the room code.", "bad")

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
