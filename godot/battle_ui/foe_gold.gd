# The enemy's gold and income, on a small plate under its tower's (Evan, 2026-12-27: "Show my opponents and allies gold and income").
# In co-op every enemy base has its own, two side by side. Whom it faces is only said on The Sundered Field, where each player has a lane; yours
# is first.
# No player's colour stands beside them: they read as that player's own gold then.
# The enemy builds as the round before ends, so while you build this is what it has left. An Echo pays for nothing (its base is replayed),
# so only its income is shown.
extends PanelContainer

const UI := preload("res://godot/battle_ui/ui_skin.gd")
const GoldLine := preload("res://godot/battle_ui/gold_line.gd")
const Lists := preload("res://godot/battle_ui/hud_lists.gd")

signal tip_wanted(row: Control, text: String)
signal tip_over(row: Control)

var _sig := ""
var _lines := {}   # side -> its gold_line.gd

func _init() -> void:
	name = "FoeGold"
	add_theme_stylebox_override("panel", UI.box("glass", "", Vector4(10, 3, 10, 4)))
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	visible = false

func refresh(ctl, pad: bool) -> void:
	visible = ctl.st.phase != "over"
	if not visible: _sig = ""; _lines.clear(); return
	var n: int = ctl.players()
	var who := range(n)
	who.erase(ctl.me / 2); who.push_front(ctl.me / 2)
	var tips := who.map(func(p): return _tip(ctl, p))
	var sig := str([tips, pad, UI.k, UI.text_k, UI.boost])
	if sig != _sig:
		_sig = sig
		_lines.clear()
		for c in get_children(): remove_child(c); c.queue_free()
		var g := GridContainer.new()
		g.columns = mini(n, 2)
		g.add_theme_constant_override("h_separation", UI.px(14)); g.add_theme_constant_override("v_separation", 0)
		g.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(g)
		for i in n:
			var l := GoldLine.new(ctl.st.get("echo") != null, 2.6)
			l.name = "Foe%d" % who[i]
			g.add_child(l)
			_lines[2 * who[i] + 1] = l
			Lists.tipped(self, l, tips[i], pad)
		if not pad and is_inside_tree(): UI.mouse_again(self)
	update(ctl)

# bounties come in during a fight without a refresh
func update(ctl) -> void:
	for i in _lines: _lines[i].put(ctl, ctl.st.sides[i])

func _tip(ctl, p: int) -> String:
	var who := "Enemy" if not ctl.sundered() else "Enemy facing you" if 2 * p == ctl.me else "Enemy facing " + str(ctl.partner_name(p)).replace("[", "[lb]")
	return "[b][color=#f0cf85]%s[/color][/b]\n%s" % [who, GoldLine.tip(ctl, ctl.st.sides[2 * p + 1])] + ("\nHas already built this round" if ctl.is_build() and ctl.st.get("echo") == null else "")
