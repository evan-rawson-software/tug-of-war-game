# The run map's pop-up for one stop (Evan, 2026-12-21: "there is way too much information displayed"): a fight shows who it
# is, its factions and its tower's life; a boss adds its rule; any other stop says in a line what it gives. The enemy's
# elements stay hidden, there is no Close button (a click elsewhere, Escape or B closes it), and the button is one word.
# An unreachable stop has no button. build(main, node, reachable, on_go) returns the panel; the map screen places it.
extends RefCounted

const RelicFrame := preload("res://godot/ui/core/relic_frame.gd")
const Kit := preload("res://godot/ui/core/kit.gd")
const Pal := preload("res://godot/ui/theme/palette.gd")
const Icons := preload("res://godot/ui/core/icons.gd")
const CT := preload("res://godot/ui/core/card_text.gd")
const Run := preload("res://godot/run/run.gd")
const GD := preload("res://godot/sim/game_data.gd")
const Sim := preload("res://godot/sim/sim.gd")
const CUI := preload("res://godot/ui/core/commander_ui.gd")

const NAME_WIDE := 420      # the most room a player's name gets
const ACT := {"shop": "Shop", "event": "Explore", "upgrade": "Upgrade"}
const GIVES := {
	"shop": "Buy buildings and relics, or sell buildings.",
	"event": "A random event. You can always leave.",
}

# what an upgrade does; in an Endless run a Perfect one gets a level instead (Run.levelsUp)
static func upgrade_line(run: Dictionary) -> String:
	if not Run.endless(run) or not run.pool.any(func(e): return Run.levelsUp(run, e)): return "Reroll 1 building for better stats"
	return "1 building: better stats, or +1 starting level if Perfect" if run.pool.any(Run.canUpgrade) else "1 building starts battles 1 level higher"

# the kind of stop, for tooltips
static func kind_name(n: Dictionary) -> String:
	if n.get("echo") != null: return "Echo battle"
	return {"battle": "Battle", "elite": "Elite battle"}.get(n.type, title(n))

static func title(n: Dictionary) -> String:
	if n.get("echo") != null: return n.echo.name
	if n.get("enemy") != null: return n.enemy.name
	var N: Dictionary = Run.NAMES()
	return {"shop": N.shop, "event": N.proving if n.has("dare") else "Event", "upgrade": N.upgradeNode}.get(n.type, str(n.type))

# what a win gives in relics, in words
static func relic_line(run: Dictionary, n: Dictionary) -> String:
	var p := Run.relicPrize(run, n)
	if p[1] == 0: return ""
	if p[0] < p[1]: return "pick %d of %d relics" % p
	return "a relic" if p[1] == 1 else "%d relics" % p[1]

# and all of what an elite, or in an Endless run the last boss, is beaten for: a boon comes from the boss, and in place of a relic once you have them all
static func win_line(run: Dictionary, n: Dictionary) -> String:
	var relics := relic_line(run, n)
	if not Run.endless(run) or n.type != "boss" and relics != "": return relics
	var boon := "pick 1 of %d boons" % int(Run.ENDLESS().boonChoices)
	return boon if relics == "" else boon + " and " + relics.trim_prefix("pick ")

static func act_word(n: Dictionary) -> String:
	return "Fight" if Run.isFight(n) else "Enter" if n.has("dare") else ACT.get(n.type, "Go")

static func tower_life(n: Dictionary) -> int:
	var extra = n.echo.tower.get("hp", 0) if n.get("echo") != null else (n.enemy.get("adv", {}) if n.enemy.get("adv") != null else {}).get("towerHp", 0)
	var led = _leader(n.echo) if n.get("echo") != null else null
	if led != null: extra = float(extra) + float(led.v.get("towerHp", 0))   # Ilvane's has less, Hadrum's more
	var life := int(GD.CFG.towerHp * (1 + float(GD.COOP_CFG.foeTowerGrow) * (n.get("extra") as Array).size() if n.get("extra") != null else 1.0)) + int(extra)   # extra: the other players' enemies in co-op
	if n.get("enemy") != null and n.get("echo") == null: life = int(Sim.jround(life * float(n.enemy.get("adv", {}).get("grow", 1.0))))   # a later loop of an Endless run
	var tw = Run.twist(n)
	return life if tw == null or tw.id != "crumble" else int(Sim.jround(life * float(tw.v.life)))

static func thousands(v: int) -> String:
	return CT.whole(v)

static func build(main: Node, n: Dictionary, reachable: bool, on_go: Callable) -> PanelContainer:
	var P := Kit.panel("DarkFrame")
	P.name = "StopCard"
	P.set_meta("tut", "scout")
	P.mouse_filter = Control.MOUSE_FILTER_STOP
	# low and wide, so it fits between the map's rows: what it is on the left, the button on the right
	var row := Kit.hbox(26)
	P.add_child(row)
	var v := Kit.vbox(6)
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(v)
	var dare = Run.dareAt(main.run, n)
	var mirror = Run.mirror(main.run, Run.battleDefs(Run.oathCan(main.run))) if dare != null and dare.id == "duel" else null
	if n.get("echo") != null and mirror == null: _whose(main, row, v, n.echo)
	else: v.add_child(Kit.label(mirror.name if mirror != null else title(n), "Subhead"))
	if n.get("enemy") != null:
		var f := Kit.hbox(20)
		var fs: Array = (mirror if mirror != null else n.echo if n.get("echo") != null else n.enemy).factions.duplicate()
		if main.coop != null and mirror == null and n.get("extra") != null:   # every enemy base's, not only the host's
			for x in n.extra: for t in x.factions: if not fs.has(t): fs.append(t)
		for i in fs.size():   # an Echo or a team's enemies can have most of them: three to a line, or the pop-up runs off the screen
			if i and i % 3 == 0:
				v.add_child(f)
				f = Kit.hbox(20)
			f.add_child(Kit.chip(Icons.faction(fs[i], 64), fs[i], "Sub", 34))
		f.add_child(Kit.chip(Icons.glyph("walls", Pal.GOLD_LIGHT, 48), thousands(tower_life(n)), "Sub", 30, "Enemy tower health"))
		v.add_child(f)
		if n.type == "elite":   # what it is and why you'd fight it (Evan, 2026-12-24: "Yes, add it")
			var won := win_line(main.run, n)
			_line(v, "[color=#f0cf85][b]Elite[/b][/color]" + ("  Win: %s." % won if won != "" else ""))
			v.get_child(-1).name = "Elite"
		elif n.type == "boss" and Run.endless(main.run):
			_line(v, "Win: %s." % win_line(main.run, n))
			v.get_child(-1).name = "Prize"
		if n.get("echo") == null:
			for id in Run.rulesAt(main.run, n):
				var br = Run.bossRule(id)
				_rule(v, br.name, br.text.replace("its tower is", "the boss is") if n.type == "boss" else br.text)   # the last boss comes out with what his tower had left
			if n.enemy.get("relic") != null:   # the difficulty tier Spoils of War
				var nm: String = Run.RELIC(n.enemy.relic).name
				var h := Kit.hbox(12, [RelicFrame.token(n.enemy.relic, 50)])
				h.name = "Carries"
				v.add_child(h)
				_rule(h, "On offer: " + nm, Run.describeRelic(n.enemy.relic).trim_prefix(nm + ": ").replace("your", "its").replace("you have", "it has"))
			for tw in Run.twists(main.run, n):
				var th := Kit.hbox(12, [Kit.icon(Icons.twist(tw.id, 96), 44)])
				th.name = "Twist_" + tw.id
				v.add_child(th)
				_rule(th, tw.name, tw.text)
			if dare != null:
				var dh := Kit.hbox(12, [Kit.icon(Icons.dare(dare.id, 96), 44)])
				dh.name = "Dare"
				v.add_child(dh)
				_rule(dh, dare.name, dare.text if n.type != "elite" or dare.id not in ["gauntlet", "sundered"] else dare.text.get_slice("Win: ", 0).strip_edges())   # an elite's line already counts their relics
			if n.type == "boss":
				var ph: Dictionary = GD.RUN.BOSS_PHASE
				_rule(v, ph.name, ph.text)
				# what he hits with and wears, as on the unit cards, so a deck can be built for him (Evan, 2026-12-23: "Yes, show them")
				var he: Dictionary = GD.SUMMONS[ph.id]
				var th := Kit.hbox(20, [Kit.chip(Icons.type(he.dt), he.dt, "Sub", 30, CT.dmg_tip(he.dt)), Kit.chip(Icons.type(he.at), he.at, "Sub", 30, CT.arm_tip(he.at))])
				th.name = "Types"
				v.add_child(th)
		if main.coop != null and main.run.get("coop") != null and n.get("extra") != null and not n.extra.is_empty():
			var late := Run.pastMid(main.run, n)
			var more := int(round(100 * (Sim.teamFoe(1 + n.extra.size(), n.type == "boss", late) + (float(GD.COOP_CFG.sunderFoe) if dare != null and dare.id == "sundered" else 0.0))))
			_line(v, "[b]%d[/b] enemy bases" % (1 + n.extra.size()) + (", units [b]+%d%%[/b] health and damage" % more if more > 0 else ""))
			var every := int(GD.COOP_CFG.foeSurge[n.extra.size()]) if late else 0
			if every:
				_line(v, "Every [b]%d%s[/b] round, enemy buildings spawn [b]+1[/b]\u00a0unit" % [every, {2: "nd", 3: "rd"}.get(every, "th")])
				v.get_child(-1).name = "Surge"
	elif n.has("dare"):   # the Challenge says what it dares you to
		var e: Dictionary = Run.EVENT(n.dare)
		var h := Kit.hbox(12, [Kit.icon(Icons.dare(n.dare, 96), 44)])
		h.name = "Dare"
		v.add_child(h)
		_rule(h, e.name, "Your next battle: %s.\n%s." % [e.cost.left(1).to_lower() + e.cost.substr(1), e.gain])   # the fight isn't here
	else:
		_line(v, upgrade_line(main.run) + "." if n.type == "upgrade" else GIVES.get(n.type, ""))
	if n.type == "boss" and Run.endless(main.run):   # it may have two rules and a twist: wider, so that it fits a small window with larger text
		for l in v.find_children("*", "RichTextLabel", true, false): l.custom_minimum_size.x = 460
	if not reachable: return P
	if main.coop != null and main.run.get("coop") != null:   # the team votes, and a roll weighted by the votes picks
		var c: Dictionary = main.run.coop
		var mine: bool = c.votes[c.me] != null and int(c.votes[c.me]) == int(n.id)
		var words := ["Not ready", "I'm ready"] if Run.onePath(main.run) else ["Take back vote", "Vote"]   # one way to go: nothing to vote on
		_button(row, words[0] if mine else words[1], "" if mine else "gold", on_go).name = "Vote"
	else:
		var side: BoxContainer = row
		if n.get("echo") != null and n.echo.get("owner") != null:   # another player's Echo can be reported, under the button
			side = Kit.vbox(8)
			side.alignment = BoxContainer.ALIGNMENT_CENTER
			row.add_child(side)
		_button(side, act_word(n), "gold", on_go).set_meta("tut", "travel")
		if side != row: report_button(side, main, str(n.echo.owner))
	return P

# an Echo is another player's: their name on Steam as they write it, and the commander they play, by face and name (Evan, 2026-12-26: "i want
# the player to see their steam name and which commander they are before the fight")
static func _whose(main: Node, row: Control, v: Control, echo: Dictionary) -> void:
	var who := Kit.label(echo.name, "Subhead")
	who.name = "Player"
	var f := Kit.Theme_.font("body_bold")
	who.add_theme_font_override("font", f)   # the heading's own letters are all capitals
	# a long one ends in dots, whatever alphabet it is in
	var wide: float = f.get_string_size(who.text, HORIZONTAL_ALIGNMENT_LEFT, -1, main.root.theme.get_font_size("font_size", "Subhead")).x
	who.custom_minimum_size.x = minf(ceilf(wide) + 6, NAME_WIDE)
	who.clip_text = true
	who.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	v.add_child(who)
	var c = _leader(echo)
	if c == null: return
	var led := Kit.label(c.name, "Sub")
	led.name = "Commander"
	v.add_child(led)
	var pic := CUI.portrait(c, Vector2(116, 116), true)
	pic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(pic)
	row.move_child(pic, 0)

# the commander an Echo was made with (as the proof found it: echo_proof.gd), or null
static func _leader(echo: Dictionary) -> Variant:
	return GD.commander(echo.rules.get("commander")) if echo.get("rules") != null else null

static func report_button(v: Control, main: Node, owner: String) -> void:
	var b := Kit.btn("Report", "")
	b.name = "Report"
	b.custom_minimum_size = Vector2(150, 44)
	b.pressed.connect(main.ask_report.bind(b, owner))
	v.add_child(b)

static func _rule(v: Control, name: String, text: String) -> void:
	_line(v, ("[color=#f0cf85][b]%s[/b][/color]\n%s" % [name, text.substr(0, 1).to_upper() + text.substr(1)]).strip_edges())

static func _line(v: Control, bb: String) -> void:
	var r := Kit.rich(bb, "")
	r.custom_minimum_size.x = 340
	v.add_child(r)

static func _button(v: Control, text: String, kind: String, fn: Callable) -> Button:
	var b := Kit.btn(text, kind, fn, "main")
	b.custom_minimum_size = Vector2(150, 64)
	b.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	v.add_child(b)
	return b
